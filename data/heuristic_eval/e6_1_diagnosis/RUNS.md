# E6.1 commands and test results

Run from the repository root in PowerShell.

```powershell
.\.venv\Scripts\python.exe data/heuristic_eval/e6_1_diagnosis/diagnose.py
.\.venv\Scripts\python.exe data/heuristic_eval/e6_1_diagnosis/diagnose.py --check
.\.venv\Scripts\python.exe -m unittest discover -s data/heuristic_eval/e6_1_diagnosis -v
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend/tests/test_heuristic_memory.py -q
.\.venv\Scripts\python.exe data/heuristic_eval/e6_provisional/evaluate.py --check
.\.venv\Scripts\python.exe backend/evaluate_e43_heuristic_refinement.py --check
.\.venv\Scripts\python.exe backend/tools/validate_golden_v1.py
```

- Generated and reproduced the diagnostic JSON for 19 missed labels across 18 cases. Traces recorded 23 windows failing trigger conjunction first and five failing required context first.
- All 4 diagnostic tests passed.
- All 31 existing heuristic retriever tests passed.
- The E6 artifact check reproduced the frozen results. The E4.3 replay passed all recorded gates.
- The Golden v1 validator passed for 50 provisional cases, 18 heuristics, and 7 types.
