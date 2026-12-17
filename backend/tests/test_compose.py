import json
import os
from pathlib import Path
import shutil
import subprocess

import pytest


def test_compose_packages_a_loopback_application():
    docker = shutil.which("docker")
    if docker is None or subprocess.run(
        [docker, "compose", "version"], capture_output=True,
    ).returncode != 0:
        pytest.skip("Docker Compose CLI unavailable")

    repo = Path(__file__).resolve().parents[2]
    output = subprocess.run(
        [docker, "compose", "--env-file", ".env.example", "-f", "docker-compose.yml",
         "config", "--no-env-resolution", "--format", "json"],
        cwd=repo, env={**os.environ, "PORT": "8000", "EXPLANATION_CONTEXT_PACKET": "0",
                       "EXPLANATION_SHORT_TERM_CONTEXT": "0", "RUN_TRACE_MODE": "full",
                       "EXPLANATION_CONTEXT_WINDOW": "1048576", "EXPLANATION_SHORT_TERM_CONTRACT_BYTES": "999999",
                       "PIPELINE_LLM_CONFIG": "dev-profile.toml", "RELEASE_SMOKE_MODE": "1"},
        capture_output=True, text=True,
    )
    assert output.returncode == 0, output.stderr
    backend = json.loads(output.stdout)["services"]["backend"]
    assert backend["build"]["dockerfile"] == "backend/Dockerfile"
    assert len(backend["ports"]) == 1
    assert backend["ports"][0]["host_ip"] == "127.0.0.1"
    assert backend["ports"][0]["published"] == "8000"
    assert backend["ports"][0]["target"] == 8000
    assert any(mount["source"] == "runs" and mount["target"] == "/app/runs"
               for mount in backend["volumes"])
    assert "http://127.0.0.1:8000/ready" in " ".join(backend["healthcheck"]["test"])
    assert backend["environment"] == {
        "MEMORY_RELEASE_PROFILE": "1", "EXPLANATION_CONTEXT_PACKET": "1",
        "EXPLANATION_SHORT_TERM_CONTEXT": "1", "EXPLANATION_CONTEXT_WINDOW": "18000",
        "EXPLANATION_SHORT_TERM_CONTRACT_BYTES": "4096", "RUN_TRACE_MODE": "metadata",
        "PIPELINE_LLM_CONFIG": "/app/backend/llm.openrouter.toml", "RUNS_DIR": "/app/runs",
        "DETECTION_MODE": "group", "RELEASE_SMOKE_MODE": "1",
    }
