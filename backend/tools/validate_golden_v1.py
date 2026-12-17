"""Validate the provisional Golden v1 package without importing retrieval code."""

import argparse
from collections import Counter
import csv
from difflib import SequenceMatcher
from hashlib import sha256
import io
from itertools import combinations, product
import json
from pathlib import Path
import re
import unicodedata


ROOT = Path(__file__).resolve().parents[2]
GOLD = ROOT / "data/heuristic_eval/golden_v1"
DOCS = ROOT / "docs/implementation/heuristic-evidence"
DATASET = GOLD / "candidate-scenarios.json"
SHEET = GOLD / "human-review-sheet.csv"
TYPES = {"positive", "negative", "paraphrase", "negation", "mixed_topic", "cross_clause", "ambiguous"}
REFERENCES = (
    "data/heuristic_eval/vn_residential_rental_v1.json",
    "data/heuristic_eval/vn_residential_rental_holdout_v2.json",
    "data/heuristic_eval/explanation_ab_v1.json",
    "data/heuristic_eval/e4_2/synthetic-scenarios.json",
    "data/context_eval/context_selection_synthetic_v1.json",
    "data/context_eval/offline_context_synthetic_v1.json",
)
REVIEW_FIELDS = ("reviewer", "review_date", "reviewer_decision", "reviewer_expected_ids",
                 "reviewer_excluded_ids", "reviewer_evidence_clause_ids", "reviewer_taxonomy_codes",
                 "reviewer_cross_clause", "refer_for_legal_review", "reviewer_notes")
AUTHORITY_MARKER = re.compile(
    r"https?://|www\.|\b(?:BLDS|QH\d+|NĐ-CP|DS-PT|DS-ST|VBHN)\b|"
    r"\b(?:bản án|án lệ|luật nhà ở|bộ luật dân sự|nghị định|thông tư)\b", re.IGNORECASE
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    def unique_keys(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), f"Duplicate JSON key in {path.name}")
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def validate(dataset, kb, candidate, registry, taxonomy):
    domain = dataset["domain"]
    require(dataset["schema_version"] == 1 and dataset["retrieval_evaluated"] is False
            and dataset["intended_use"] == "held_out_pending_human_review"
            and dataset["labels_generated_by"] == "AI"
            and dataset["offset_unit"] == "unicode_code_point_half_open",
            "Expected a held-out provisional dataset with Unicode offsets")
    risk_codes = {r["code"] for r in taxonomy["risks"]}
    catalog = {h["id"]: set(h["risk_codes"]) for h in kb["heuristics"]}
    require(len(catalog) == len(kb["heuristics"]) == 18
            and {h["id"]: set(h["risk_codes"]) for h in candidate["heuristics"]} == catalog
            and len(candidate["heuristics"]) == 18
            and all(h["domain"] == domain and h["provenance"]["status"] == "draft"
                    for h in kb["heuristics"] + candidate["heuristics"])
            and {h["heuristic_id"]: set(h["risk_codes"]) for h in registry["heuristic_reviews"]} == catalog,
            "Baseline, E4.3 and registry disagree on heuristic coverage")
    cases = dataset["cases"]
    require(len(cases) == 50 and [c["case_id"] for c in cases] == [f"GV1-{i:03}" for i in range(1, 51)],
            "Expected exactly 50 unique, ordered case IDs")
    for c in cases:
        case = c["case_id"]
        require(c["label_status"] == "pending_human_review" and c["reviewer_decision"] is None,
                f"{case}: label must remain provisional")
        require((c["scenario_origin"], c["source_type"], c["source_id"], c["text_origin"],
                 c["source_verification_status"]) ==
                ("ai_authored_synthetic_for_e5_1", "synthetic_contract", None, "synthetic", "not_applicable"),
                f"{case}: inconsistent synthetic provenance")
        require(c["scenario_type"] in TYPES and c["candidate_label_rationale"].strip(),
                f"{case}: missing scenario type or rationale")
        require(not AUTHORITY_MARKER.search(" ".join(filter(None, (
            c["contract_text"], c["candidate_label_rationale"], c["legal_question"]
        )))), f"{case}: unexpected legal authority marker")
        focus, expected, excluded = (c["focus_heuristic_id"], c["candidate_expected_heuristic_ids"],
                                     c["candidate_excluded_heuristic_ids"])
        require(focus in catalog and focus in expected + excluded and bool(excluded)
                and set(expected + excluded) <= catalog.keys()
                and len(set(expected + excluded)) == len(expected + excluded),
                f"{case}: invalid, duplicated or conflicting heuristic IDs")
        mapped = set().union(*(catalog[h] for h in (expected or [focus])))
        codes = c["relevant_taxonomy_codes"]
        require(bool(codes) and len(codes) == len(set(codes)) and set(codes) <= mapped & risk_codes,
                f"{case}: invalid or out-of-scope taxonomy code")
        if expected:
            require(all(set(codes) & catalog[h] for h in expected), f"{case}: expected heuristic lacks a taxonomy code")
        legal = c["legal_verification_required"]
        require(type(legal) is bool and c["legal_review_status"] == ("pending" if legal else "not_applicable")
                and (bool(c["legal_question"] and c["legal_question"].strip()) if legal else c["legal_question"] is None),
                f"{case}: inconsistent legal review")
        clauses = c["clauses"]
        contract = c["contract_text"]
        require(bool(clauses) and contract == "\n".join(p["text"] for p in clauses),
                f"{case}: contract and clauses differ")
        cursor = 0
        by_clause = {}
        for i, p in enumerate(clauses, 1):
            identifier = p["clause_id"]
            require(identifier == f"C{i:02}" and p["text"].strip() and p["start"] == cursor
                    and p["end"] == cursor + len(p["text"]) and contract[p["start"]:p["end"]] == p["text"],
                    f"{case}: invalid clause identity or offsets")
            by_clause[identifier] = p
            cursor = p["end"] + 1
        locations = c["evidence_locations"]
        require([e["clause_id"] for e in locations] == list(by_clause), f"{case}: incomplete evidence locations")
        for e in locations:
            p = by_clause[e["clause_id"]]
            require(p["start"] <= e["start"] < e["end"] <= p["end"]
                    and contract[e["start"]:e["end"]] == e["excerpt"]
                    and e["role"] in {"anchor", "supporting_clause", "distractor"},
                    f"{case}: invalid evidence slice or role")
        require(any(e["role"] == "anchor" for e in locations), f"{case}: missing review anchor")
        cross = c["requires_cross_clause_comparison"]
        related = c["related_clause_ids"]
        require(type(cross) is bool and (cross or c["scenario_type"] != "cross_clause")
                and (len(related) >= 2 if cross else not related)
                and cross == any(e["role"] == "supporting_clause" for e in locations)
                and len(set(related)) == len(related)
                and set(related) <= {e["clause_id"] for e in locations if e["role"] != "distractor"},
                f"{case}: invalid cross-clause references")
    require({c["scenario_type"] for c in cases} == TYPES
            and {h for c in cases for h in c["candidate_expected_heuristic_ids"]} == catalog.keys(),
            "Missing scenario type or positive heuristic coverage")
    return cases


