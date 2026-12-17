import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from fastapi.testclient import TestClient

from application.adapters.llm import LLMError, LLMResult
from application.analysis import run
from application.main import app, basis, frontend
from application.modules.legal_basis.basis import attach
from application.modules.legal_retrieval import kb
from tests.docx_fixtures import plain_docx

CONTRACT = ("HỢP ĐỒNG THUÊ PHÒNG\nĐiều 1. Tiền cọc\nBên B đặt cọc 2 tháng tiền thuê. Bên A không hoàn trả tiền cọc "
            "trong mọi trường hợp.\nĐiều 2. Lãi chậm trả\nBên B chậm trả thì chịu lãi 2% mỗi ngày trên số tiền chậm trả.\n"
            "Điều 3. Điều khoản chung\nHai bên cam kết thực hiện đúng các điều khoản trên; hợp đồng lập thành 02 bản "
            "có giá trị như nhau, mỗi bên giữ 01 bản.\n").encode()


def reply(obj):
    return LLMResult(json.dumps(obj, ensure_ascii=False), "stop", {}, "p", "m")


def fake_chat(task, messages, **kw):
    """detect answers for the DEP group only; legal_pick picks C1; explain writes a valid explanation."""
    prompt = messages[0]["content"]
    if task == "detect":
        if "[B-DEP-04]" in prompt:
            return reply({"findings": [{"code": "B-DEP-04", "kind": "present", "issue": "mất cọc",
                                        "quote": "Bên A không hoàn trả tiền cọc trong mọi trường hợp."}]})
        return reply({"findings": []})
    if task == "legal_pick":
        return reply({"basis": [{"id": "C1", "why": "đặt cọc"}]})
    return reply({"summary": "Bạn có thể mất cọc [L1].", "recommendation": "Đề nghị ghi rõ thời hạn hoàn cọc."})


class FakeRetriever:
    def search(self, query, k=5, law=None):
        return []


class Analysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # A clean checkout has no runtime cache. Tests build an isolated KB.
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.db = Path(directory.name) / "legal_kb.db"
        kb.build(db_path=cls.db)

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        for target, value in [(run, Path(d.name)), ]:
            p = mock.patch.object(target, "RUNS_DIR", value)
            p.start()
            self.addCleanup(p.stop)
        for p in (mock.patch.dict(os.environ, {"STRUCTURE_LLM": "off", "DETECTION_MODE": "group",
                                               "EXPLANATION_CONTEXT_PACKET": "0"}),
                  mock.patch.object(basis, "DEFAULT_DB", self.db),
                  mock.patch("application.analysis.run.m4.attach",
                             side_effect=lambda findings: attach(findings, db_path=self.db)),
                  mock.patch("application.modules.legal_basis.basis.default_retriever",
                             return_value=(FakeRetriever(), [])),
                  mock.patch("application.adapters.llm.chat", side_effect=fake_chat)):
            p.start()
            self.addCleanup(p.stop)
        self.client = TestClient(app, base_url="http://127.0.0.1")

    def assert_upload_result(self):
        r = self.client.post("/analyses", files={"file": ("hd.txt", CONTRACT, "text/plain")})
        self.assertEqual(r.status_code, 201)
        rid = r.json()["id"]
        rec = self.client.get(f"/analyses/{rid}").json()      # TestClient runs the background task before returning
        self.assertEqual((rec["status"], rec["error"]), ("done", None), rec.get("error"))
        self.assertEqual([f["code"] for f in rec["findings"]], ["B-DEP-04"])
        item = rec["items"][0]
        self.assertEqual((item["codes"], item["clause"]), (["B-DEP-04"], "Điều 1"))
        self.assertIn("Bạn có thể mất cọc", item["explanation"]["summary"])
        self.assertEqual(item["risks"][0]["severity"], "HIGH")       # the row, for the UI
        self.assertEqual(len(rec["calls"]["detect"]), 7)       # one per taxonomy group
        self.assertIn("detect", rec["versions"]["models"])
        self.assertIn("text", rec["document"])
        self.assertTrue(item["basis"])
        self.assertEqual(item["basis"][0]["provenance"]["document_number"], "91/2015/QH13")
        self.assertEqual(item["basis"][0]["provenance"]["status"], "text_verified")
        self.assertNotIn("raw", rec["calls"]["explain"][0])

    def test_post_then_poll_gives_the_whole_result(self):
        self.assert_upload_result()

    def test_successful_run_is_retained_until_deleted(self):
        rid = self.client.post("/analyses", files={"file": ("hd.txt", CONTRACT)}).json()["id"]
        self.assertEqual(self.client.get(f"/analyses/{rid}").json()["status"], "done")
        self.assertTrue((run.RUNS_DIR / f"{rid}.upload").exists())
        self.assertEqual(self.client.delete(f"/analyses/{rid}").status_code, 204)
        self.assertFalse(list(run.RUNS_DIR.glob(f"{rid}.*")))

    def test_unreadable_file_fails_with_the_ingest_code(self):
        rid = self.client.post("/analyses", files={"file": ("x.txt", b"ngan qua", "text/plain")}).json()["id"]
        rec = self.client.get(f"/analyses/{rid}").json()
        self.assertEqual((rec["status"], rec["stage"], rec["error"]["code"]), ("failed", "ingest", "no_text"))

    def test_existing_run_does_not_present_legacy_or_stale_citations(self):
        rid = self.client.post("/analyses", files={"file": ("hd.txt", CONTRACT, "text/plain")}).json()["id"]
        with mock.patch.object(basis, "DEFAULT_DB", self.db.with_name("missing.db")):
            stale = self.client.get(f"/analyses/{rid}").json()
        self.assertEqual(stale["items"][0]["basis"], [])
        self.assertIsNone(stale["items"][0]["explanation"])
        self.assertTrue(stale["warnings"])
        record = run.load(rid)
        del record["citation_policy"]
        with mock.patch.object(run, "load", return_value=record):
            legacy = self.client.get(f"/analyses/{rid}").json()
        self.assertEqual(legacy["items"][0]["basis"], [])
        self.assertIsNone(legacy["items"][0]["explanation"])

    def test_docx_and_text_pdf_still_complete(self):
        cases = [("hd.docx", plain_docx(CONTRACT.decode(), running=False)),
                 ("hd.pdf", b"%PDF-1.7 mocked")]
        with mock.patch("application.modules.ingestion.ingest._pdftotext", return_value=[CONTRACT.decode()]), \
             mock.patch("application.modules.ingestion.ingest._pdf_page_count", return_value=1):
            for filename, data in cases:
                with self.subTest(filename=filename):
                    response = self.client.post("/analyses", files={"file": (filename, data)})
                    self.assertEqual(response.status_code, 201)
                    rec = self.client.get(f"/analyses/{response.json()['id']}").json()
                    self.assertEqual(rec["status"], "done", rec.get("error"))
                    self.assertTrue(rec["items"])

    def test_images_and_mixed_pdfs_fail_before_detection(self):
        with mock.patch("application.modules.ingestion.ingest._pdftotext", return_value=[CONTRACT.decode(), ""]), \
             mock.patch("application.modules.ingestion.ingest._pdf_page_count", return_value=2), \
             mock.patch("application.analysis.run.detection.run") as detect:
            for filename, data in [("photo.png", b"\x89PNG\r\n\x1a\n" + b"0" * 64),
                                   ("renamed.pdf", b"\xff\xd8\xff" + b"0" * 64)]:
                with self.subTest(filename=filename):
                    response = self.client.post("/analyses", files={"file": (filename, data)})
                    self.assertEqual(response.status_code, 415)
            response = self.client.post("/analyses", files={"file": ("mixed.pdf", b"%PDF-1.7 mocked")})
            rec = self.client.get(f"/analyses/{response.json()['id']}").json()
            self.assertEqual((rec["status"], rec["stage"], rec["error"]["code"]),
                             ("failed", "ingest", "no_text"))
            self.assertEqual(rec["items"], [])
            detect.assert_not_called()

    def test_demo_advertises_only_supported_formats(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})
        response = self.client.get("/demo")
        self.assertEqual(response.status_code, 200)
        self.assertIn('accept=".pdf,.docx,.doc,.txt"', response.text)

    def test_model_down_fails_detection_but_a_later_stage_only_warns(self):
        with mock.patch("application.adapters.llm.chat", side_effect=LLMError("p: HTTP 503")):
            rid = self.client.post("/analyses", files={"file": ("hd.txt", CONTRACT, "text/plain")}).json()["id"]
        rec = self.client.get(f"/analyses/{rid}").json()
        self.assertEqual((rec["status"], rec["error"]["code"]), ("failed", "llm_error"))

        def explain_down(task, messages, **kw):
            if task == "explain":
                raise LLMError("p: HTTP 503")
            return fake_chat(task, messages, **kw)
        with mock.patch("application.adapters.llm.chat", side_effect=explain_down):
            rid = self.client.post("/analyses", files={"file": ("hd.txt", CONTRACT, "text/plain")}).json()["id"]
        rec = self.client.get(f"/analyses/{rid}").json()
        self.assertEqual(rec["status"], "done")
        self.assertIsNone(rec["items"][0]["explanation"])
        self.assertTrue(any("HTTP 503" in w["message"] for w in rec["warnings"] if w["stage"] == "explain"))

    def test_unknown_or_malicious_ids_are_404(self):
        for rid in ("0123456789ab", "..%2F..%2Fllm", "x" * 12):
            self.assertEqual(self.client.get(f"/analyses/{rid}").status_code, 404, rid)
        self.assertEqual(self.client.post("/analyses", files={"file": ("e.txt", b"", "text/plain")}).status_code, 400)

    def test_production_frontend_and_api_share_origin(self):
        with tempfile.TemporaryDirectory() as directory:
            dist = Path(directory)
            (dist / "assets").mkdir()
            index = ('<div id="root"></div><script type="module" src="/assets/app.js"></script>'
                     '<link rel="stylesheet" href="/assets/app.css">')
            (dist / "index.html").write_text(index, encoding="utf-8")
            (dist / "assets" / "app.js").write_text("export {}", encoding="utf-8")
            (dist / "assets" / "app.css").write_text("body {}", encoding="utf-8")
            with mock.patch.object(frontend, "DIST", dist), mock.patch.object(basis, "DEFAULT_DB", self.db):
                headers = {"Accept": "text/html"}
                root = self.client.get("/")
                self.assertEqual((root.status_code, root.text), (200, index))
                self.assertEqual(self.client.head("/").status_code, 200)
                for url, media in (("/assets/app.js", "javascript"), ("/assets/app.css", "text/css")):
                    response = self.client.get(url)
                    self.assertEqual(response.status_code, 200)
                    self.assertIn(media, response.headers["content-type"])
                self.assertEqual(self.client.get("/review/current", headers=headers).text, index)
                for url in ("/review/current.json", "/assets/missing.js", "/assets/%2e%2e/index.html",
                            "/analyses/abc", "/analyses/abc/extra", "/docs/missing"):
                    response = self.client.get(url, headers=headers)
                    self.assertEqual(response.status_code, 404, url)
                    self.assertIn("application/json", response.headers["content-type"])
                self.assertEqual(self.client.get("/analyses", headers=headers).status_code, 405)
                self.assertEqual(self.client.get("/review/current").status_code, 404)
                ready = self.client.get("/ready")
                self.assertEqual(ready.status_code, 200)
                self.assertEqual(ready.json(), {"status": "ready", "checks": {
                    "frontend": "ok", "legal_kb": "ok", "runs": "ok"}})
                self.assert_upload_result()

                (dist / "assets" / "app.js").write_bytes(b"")
                self.assertEqual(self.client.get("/ready").json()["checks"]["frontend"], "unavailable")
                (dist / "assets" / "app.js").unlink()
                self.assertEqual(self.client.get("/ready").status_code, 503)
                (dist / "index.html").write_text("Not a Vite build", encoding="utf-8")
                self.assertEqual(self.client.get("/ready").status_code, 503)
                (dist / "index.html").unlink()
                self.assertEqual(self.client.get("/").status_code, 503)
                self.assertEqual(self.client.get("/review/current", headers=headers).status_code, 503)
                self.assertEqual(self.client.get("/health").status_code, 200)

    def test_readiness_reports_missing_runtime_dependencies(self):
        with mock.patch.object(basis, "DEFAULT_DB", self.db.with_name("missing.db")), \
             mock.patch.object(run, "RUNS_DIR", self.db):
            response = self.client.get("/ready")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["checks"]["legal_kb"], "unavailable")
        self.assertEqual(response.json()["checks"]["runs"], "unavailable")

    def test_built_assets_and_upload(self):
        if not (frontend.DIST / "index.html").is_file():
            self.skipTest("Build frontend/dist to exercise the actual Vite output")
        with mock.patch.object(basis, "DEFAULT_DB", self.db):
            root = self.client.get("/")
            self.assertEqual(root.status_code, 200)
            self.assertIn('id="root"', root.text)
            assets = frontend.BuildAssets()
            assets.feed(root.text)
            for url in assets.scripts + assets.styles:
                self.assertEqual(self.client.get(url).status_code, 200, url)
            self.assertEqual(self.client.get("/ready").status_code, 200)
            self.assert_upload_result()


if __name__ == "__main__":
    unittest.main()
