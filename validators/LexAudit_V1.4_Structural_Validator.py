import json
import math

STATUSES = (
    "FULLY_PRODUCED",
    "PARTIALLY_PRODUCED",
    "NO_RESPONSIVE_DOCUMENT_IDENTIFIED",
    "NO_RECORDS_REPRESENTED_TO_EXIST",
    "REQUIRES_HUMAN_REVIEW"
)

MARKER = "END_OF_LEXAUDIT_REPORT"

SCHEMA = {'matter_information': {'matter_id': str, 'agency': str, 'request_date': str, 'response_date': str},
 'executive_summary': str,
 'document_inventory': [{'document_id': str,
                         'document_type': str,
                         'document_date': str,
                         'description': str,
                         'responsiveness': ('RESPONSIVE',
                                            'PARTIALLY_RESPONSIVE',
                                            'NONRESPONSIVE',
                                            'UNCERTAIN'),
                         'evidence_references': [str],
                         'claim_evidence': [{'claim': str,
                                             'source_document_id': str,
                                             'source_excerpt': str,
                                             'support_type': ('DIRECT',
                                                              'CUSTODIAN_REPRESENTATION',
                                                              'INFERENCE',
                                                              'CONTEXT_ONLY')}],
                         'source_identifiers': [{'identifier_type': ('CONTRACT',
                                                                     'INVOICE',
                                                                     'PURCHASE_ORDER',
                                                                     'PAYMENT',
                                                                     'AMENDMENT',
                                                                     'VENDOR',
                                                                     'OTHER'),
                                                 'identifier_value': str,
                                                 'source_excerpt': str}]}],
 'request_reconciliation': [{'request_id': str,
                             'requested_records': str,
                             'production_status': ('FULLY_PRODUCED',
                                                   'PARTIALLY_PRODUCED',
                                                   'NO_RESPONSIVE_DOCUMENT_IDENTIFIED',
                                                   'NO_RECORDS_REPRESENTED_TO_EXIST',
                                                   'REQUIRES_HUMAN_REVIEW'),
                             'responsive_document_ids': [str],
                             'established_deficiencies': [str],
                             'residual_uncertainties': [str],
                             'human_review_required': bool,
                             'evidence_references': [str],
                             'claim_evidence': [{'claim': str,
                                                 'source_document_id': str,
                                                 'source_excerpt': str,
                                                 'support_type': ('DIRECT',
                                                                  'CUSTODIAN_REPRESENTATION',
                                                                  'INFERENCE',
                                                                  'CONTEXT_ONLY')}]}],
 'outstanding_records': [{'request_id': str,
                          'record_description': str,
                          'record_status': ('MISSING',
                                            'INCOMPLETE',
                                            'WITHHELD',
                                            'NOT_LOCATED',
                                            'REPRESENTED_NONEXISTENT',
                                            'UNCERTAIN'),
                          'evidence_references': [str],
                          'recommended_action': str,
                          'claim_evidence': [{'claim': str,
                                              'source_document_id': str,
                                              'source_excerpt': str,
                                              'support_type': ('DIRECT',
                                                               'CUSTODIAN_REPRESENTATION',
                                                               'INFERENCE',
                                                               'CONTEXT_ONLY')}]}],
 'discrepancies': [{'finding_id': str,
                    'category': ('FACTUAL', 'CHRONOLOGICAL', 'FINANCIAL', 'CONTRACTUAL', 'OTHER'),
                    'description': str,
                    'calculation': str,
                    'significance': str,
                    'evidentiary_status': ('DOCUMENTED_FACT',
                                           'CUSTODIAN_REPRESENTATION',
                                           'REASONABLE_INFERENCE',
                                           'UNRESOLVED'),
                    'evidence_references': [str],
                    'human_review_required': bool,
                    'claim_evidence': [{'claim': str,
                                        'source_document_id': str,
                                        'source_excerpt': str,
                                        'support_type': ('DIRECT',
                                                         'CUSTODIAN_REPRESENTATION',
                                                         'INFERENCE',
                                                         'CONTEXT_ONLY')}]}],
 'financial_reconciliation': [{'reference_id': str,
                               'reconciliation_type': ('INVOICE_PAYMENT',
                                                       'CONTRACT_VALUE',
                                                       'OTHER'),
                               'reference_amount': 'nullable_number',
                               'comparison_amount': 'nullable_number',
                               'difference_amount': 'nullable_number',
                               'percentage_change': 'nullable_number',
                               'transaction_references': [str],
                               'settlement_status': ('VERIFIED', 'UNVERIFIED', 'NOT_APPLICABLE'),
                               'analysis': str,
                               'evidence_references': [str],
                               'claim_evidence': [{'claim': str,
                                                   'source_document_id': str,
                                                   'source_excerpt': str,
                                                   'support_type': ('DIRECT',
                                                                    'CUSTODIAN_REPRESENTATION',
                                                                    'INFERENCE',
                                                                    'CONTEXT_ONLY')}],
                               'authorization_status': ('DOCUMENTED',
                                                        'NOT_DOCUMENTED',
                                                        'UNCERTAIN',
                                                        'NOT_APPLICABLE'),
                               'execution_status': ('DOCUMENTED',
                                                    'NOT_DOCUMENTED',
                                                    'UNCERTAIN',
                                                    'NOT_APPLICABLE'),
                               'payment_release_status': ('DOCUMENTED',
                                                          'NOT_DOCUMENTED',
                                                          'UNCERTAIN',
                                                          'NOT_APPLICABLE')}],
 'duplicate_and_irrelevant_documents': [{'document_ids': [str],
                                         'classification': ('DUPLICATE',
                                                            'DISTINCT_TRANSACTION',
                                                            'IRRELEVANT',
                                                            'OUT_OF_SCOPE'),
                                         'explanation': str,
                                         'evidence_references': [str],
                                         'claim_evidence': [{'claim': str,
                                                             'source_document_id': str,
                                                             'source_excerpt': str,
                                                             'support_type': ('DIRECT',
                                                                              'CUSTODIAN_REPRESENTATION',
                                                                              'INFERENCE',
                                                                              'CONTEXT_ONLY')}]}],
 'custodian_representations': [{'representation': str,
                                'assessment': str,
                                'evidence_references': [str],
                                'human_review_required': bool,
                                'claim_evidence': [{'claim': str,
                                                    'source_document_id': str,
                                                    'source_excerpt': str,
                                                    'support_type': ('DIRECT',
                                                                     'CUSTODIAN_REPRESENTATION',
                                                                     'INFERENCE',
                                                                     'CONTEXT_ONLY')}]}],
 'human_review_items': [str],
 'recommended_follow_up_actions': [str],
 'limitations': [str],
 'verification_notice': str,
 'completion_marker': ('END_OF_LEXAUDIT_REPORT',)}