def normalize(value):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFC", value).casefold()))


def shingles(value):
    tokens = value.split()
    return set(zip(tokens, tokens[1:], tokens[2:], tokens[3:]))


def leakage(cases):
    refs = []
    counts = {}
    for relative in REFERENCES:
        data = read(ROOT / relative)
        rows = data.get("scenarios") or data["cases"]
        counts[relative] = len(rows)
        for row in rows:
            body = row.get("text") or "\n".join(row.get("sections") or row["clauses"])
            refs.append((f"{Path(relative).name} / {row['id']}", normalize(body)))
    gold = [(c["case_id"], normalize(c["contract_text"])) for c in cases]
    distances = []
    flagged = []
    for scope, pairs in (("external", product(gold, refs)), ("internal", combinations(gold, 2))):
        for (left, a), (right, b) in pairs:
            sa, sb = shingles(a), shingles(b)
            jaccard = len(sa & sb) / len(sa | sb) if sa | sb else 0
            sequence = SequenceMatcher(None, a, b, autojunk=False).ratio()
            comparison = (scope, left, right, jaccard, sequence)
            distances.append(comparison)
            if a == b or jaccard >= 0.45 or sequence >= 0.82:
                flagged.append(comparison)
    require(not flagged, f"Exact or near duplicate candidates: {flagged[:10]}")
    return counts, distances


def ids(values):
    return ", ".join(f"`{v}`" for v in values) or "rỗng"


def review_rows(cases):
    for c in cases:
        yield dict(case_id=c["case_id"], scenario_type=c["scenario_type"], scenario_text=c["contract_text"],
                   evidence_clause_ids=";".join(e["clause_id"] for e in c["evidence_locations"]
                                                if e["role"] != "distractor"),
                   cross_clause_required="yes" if c["requires_cross_clause_comparison"] else "no",
                   candidate_expected_ids=";".join(c["candidate_expected_heuristic_ids"]),
                   candidate_excluded_ids=";".join(c["candidate_excluded_heuristic_ids"]),
                   candidate_taxonomy_codes=";".join(c["relevant_taxonomy_codes"]),
                   candidate_rationale=c["candidate_label_rationale"], legal_question=c["legal_question"] or "")


