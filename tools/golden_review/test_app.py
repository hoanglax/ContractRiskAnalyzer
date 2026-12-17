import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import review

try:
    from streamlit.testing.v1 import AppTest
except ModuleNotFoundError:
    AppTest = None


@unittest.skipIf(AppTest is None, "Install the Studio requirements to run the UI smoke test")
class StudioUITest(unittest.TestCase):
    def test_navigation_blind_review_save_and_dashboard(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            sheet = folder / "review.csv"
            with (review.SOURCE / "human-review-sheet.csv").open(encoding="utf-8-sig", newline="") as source:
                columns = next(csv.reader(source))
            with sheet.open("w", encoding="utf-8", newline="") as output:
                csv.writer(output).writerow(columns)
            store = review.Store(review.load_inputs(), folder / "annotations", sheet)
            with patch("review.Store", return_value=store):
                app = AppTest.from_file(Path(__file__).with_name("app.py"), default_timeout=30).run()
                self.assertFalse(app.exception)
                self.assertEqual(app.header[0].value, "GV1-001")
                app.button[1].click().run()
                self.assertEqual(app.header[0].value, "GV1-002")
                app.sidebar.text_input[0].set_value("SV-SMOKE").run()
                self.assertFalse(app.exception)
                self.assertFalse(any(e.label == "Gợi ý AI" for e in app.expander))
                app.text_area[0].set_value("Đánh giá độc lập")
                app.button[2].click().run()
                self.assertTrue(any(e.label == "Gợi ý AI" for e in app.expander))
                self.assertEqual(app.text_area[0].value, "Đánh giá độc lập")
                next(w for w in app.selectbox if w.label == "Quyết định về nhãn").set_value("ACCEPT")
                next(w for w in app.button if w.label == "Lưu quyết định").click().run()
                self.assertFalse(app.exception)
                saved = store.history()[("GV1-002", "SV-SMOKE")][-1]["assessment"]
                self.assertEqual(saved["decision"], "ACCEPT")
                self.assertEqual(saved["rationale"], "Đánh giá độc lập")
                app.sidebar.radio[0].set_value("Tiến độ và xuất dữ liệu").run()
                self.assertFalse(app.exception)
                self.assertEqual(len(app.dataframe[0].value), 50)