def is_number(value):
    return (
        type(value) in (int, float)
        and math.isfinite(value)
    )


def validate(value, schema, path, errors):
    if isinstance(schema, dict):
        if not isinstance(value, dict):
            errors.append(path + ": expected object")
            return

        for key, rule in schema.items():
            if key not in value:
                errors.append(path + "." + key + ": missing")
            else:
                validate(
                    value[key],
                    rule,
                    path + "." + key,
                    errors
                )

        for key in value:
            if key not in schema:
                errors.append(
                    path + "." + key + ": unexpected field"
                )

    elif isinstance(schema, list):
        if not isinstance(value, list):
            errors.append(path + ": expected array")
            return

        for i, item in enumerate(value):
            validate(
                item,
                schema[0],
                path + "[" + str(i) + "]",
                errors
            )

    elif isinstance(schema, tuple):
        if not isinstance(value, str) or value not in schema:
            errors.append(path + ": invalid enumeration value")

    elif schema == "nullable_number":
        if value is not None and not is_number(value):
            errors.append(path + ": expected number or null")

    elif type(value) is not schema:
        errors.append(path + ": incorrect data type")


def validate_consistency(data, errors):
    requests = data["request_reconciliation"]

    if not requests:
        errors.append("No requests were analyzed.")

    if not data["executive_summary"].strip():
        errors.append("Executive summary is empty.")

    if not data["verification_notice"].strip():
        errors.append("Verification notice is empty.")

    if not any(x.strip() for x in data["limitations"]):
        errors.append("Analysis limitations are missing.")

    request_ids = [
        item["request_id"].strip().casefold()
        for item in requests
    ]

    if any(not item for item in request_ids):
        errors.append("Empty request identifier.")

    if len(request_ids) != len(set(request_ids)):
        errors.append("Duplicate request identifiers.")

    for item in data["outstanding_records"]:
        request_id = item["request_id"].strip().casefold()
        if request_id not in request_ids:
            errors.append(
                "Outstanding record references unknown request: "
                + item["request_id"]
            )

    evidence_categories = [
        "document_inventory",
        "request_reconciliation",
        "outstanding_records",
        "discrepancies",
        "financial_reconciliation",
        "duplicate_and_irrelevant_documents",
        "custodian_representations"
    ]

    for category in evidence_categories:
        for i, item in enumerate(data[category]):
            references = item["evidence_references"]

            if not any(ref.strip() for ref in references):
                errors.append(
                    category + "[" + str(i)
                    + "]: missing evidence references"
                )

    for item in data["financial_reconciliation"]:
        ref = item["reference_id"]
        baseline = item["reference_amount"]
        comparison = item["comparison_amount"]
        difference = item["difference_amount"]
        percentage = item["percentage_change"]

        if baseline is None or comparison is None:
            if difference is not None or percentage is not None:
                errors.append(
                    ref + ": calculation uses unknown amounts"
                )
            continue

        expected_difference = comparison - baseline

        if difference is None or not math.isclose(
            difference,
            expected_difference,
            rel_tol=0,
            abs_tol=0.01
        ):
            errors.append(
                ref + ": incorrect or missing financial difference"
            )

        if baseline == 0:
            if percentage is not None:
                errors.append(
                    ref + ": percentage undefined for zero baseline"
                )
        else:
            expected_percentage = (
                expected_difference / baseline
            ) * 100

            if percentage is None or not math.isclose(
                percentage,
                expected_percentage,
                rel_tol=0,
                abs_tol=0.05
            ):
                errors.append(
                    ref + ": incorrect or missing percentage change"
                )