def sheet_text(cases):
    rows = list(review_rows(cases))
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=(*rows[0], *REVIEW_FIELDS), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def validate_sheet(cases):
    rows = list(review_rows(cases))
    with SHEET.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames == [*rows[0], *REVIEW_FIELDS], "Unexpected sheet columns")
        actual = list(reader)
    require(len(actual) == len(rows), "Review sheet must have one row per case")
    for got, expected in zip(actual, rows, strict=True):
        require(all(got[k] == v for k, v in expected.items())
                and all(got[k] is not None for k in REVIEW_FIELDS) and None not in got,
                f"{expected['case_id']}: review sheet input metadata was changed")


def review_document(cases):
    lines = [
        "# Golden Set v1 — Hồ sơ tình huống để rà soát", "",
        "50 tình huống tổng hợp mới. Nhãn do AI gợi ý và đều chờ người rà soát. "
        "Đọc tình huống trước khi xem gợi ý. Các mã điều C01, C02 chỉ có ý nghĩa trong từng ca.",
        "", "[Hướng dẫn gán nhãn](golden-v1-labeling-guide.md) · "
        "[Phiếu CSV](../../../data/heuristic_eval/golden_v1/human-review-sheet.csv)",
    ]
    for c in cases:
        lines += ["", f"## {c['case_id']} · {c['scenario_type']}", ""]
        roles = {e["clause_id"]: e["role"] for e in c["evidence_locations"]}
        for p in c["clauses"]:
            role = {"anchor": "đoạn chính", "supporting_clause": "đoạn đối chiếu", "distractor": "đoạn nhiễu"}
            lines.append(f"- **{p['clause_id']} · {role[roles[p['clause_id']]]}** — {p['text']}")
        lines += ["", f"**Gợi ý chọn.** {ids(c['candidate_expected_heuristic_ids'])}. {c['candidate_label_rationale']}", "",
                  f"**Đối chứng cần loại.** {ids(c['candidate_excluded_heuristic_ids'])}.", "",
                  f"**Mã rủi ro để tra cứu.** {ids(c['relevant_taxonomy_codes'])}.", "",
                  f"**Cần so nhiều điều.** {ids(c['related_clause_ids']) if c['related_clause_ids'] else 'Không bắt buộc'}.", "",
                  f"**Câu hỏi pháp lý.** {c['legal_question'] or 'Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.'}"]
    return "\n".join(lines) + "\n"


