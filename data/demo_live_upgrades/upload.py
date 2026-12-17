"""Upload the synthetic contract and record the actual HTTP exchanges."""

import argparse
import json
from pathlib import Path
import time
from urllib.error import URLError
from urllib.request import Request, urlopen
from uuid import uuid4

parser = argparse.ArgumentParser()
parser.add_argument("base")
parser.add_argument("output", type=Path)
parser.add_argument("--contract", type=Path, default=Path(__file__).with_name("contract.txt"))
args = parser.parse_args()
out = args.output
out.mkdir(exist_ok=True)


def request(path, **kwargs):
    req = Request(args.base + path, **kwargs)
    with urlopen(req, timeout=10) as response:
        body = response.read()
        return response.status, body


def save(name, data):
    (out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


for _ in range(60):
    try:
        status, health = request("/health")
        save("health.json", {"status": status, "body": json.loads(health)})
        break
    except URLError:
        time.sleep(1)
else:
    raise SystemExit("API startup timed out")

status, page = request("/demo")
save("demo-route.json", {"status": status, "html_bytes": len(page)})
boundary = uuid4().hex
content_type = f"multipart/form-data; boundary={boundary}"
contract = args.contract.read_bytes()
body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="contract.txt"\r\n'
        f'Content-Type: text/plain\r\n\r\n').encode() + contract + f"\r\n--{boundary}--\r\n".encode()
(out / "upload-body.multipart").write_bytes(body)
save("upload-request.json", {"method": "POST", "url": args.base + "/analyses",
                             "content_type": content_type, "body": "upload-body.multipart"})
status, raw = request("/analyses", data=body, headers={"Content-Type": content_type})
reply = json.loads(raw)
save("upload-response.json", {"status": status, "body": reply})
history = []
time.sleep(1)
for _ in range(450):
    status, raw = request("/analyses/" + reply["id"])
    run = json.loads(raw)
    state = {"http_status": status, "status": run["status"], "stage": run.get("stage")}
    if not history or history[-1] != state:
        history.append(state)
        save("poll-history.json", history)
    if run["status"] in {"done", "failed"}:
        (out / "analysis-response.json").write_bytes(raw)
        print(reply["id"], run["status"], run.get("stage"))
        break
    time.sleep(1)
else:
    raise SystemExit("Analysis poll timed out")