def format_value(value):
    if value is None:
        return "Unknown or not applicable"

    if isinstance(value, bool):
        return "Yes" if value else "No"

    if isinstance(value, dict):
        return " | ".join(
            key.replace("_", " ").capitalize() + ": " + format_value(item)
            for key, item in value.items()
        )

    if isinstance(value, list):
        return "; ".join(
            format_value(item) for item in value
        ) or "None identified"

    return str(value)


def render_section(title, content):
    lines = ["", "## " + title, ""]

    if isinstance(content, str):
        lines.append(content)

    elif isinstance(content, dict):
        for key, value in content.items():
            label = key.replace("_", " ").capitalize()
            lines.append(
                "- **" + label + ":** " + format_value(value)
            )

    elif isinstance(content, list):
        if not content:
            lines.append("None identified in supplied materials.")

        for i, item in enumerate(content, 1):
            if isinstance(item, dict):
                lines.append("### Entry " + str(i))

                for key, value in item.items():
                    label = key.replace("_", " ").capitalize()
                    lines.append(
                        "- **" + label + ":** "
                        + format_value(value)
                    )

                lines.append("")

            else:
                lines.append("- " + format_value(item))

    return lines


def generate_report(data):
    sections = [
        ("Matter Information", "matter_information"),
        ("Executive Summary", "executive_summary"),
        ("Document Inventory", "document_inventory"),
        ("Request Reconciliation", "request_reconciliation"),
        ("Outstanding Records", "outstanding_records"),
        ("Discrepancies", "discrepancies"),
        ("Financial Reconciliation", "financial_reconciliation"),
        (
            "Duplicate and Irrelevant Documents",
            "duplicate_and_irrelevant_documents"
        ),
        ("Custodian Representations", "custodian_representations"),
        ("Human Review Items", "human_review_items"),
        ("Recommended Follow-Up Actions",
         "recommended_follow_up_actions"),
        ("Limitations", "limitations"),
        ("Verification Notice", "verification_notice")
    ]

    lines = [
        "# LexAudit Public Records Reconciliation Report",
        "",
        "Structural validation passed. "
        "Independent human verification remains required."
    ]

    for title, key in sections:
        lines.extend(render_section(title, data[key]))

    lines.extend(["", "END OF LEXAUDIT REPORT"])

    return "\n".join(lines)


def main(data: dict) -> dict:
    errors = []

    if isinstance(data, str):
        try:
            data = json.loads(data)
        except (ValueError, TypeError):
            errors.append("Input is not valid JSON.")
            data = {}

    if not isinstance(data, dict):
        errors.append("Input is not a JSON object.")
        data = {}

    missing_fields = [
        key for key in SCHEMA if key not in data
    ]

    fields_found = sum(
        key in data for key in SCHEMA
    )

    marker_present = int(
        data.get("completion_marker") == MARKER
    )

    validate(data, SCHEMA, "report", errors)

    if not errors:
        validate_consistency(data, errors)

    passed = not errors

    return {
        "validation_status": "PASS" if passed else "FAIL",
        "validation_message": (
            "JSON structure and selected consistency "
            "checks passed. Human verification remains required."
            if passed
            else "Validation failed: " + " | ".join(errors)
        ),
        "fields_found": fields_found,
        "fields_required": len(SCHEMA),
        "marker_present": marker_present,
        "missing_fields": "; ".join(missing_fields),
        "validated_report": (
            generate_report(data) if passed else ""
        ),
        "validated_json": (
            json.dumps(data, ensure_ascii=False, indent=2)
            if passed else ""
        )
    }