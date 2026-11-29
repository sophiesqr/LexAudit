import json
import re
import unicodedata


def norm(value):
    return ' '.join(unicodedata.normalize('NFKC', str(value)).casefold().split())


def main(data: dict, production_text: str, request_text: str,
         structural_status: str, structural_message: str) -> dict:
    issues = []
    checks = 0

    def check(ok, path, message):
        nonlocal checks
        checks += 1
        if not ok:
            issues.append({'path': path, 'message': message})

    def finish(status, message):
        combined = 'PASS' if structural_status == 'PASS' and status == 'PASS' else 'FAIL'
        return {
            'semantic_status': status,
            'semantic_message': message,
            'combined_status': combined,
            'combined_message': str(structural_message) + ' | ' + message,
            'checks_performed': checks,
            'issues_found': len(issues),
            'semantic_diagnostics': json.dumps(issues, ensure_ascii=False)
        }

    if structural_status != 'PASS':
        return finish('SKIPPED', 'Semantic checks skipped: structural validation did not pass.')
    if not isinstance(data, dict):
        check(False, 'report', 'Expected a structured object.')
        return finish('FAIL', 'Semantic validation failed: invalid report object.')

    source = norm(production_text or '')
    check(bool(source), 'production_text', 'Extracted production is empty.')
    check(bool(norm(request_text or '')), 'request_text', 'Extracted request is empty.')
    sections = ('document_inventory', 'request_reconciliation', 'outstanding_records',
                'discrepancies', 'financial_reconciliation',
                'duplicate_and_irrelevant_documents', 'custodian_representations')
    rows = {}
    for section in sections:
        value = data.get(section)
        check(isinstance(value, list), section, 'Expected an array.')
        rows[section] = [(i, r) for i, r in enumerate(value or []) if isinstance(r, dict)] if isinstance(value, list) else []
        if isinstance(value, list):
            check(len(rows[section]) == len(value), section, 'Non-object array entry.')

    docs = {}
    for i, row in rows['document_inventory']:
        path = 'document_inventory[%d]' % i
        doc = row.get('document_id')
        ok = isinstance(doc, str) and bool(doc.strip()) and doc not in docs
        check(ok, path, 'Missing or duplicate document ID.')
        if ok:
            docs[doc] = row
        identifiers = row.get('source_identifiers')
        check(isinstance(identifiers, list), path, 'Missing source_identifiers array.')
        for j, ident in enumerate(identifiers if isinstance(identifiers, list) else []):
            p = path + '.source_identifiers[%d]' % j
            if not isinstance(ident, dict):
                check(False, p, 'Expected identifier object.')
                continue
            value = norm(ident.get('identifier_value') or '')
            excerpt = norm(ident.get('source_excerpt') or '')
            check(ident.get('identifier_type') in ('CONTRACT','INVOICE','PURCHASE_ORDER','PAYMENT','AMENDMENT','VENDOR','OTHER'), p, 'Invalid identifier type.')
            check(bool(value and excerpt and value in excerpt), p, 'Identifier not present in its excerpt.')
            check(bool(excerpt and excerpt in source), p, 'Identifier excerpt not found in production text.')

    for section in sections:
        for i, row in rows[section]:
            path = section + '[%d]' % i
            claims = row.get('claim_evidence')
            check(isinstance(claims, list) and bool(claims), path, 'No claim evidence supplied; review required.')
            for j, claim in enumerate(claims if isinstance(claims, list) else []):
                p = path + '.claim_evidence[%d]' % j
                if not isinstance(claim, dict):
                    check(False, p, 'Expected claim evidence object.')
                    continue
                doc = claim.get('source_document_id')
                excerpt = norm(claim.get('source_excerpt') or '')
                check(isinstance(doc, str) and doc in docs, p, 'Source document ID not in inventory.')
                check(bool(norm(claim.get('claim') or '')), p, 'Empty claim.')
                check(claim.get('support_type') in ('DIRECT','CUSTODIAN_REPRESENTATION','INFERENCE','CONTEXT_ONLY'), p, 'Invalid support type.')
                check(bool(excerpt and excerpt in source), p, 'Excerpt not found in extracted production.')
                if section == 'document_inventory':
                    check(doc == row.get('document_id'), p, 'Inventory assertion cites a different document; review attribution.')
            for field in ('responsive_document_ids', 'document_ids'):
                if field in row:
                    ids = row[field]
                    check(isinstance(ids, list) and all(isinstance(x, str) and x in docs for x in ids), path+'.'+field, 'Unknown inventory document ID.')
            if section == 'request_reconciliation':
                if row.get('residual_uncertainties') or row.get('established_deficiencies'):
                    check(row.get('human_review_required') is True, path, 'Unresolved issue without human-review flag.')
            if section == 'discrepancies' and row.get('evidentiary_status') in ('REASONABLE_INFERENCE','UNRESOLVED'):
                check(row.get('human_review_required') is True, path, 'Inference or uncertainty without human-review flag.')
            if section == 'financial_reconciliation':
                for field in ('authorization_status','execution_status','payment_release_status'):
                    check(row.get(field) in ('DOCUMENTED','NOT_DOCUMENTED','UNCERTAIN','NOT_APPLICABLE'), path+'.'+field, 'Missing or invalid financial status.')
                if row.get('reconciliation_type') == 'CONTRACT_VALUE':
                    check(row.get('settlement_status') == 'NOT_APPLICABLE', path, 'Contract value is not payment settlement.')
                    check(row.get('payment_release_status') == 'NOT_APPLICABLE', path, 'Contract value is not a payment release.')
            if section == 'duplicate_and_irrelevant_documents':
                ids = row.get('document_ids') or []
                # Narrow heuristic: a single-document explanation with an explicit
                # year must not contradict its inventory year. Other years may
                # legitimately describe scope, so flag only agreement-year phrases.
                if isinstance(ids, list) and len(ids) == 1 and isinstance(ids[0], str) and ids[0] in docs:
                    date = str(docs[ids[0]].get('document_date', ''))
                    years = re.findall(r'\b((?:19|20)\d{2})\s+(?:agreement|contract)\b', str(row.get('explanation','')), re.I)
                    if re.match(r'^\d{4}-', date) and years:
                        check(all(y == date[:4] for y in years), path, 'Agreement year conflicts with inventory date.')

    if issues:
        return finish('FAIL', 'Semantic checks flagged %d issue(s); human review required.' % len(issues))
    return finish('PASS', 'Selected deterministic checks passed; claim entailment, source attribution and legal accuracy still require independent review.')
