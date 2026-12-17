"""Launch the packaged API with a deterministic chat transport for release tests."""
import io
import json
import os
from pathlib import Path
import re
import time

import uvicorn

from application.adapters import llm

RUNS = Path("/app/audit-runs")
if os.environ.get("RELEASE_AUDIT_MODE") != "1" or os.environ.get("RUNS_DIR") != str(RUNS):
    raise SystemExit("The release mock requires isolated audit storage.")

ANCHORS = (
    ("B-DEP-02", "Bên cho thuê có quyền giữ toàn bộ khoản tiền đặt cọc theo Điều 12 kể cả khi bên cho thuê vi phạm nghĩa vụ bàn giao nhà."),
    ("B-TRM-03", "Nếu bên thuê chấm dứt hợp đồng trước thời hạn mà không được bên cho thuê đồng ý, bên cho thuê được giữ toàn bộ khoản tiền đặt cọc quy định tại Điều 3."),
)
RAW_MARKER = "AUDIT_PRIVATE_PROVIDER_RESPONSE"
DEMO_PASSAGES = {"B-DEP-02": "blds_2015, Điều 328, 2", "B-TRM-03": "blds_2015, Điều 428, 1"}


def reply(content, finish="stop"):
    return io.BytesIO(llm.json_bytes({"choices": [{"message": {"content": content}, "finish_reason": finish}]}))


def transport(request, timeout):
    if request.full_url != "https://openrouter.ai/api/v1/chat/completions":
        raise AssertionError("Unexpected model transport")
    body = json.loads(request.data)
    messages = body["messages"]
    prompt = messages[0]["content"]
    if "AUDIT_HOLD_DETECTION" in prompt:
        time.sleep(120)
    if messages[0]["role"] == "system":
        packet = json.loads(messages[1]["content"])
        assert packet["guidance"] == []
        assert len(llm.json_bytes(messages)) <= 11744
        clauses = packet["contract"]
        assert any(c["relation"] == "reference" for c in clauses)
        if (RUNS / ".audit-reject-explanation").exists():
            return reply(encode({"summary": "Vấn đề cần xem xét [L99].", "recommendation": "Hãy hỏi lại."}))
        summary = "Cần làm rõ khoản tiền giữ lại."
        if packet["legal_passages"]:
            summary += " Đối chiếu đoạn luật tham khảo [L1]."
        return reply(encode({"summary": summary,
                             "recommendation": "Hỏi khi nào khoản tiền được hoàn lại."}))
    if "DANH SÁCH RỦI RO:" in prompt:
        if "AUDIT_FAIL_DETECTION" in prompt:
            return reply(RAW_MARKER)
        if "[B-AUT-05]" in prompt and "hết giới hạn đầu ra" not in prompt:
            return reply(RAW_MARKER, "length")
        assert RAW_MARKER not in prompt
        return reply(encode({"findings": [
            {"code": code, "kind": "present", "quote": quote, "issue": "Điều kiện giữ tiền cần được làm rõ."}
            for code, quote in ANCHORS if f"[{code}]" in prompt and quote in prompt
        ]}))
    if "CÁC ĐOẠN ỨNG VIÊN:" in prompt:
        match = re.search(r"^RỦI RO: \[([^\]]+)\]", prompt, re.MULTILINE)
        code = match[1] if match else ""
        if (RUNS / ".audit-withhold-basis").exists() and code == "B-TRM-03":
            return reply(encode({"basis": []}))
        passage = DEMO_PASSAGES.get(code)
        candidate = re.search(rf"^\[(C\d+)\] {re.escape(passage)}$", prompt, re.MULTILINE) if passage else None
        return reply(encode({"basis": [candidate[1]] if candidate else []}))
    raise AssertionError("Unexpected inference task")


def encode(value):
    return llm.json_bytes(value).decode("utf-8")


llm._OPENER.open = transport
uvicorn.run("application.main:app", host="0.0.0.0", port=8000, access_log=False)
