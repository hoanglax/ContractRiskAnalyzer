# ContractRiskAnalyzer v1.0 academic release notes

**DEMO READY. LEGAL PRODUCTION NO-GO.** The academic profile is a private, loopback-only demonstration for one operator using synthetic Vietnamese residential rental contracts and a mocked provider. [Academic handoff and readiness evidence](26-academic-handoff.md)

## Workflow

- Upload UTF-8 TXT, DOCX, text PDF or legacy DOC up to 10 MiB. Scanned PDFs require a text-bearing copy.
- Review the external processing disclosure and acknowledge it before upload. The app shows highlighted contract passages, available verified legal excerpts with source links, and Vietnamese explanations.
- A partial result identifies missing support or explanations and shows stage warnings. Use the saved result URL to reopen a run. If a restart interrupts processing, submit a new run deliberately. Use confirmed deletion to remove a terminal run and its local artifacts.

## Installation and profiles

Use the isolated Compose profile on port 18167 for the repeatable demo and evaluation. The standard profile below starts the ordinary loopback application. Use Docker Desktop in Linux containers mode and Docker Compose. From the repository root, copy `.env.example` to `.env` if needed and run:

```powershell
docker compose config --quiet
docker compose up --build --wait
```

Open `http://127.0.0.1:8000/`. The service can start without a provider credential. External analysis requires configured access and operator consent. The free-model override has a separate one-shot admission budget. This verification used synthetic data and made zero live model requests. [Operator runbook](15-release-runbook.md) · [Free smoke configuration](17-openrouter-free-smoke.md)

Short-term Memory can supply related clauses within the packaged message budget and records metadata about their dispatch. Long-term Memory uses an approved-only guard. All 18 current heuristics are drafts, so the shipped seed contributes zero heuristic guidance.

## Known limits

The application withholds unsupported citations and indicates gaps in verified source coverage. Legal applicability and Explanation quality still require independent review. Loopback deployment assumes a trusted local host. Local deletion applies to application artifacts, with separately managed backups and provider-held copies subject to their own retention. Public deployment and legal production remain gated by the legal, live acceptance, deployment and privacy checks in the audit. The build also reported npm audit findings that remain untriaged for production.
