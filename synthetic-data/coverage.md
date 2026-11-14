# Dataset coverage — v0.4

120 fictional resolved tickets; 17 approved fictional articles; 26 issue families.

## module_id

| Value | Count |
|---|---:|
| IAM | 26 |
| SCH | 15 |
| REG | 15 |
| DOC | 15 |
| BIL | 12 |
| COM | 12 |
| RPT | 13 |
| INT | 12 |

## resolution_quality

| Value | Count |
|---|---:|
| complete | 106 |
| incomplete | 7 |
| conflicting | 7 |

## handling

| Value | Count |
|---|---:|
| human_required | 51 |
| self_service | 69 |

## variant_type

| Value | Count |
|---|---:|
| seed | 30 |
| rephrased_question | 26 |
| incomplete_history | 6 |
| conflicting_history | 6 |
| guided_troubleshooting | 14 |
| repeat_incident | 38 |

The 90 added records are authored variants of the first 26 complete seed tickets. They broaden phrasing and historical-note quality, not unique product functionality. The original 30 records are retained with version/provenance metadata. All examples remain routine P3 issues. Dates and employee IDs are fictional. No population frequencies or business outcomes are implied.

Group by issue_family_id when splitting data. Keep evaluation questions and expected answers separate; never count paraphrases of indexed tickets as independent accuracy evidence. Incomplete and conflicting records preserve their historical resolved status without asserting valid procedures. Knowledge article content is unchanged from the reviewed baseline.


Owner correction in v0.4: duplicate merges require Clinic administrator; template publication requires Template administrator; sandbox event-reference repair requires Integration administrator. Corresponding article versions are 0.2. This corrects role metadata, not product functionality.
