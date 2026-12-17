"""Run existing v1.0 offline checks and collect a fresh evidence bundle."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("all", "host", "packaged"), default="all")
    parser.add_argument("--docker-context")
    parser.add_argument("--review-python", type=Path, default=Path(sys.executable))
    parser.add_argument("--candidate-db", type=Path, help="Mount an isolated release candidate SQLite DB read-only")
    args = parser.parse_args()
    if args.candidate_db and (args.suite == "host" or not args.candidate_db.is_file()):
        parser.error("--candidate-db needs an existing SQLite file and the packaged suite")
    output = Path(mkdtemp(prefix="cra-v1-evidence-"))
    print(f"Evidence directory: {output}", flush=True)
    env = {
        **os.environ,
        "HF_HUB_OFFLINE": "1",
        "TRANSFORMERS_OFFLINE": "1",
        "EXPLANATION_CONTEXT_PACKET": "0",
        "EXPLANATION_SHORT_TERM_CONTEXT": "0",
        "OPENROUTER_API_KEY": "",
        "OPENROUTER_FREE_SMOKE_API_KEY": "",
        "PYTHONPATH": str(ROOT / "backend"),
        "PYTHONUTF8": "1",
        "KB_TOKENIZER": "pairs",
    }
    env.pop("PACKAGED_AUDIT_ORIGIN", None)
    checks = {}

    def run(label, command, cwd=ROOT, overrides=None):
        print(label, flush=True)
        with (output / f"{label}.log").open("wb") as log:
            try:
                code = subprocess.run(command, cwd=cwd, env={**env, **(overrides or {})},
                                      stdout=log, stderr=subprocess.STDOUT).returncode
            except OSError as error:
                log.write(str(error).encode("utf-8"))
                code = 1
        checks[label] = {"exit_code": code, "log": f"{label}.log"}
        print(f"  exit {code}", flush=True)
        return code == 0

    python = [sys.executable]
    pytest = ["-m", "pytest", "-q", "-rs", "-p", "no:cacheprovider"]

    def run_pytest(label, paths, cwd=ROOT):
        run(label, python + pytest + ["--basetemp", str(output / f"{label}-tmp"), *paths], cwd)

    docker = ["docker"] + (["--context", args.docker_context] if args.docker_context else [])
    compose = docker + ["compose", "--env-file", ".env.example", "-f", "docker-compose.yml"]
    frontend = ROOT / "frontend"
    if args.suite != "packaged":
        run_pytest("backend", ["backend/tests"])
        for directory in sorted((ROOT / "data/heuristic_eval").iterdir()):
            if any(directory.glob("test_*.py")):
                # Historical suites use local module names such as evaluate.
                run_pytest(directory.name, ["."], directory)
        run("review-tool", [str(args.review_python.resolve()), "-m", "unittest", "discover", "-v"],
            ROOT / "tools/golden_review")
        run("golden-validator", python + ["backend/tools/validate_golden_v1.py"])
        run("evidence-validator", python + ["backend/tools/validate_heuristic_evidence.py"])
        for measurement in ("legal", "short"):
            run(f"replay-{measurement}", python + ["data/evaluation_audit/measure.py", measurement,
                                                   "--output", str(output / f"{measurement}.json")])
        if checks["replay-short"]["exit_code"] == 0:
            run("freeze-pack", python + ["tools/release_v1/freeze_pack.py",
                                         "--short-replay", str(output / "short.json"),
                                         "--output", str(output / "defense-freeze-v1.json")])
        run("compose-base", compose + ["config", "--quiet"])
        run("compose-free", compose + ["-f", "docker-compose.free-smoke.yml", "config", "--quiet"])
        npm = ["cmd.exe", "/d", "/c", "npm.cmd"] if os.name == "nt" else ["npm"]
        run("frontend-lint", npm + ["run", "lint"], frontend)
        run("frontend-build", npm + ["run", "build"], frontend)
        run("frontend-unit", ["node", "--test", "workflow.test.mjs", "legal-evidence.test.mjs"], frontend)
        run("frontend-browser", ["node", "--test", "workflow.browser.test.mjs"], frontend)

    if args.suite != "host":
        project = "cra-academic-" + uuid4().hex[:10]
        print(f"Isolated Docker project: {project}", flush=True)
        dc = compose + ["-p", project, "-f", "tools/release_v1/compose.mock.yml"]
        if args.candidate_db:
            override = output / "compose.candidate.json"
            override.write_text(json.dumps({"services": {"backend": {"volumes": [{
                "type": "bind", "source": args.candidate_db.resolve().as_posix(),
                "target": "/app/backend/cache/legal_kb.db", "read_only": True,
            }]}}}), encoding="utf-8")
            dc += ["-f", str(override)]
        check = dc + ["exec", "-T", "backend", "python", "/app/audit/check_packaged.py"]
        try:
            if run("packaged-start", dc + ["up", "--build", "--wait"]):
                run("packaged-image", dc + ["images", "backend"])
                run("packaged-legal-retrieval", dc + ["run", "--rm", "--no-deps", "-T", "--entrypoint", "python",
                    "backend", "-m", "application.modules.legal_retrieval.eval", "--split", "test",
                    "--mode", "hybrid", "--tag", "80m", "--store", "qdrant"])
                run("packaged-api", check + ["verify"])
                run("packaged-browser", ["node", "--test", "--test-name-pattern=packaged",
                                         "workflow.browser.test.mjs"], frontend,
                    {"PACKAGED_AUDIT_ORIGIN": "http://127.0.0.1:18167"})
                if (run("packaged-hold", check + ["hold"])
                        and run("packaged-restart", dc + ["restart", "--timeout", "1", "backend"])
                        and run("packaged-ready", dc + ["up", "--wait"])):
                    run("packaged-recovery", check + ["recovered"])
        finally:
            run("packaged-down", dc + ["down"])
    (output / "checks.json").write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")
    return int(any(row["exit_code"] for row in checks.values()))


if __name__ == "__main__":
    sys.exit(main())
