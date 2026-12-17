# E6 reproduction and test results

Commands ran from the repository root in PowerShell with the existing backend virtual environment.

```powershell
.\.venv\Scripts\python.exe data/heuristic_eval/e6_provisional/evaluate.py
.\.venv\Scripts\python.exe data/heuristic_eval/e6_provisional/evaluate.py --check
.\.venv\Scripts\python.exe -m unittest discover -s data/heuristic_eval/e6_provisional -v
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend/tests/test_heuristic_memory.py backend/tests/test_context_packet.py backend/tests/test_taxonomy.py -q
.\.venv\Scripts\python.exe backend/tools/validate_golden_v1.py
.\.venv\Scripts\python.exe backend/tools/validate_heuristic_evidence.py
.\.venv\Scripts\python.exe backend/evaluate_e43_heuristic_refinement.py --check
```

- E6 generated and reproduced four derived artifacts. The primary cohort included 38 of 50 cases.
- E6 unit tests passed, 4/4.
- Retriever, context packet, and taxonomy tests reported 57 passed and 1 skipped.
- Golden v1 validation passed with 50 cases, 18 heuristics, 7 scenario types, and 13,575 duplicate comparisons.
- Evidence validation passed with 18 heuristics, 36 claims, 22 sources, and 55 evidence mappings.
- E4.3 replay passed all recorded gates, including frozen E4.2 A/B reproduction.

A wider run also included the existing Explanation evaluation tests.

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_heuristic_memory.py backend/tests/test_heuristic_explanation_evaluation.py backend/tests/test_context_packet.py backend/tests/test_taxonomy.py -q
```

That run reported 60 passed, 1 skipped, and 1 failure in `test_reports_reproduce_and_detect_wrong_expectation`. Direct replay without importing E6 reproduced the discrepancy. The current Explanation emits extra short-term-context warnings for AB-08 through AB-10 compared with the frozen Explanation fixture. E6 did not modify those modules or that fixture.