def coverage_document(cases, refs, distances, inputs):
    positive = Counter(h for c in cases for h in c["candidate_expected_heuristic_ids"])
    focus = Counter(c["focus_heuristic_id"] for c in cases)
    excluded = Counter(h for c in cases for h in c["candidate_excluded_heuristic_ids"])
    types = Counter(c["scenario_type"] for c in cases)
    legal = sum(c["legal_verification_required"] for c in cases)
    cross = sum(c["requires_cross_clause_comparison"] for c in cases)
    spans = sum(len(c["evidence_locations"]) for c in cases)
    lines = [
        "# Golden Set v1 — Độ bao phủ và kiểm tra rò rỉ", "",
        f"Kiểm tra đạt với **{len(cases)} ca ứng viên**, {len(positive)}/18 heuristic có nhãn dương đề xuất "
        f"và {spans} vị trí bằng chứng khớp lát cắt Unicode. "
        f"Có {sum(not c['candidate_expected_heuristic_ids'] for c in cases)} ca nhãn rỗng và "
        f"{sum(len(c['candidate_expected_heuristic_ids']) > 1 for c in cases)} ca đa nhãn.",
        "", f"Xuất xứ toàn bộ là tình huống hợp đồng tổng hợp do AI viết riêng cho E5.1. "
        f"Có {legal} ca cần chuyển câu hỏi pháp lý và {len(cases)-legal} ca không cần trong phạm vi gán nhãn. "
        "Không có ca trích dẫn hoặc chuyển thể từ tranh chấp. Tất cả nhãn chờ rà soát và chưa chạy retrieval.",
        "", "## Theo heuristic", "",
        "| Heuristic | Ca lấy làm trọng tâm | Ca gợi ý chọn | Ca gợi ý loại |", "| --- | ---: | ---: | ---: |",
    ]
    for identifier in sorted(positive):
        lines.append(f"| `{identifier}` | {focus[identifier]} | {positive[identifier]} | {excluded[identifier]} |")
    lines += ["", "## Theo loại", "", "| Loại | Số ca |", "| --- | ---: |"]
    for kind, count in sorted(types.items()):
        lines.append(f"| `{kind}` | {count} |")
    lines += ["", "## So với dữ liệu đã có", "",
              "| Tệp đầu vào | Ca |", "| --- | ---: |"]
    for relative, count in refs.items():
        lines.append(f"| `{relative}` | {count} |")
    lines += ["", "So toàn văn sau chuẩn hóa NFC, chữ thường, bỏ dấu câu và rút gọn khoảng trắng, giữ dấu tiếng Việt. "
              "Đánh dấu trùng chính xác, Jaccard cụm 4 token từ 0,45 hoặc SequenceMatcher từ 0,82. "
              "Kiểm tra cả các cặp trong tập mới và giữa tập mới với các đầu vào trên.", "",
              "| Phạm vi | Số cặp | Trùng hoặc gần trùng qua ngưỡng | Jaccard cao nhất | SequenceMatcher cao nhất |",
              "| --- | ---: | ---: | --- | --- |"]
    for scope, label in (("external", "Tập mới với tập cũ"), ("internal", "Trong tập mới")):
        rows = [r for r in distances if r[0] == scope]
        jmax = max(rows, key=lambda r: r[3])
        smax = max(rows, key=lambda r: r[4])
        lines.append(f"| {label} | {len(rows)} | 0 | {jmax[3]:.3f} · {jmax[1]} / {jmax[2]} | "
                     f"{smax[4]:.3f} · {smax[1]} / {smax[2]} |")
    lines += [
        "", "Kiểm tra thêm rằng sáu tệp phát triển và các script đánh giá hiện có không chứa ID tập mới "
        "hoặc tham chiếu tới thư mục tập mới. Các script đang trỏ đến đầu vào riêng. "
        "Tập E5.1 nằm ngoài các đầu vào đó và không được dùng để chọn trigger.",
        "", "Đọc thêm hai cặp gần nhất với dữ liệu cũ. GV1-043 có tin nhắn giao nhiệm vụ giữ chìa và "
        "yêu cầu chuyển tiền vào ví của người trông coi; VN-07 dựa trên việc tên giấy chứng nhận khác tên người ký. "
        "GV1-036 thay đầu mối liên lạc và giữ nguyên bảng giá; E42-120 thay giá cùng kỳ nên kiểm tra xung đột. "
        "Các cặp vẫn chia sẻ chủ đề và cần người gán nhãn độc lập đối chiếu.",
        "", "**Rủi ro còn lại.** Ngưỡng đo theo chữ không phát hiện mọi bản diễn đạt tương đương. "
        "Người soạn đã biết taxonomy, mục tiêu heuristic và kết quả nghiên cứu trước đó. "
        "Cần người rà soát độc lập đối chiếu các cặp gần nhất ở trên và sửa hoặc thay ca nếu thấy lặp về tình huống. "
        "Đây là tập giữ lại cho đánh giá sau khi khóa nhãn, với mức độ độc lập về nhãn còn chờ người rà soát.",
        "", "## Khối lượng rà soát", "",
        f"Một lượt có 50 dòng để quyết định, gồm {cross} ca bắt buộc so nhiều điều. "
        f"Có {legal} câu hỏi để phân luồng pháp lý. Rà từng nhóm nhỏ và lưu ý kiến bất đồng trước khi khóa tập.",
        "", "## Dấu vết dữ liệu", "",
        "| Đầu vào | SHA-256 |", "| --- | --- |",
    ]
    for path in inputs:
        lines.append(f"| `{path.relative_to(ROOT).as_posix()}` | `{sha256(path.read_bytes()).hexdigest()}` |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-package", action="store_true", help="Generate Markdown and initialize missing CSV")
    args = parser.parse_args()
    paths = [ROOT / p for p in (
        "data/heuristics/vn_residential_rental.json", "data/heuristic_eval/e4_3/selective-candidate-knowledge.json",
        "data/heuristic_evidence/registry.json", "data/taxonomy/taxonomy.json",
    )]
    cases = validate(read(DATASET), *(read(path) for path in paths))
    counts, distances = leakage(cases)
    for path in [*(ROOT / p for p in REFERENCES), *sorted((ROOT / "backend").glob("evaluate*.py"))]:
        text = path.read_text(encoding="utf-8")
        require("golden_v1" not in text and not re.search(r"\bGV1-\d{3}\b", text),
                f"Golden set referenced by development input or evaluator: {path.name}")
    generated = {
        DOCS / "golden-v1-scenario-review.md": review_document(cases),
        DOCS / "golden-v1-coverage-and-leakage.md": coverage_document(
            cases, counts, distances, [DATASET, *paths, *(ROOT / p for p in REFERENCES)]),
    }
    if args.write_package and not SHEET.exists():
        SHEET.write_text(sheet_text(cases), encoding="utf-8-sig", newline="\n")
    validate_sheet(cases)
    for path, content in generated.items():
        if args.write_package:
            path.write_text(content, encoding="utf-8", newline="\n")
        else:
            require(path.read_text(encoding="utf-8") == content, f"Stale report: {path.name}")
    print(f"PASS: {len(cases)} provisional cases, 18 heuristics, {len(TYPES)} types, "
          f"{len(distances)} comparisons without a duplicate flag; no retrieval run.")


if __name__ == "__main__":
    main()
