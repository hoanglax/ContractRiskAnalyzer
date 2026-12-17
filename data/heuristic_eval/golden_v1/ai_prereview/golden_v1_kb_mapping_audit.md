# Golden Set v1 — KB Mapping Audit (AI-assisted; not Human Review)

## Scope

Checked the 50 synthetic candidate scenarios against 18 draft heuristics in `vn_residential_rental.json`, version 1.0.0. Did not run the production retriever, adjudicate legal questions, or alter original candidate labels.

## Results

- Focus heuristic with at least one matching mapped taxonomy code: **50/50**.
- Every positively expected heuristic with ≥1 mapped code: **28/28 positive cases**, all expected heuristic entries pass.
- Scenarios with at least one explicitly excluded heuristic that *also* maps to the scenario taxonomy: **24/50**. This is often intentional for hard negatives, not automatically an error.
- Positive cases where every trigger group of focus heuristic has a literal case-insensitive substring in `contract_text`: **0/28**. This is a **naive substring diagnostic**, not retriever recall, because production retrieval may use other signals such as taxonomy, fields, scoring, normalization, and expanded context.

## Implications

1. `risk_codes` are appropriate candidate signals; not enough alone to filter intentionally excluded heuristics in test cases.
2. Literal keyword gating would be brittle for paraphrases and cross-clause cases. Do not treat the 0/28 figure as measured production performance.
3. The taxonomy mapping audit checks correspondence with the current KB only; it **does not certify that the taxonomy codes are semantically correct**. Investigate anomalous codes and scenario labels separately.
4. All heuristics remain `draft`; no human or legal verification was performed.

## Follow-up

Use reviewed labels for final evaluation. If running before human adjudication, title every output **provisional AI-labeled evaluation**. Compare taxonomy-only, taxonomy+trigger/exclusion and current retriever behavior where implemented, with identical input/config. Keep baseline and E4.3 candidate separate and unchanged.
