# LexAudit — Public Records Reconciliation

A legal AI engineering portfolio prototype for reconciling a public records request against a corresponding government document production. Built with Dify, GPT-5, structured JSON and Python validation.

## Problem and approach

Manual review of document productions requires matching requested records, identifying missing instruments, tracing payments, and distinguishing documented facts from unresolved legal or evidentiary questions. LexAudit produces a structured inventory, request-by-request reconciliation, financial comparisons and follow-up recommendations. It is a decision-support prototype, not a legal opinion or a substitute for human review.

```mermaid
flowchart TD
 A[Request and production PDFs] --> B[Document extractors]
 B --> C[GPT-5 structured reconciliation]
 C --> D[Structural validator]
 D --> E[Selected semantic and evidence checks]
 E --> F{Combined PASS?}
 F -->|Yes| G[Report and JSON]
 F -->|No| H[Diagnostic warning]
```

## Recorded evaluation

| Metric | V1.3 baseline | V1.4 run 002 | V1.4 controlled repair |
|---|---:|---:|---:|
| Structural status | PASS | PASS | PASS |
| Semantic status | Not implemented | FAIL | PASS |
| Semantic checks | — | 408 | 408 |
| Flagged issues | — | 15 | 0 |
| Full workflow time | 67.930 s | 93.980 s | Not measured end-to-end |
| LLM tokens | 15,808 | 22,867 | 0 additional |
| Substantive rubric score | 21/24 (87.5%) | Not finalized | Not finalized |

V1.3 correctly classified five request categories and detected all twelve expected benchmark findings, with partial credit for quality issues. V1.4 run 001 exposed schema migration and empty-reference failures; run 002 passed structural checks but failed excerpt matching. Fifteen excerpts were subsequently corrected against the supplied source text in a controlled fixture, after which both validators passed and the decision node selected the success branch. The repaired fixture is **not** an autonomous end-to-end success. Both unassisted V1.4 runs returned warnings rather than reports.

## Reproduce without model calls

From the repository root, run `python3 tests/replay_validators.py` (Python 3, standard library only). Five local tests replay the recorded original and repaired outputs and exercise unexpected-field and unsupported-quotation rejection. The exact extracted production is included; the request-text input uses an explicitly labeled placeholder because the current semantic code checks only its nonemptiness. This is a validator replay, not an LLM or Dify integration test.

## Run in Dify

Use a compatible Dify deployment with the OpenAI provider configured and access to GPT-5. The `workflows/` directory contains the original export package bytes under `.dify.zip` names and extracted `app.yaml` configurations under `.yml` names for inspection. Import compatibility depends on the Dify version; configure your own model credentials. Run with the two fictional PDFs in `sample_data/`. Model usage may incur charges. V1.3 is the demonstrated autonomous baseline; V1.4 is an experimental stricter validation workflow.

## Repository guide

- `workflows/`: V1.2–V1.4 configurations and V1.3 failure test.
- `validators/`, `schemas/`, `prompts/`: V1.4 implementation.
- `sample_data/`: fictional benchmark PDFs, ground truth and extracted production text.
- `evaluation/`: original generated outputs, repaired fixture, repair log and baseline evaluation.
- `tests/`: local regression replay.
- `documentation/`: development history and comparative results.

## Limitations and responsible use

One synthetic development matter is not an independent benchmark. Excerpt matching uses normalized text across the entire production, not independently verified document boundaries. Inventory references and selected consistency checks do not establish logical entailment, legal accuracy or full coverage. Manual excerpt repair is not automated. The application has not been validated for confidential client records, large productions or scanned documents. Human verification is required; review privacy, data retention and access controls before using real records. All benchmark documents are fictional.

No license has been selected yet; do not assume permission to redistribute or reuse this code beyond applicable rights.

V1.5 — Multi-Document Reconciliation (Experimental)

Expanded the workflow to accept multiple records requests and production attachments, incorporating document organization and input validation to support more complex public records matters. OCR integration is under development.
