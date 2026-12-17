"""Validate research metadata and generate its coverage report without network access."""

import argparse
from collections import Counter
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "data/heuristic_evidence/registry.json"
REPORT = ROOT / "docs/implementation/heuristic-evidence/coverage-report.md"
HEURISTICS = "data/heuristics/vn_residential_rental.json"
TAXONOMY = "data/taxonomy/taxonomy.json"
MANIFEST = "data/legal_corpus/SOURCES.md"
STATUS = {"pending", "verified", "rejected"}
RELATIONSHIPS = {"supports", "contradicts", "contextualizes"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    def unique_keys(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), f"Duplicate JSON keys in {path.name}")
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def fields(record, names):
    require(isinstance(record, dict) and record.keys() == set(names.split()),
            f"Expected fields: {names}")


def text(value):
    return isinstance(value, str) and bool(value.strip())


def iso_date(value):
    return text(value) and date.fromisoformat(value).isoformat() == value


def index(rows, key):
    require(isinstance(rows, list), f"Expected list for {key}")
    result = {}
    for row in rows:
        identifier = row[key]
        require(text(identifier) and re.fullmatch(r"[a-z][a-z0-9_-]*", identifier),
                f"Invalid {key}: {identifier}")
        require(identifier not in result, f"Duplicate {key}: {identifier}")
        result[identifier] = row
    return result


def check_verification(record, identifier):
    status = record["verification_status"]
    require(status in STATUS, f"{identifier}: invalid verification status")
    review = record["verification"]
    if status == "pending":
        require(review is None, f"{identifier}: pending record has verification metadata")
        return
    fields(review, "reviewer reviewed_on rationale")
    require(text(review["reviewer"]) and iso_date(review["reviewed_on"]) and text(review["rationale"]),
            f"{identifier}: missing reviewer, date or rationale")


def check_source(source, root):
    fields(source, "source_id source_type title official_url document_number issuing_authority "
           "publication_date effective_date date_accessed verification_status applicable_period "
           "notes provenance verification")
    identifier = source["source_id"]
    require(source["source_type"] in {"statute", "judgment", "official_guidance", "other"},
            f"{identifier}: invalid source type")
    require(all(text(source[key]) for key in ("title", "issuing_authority", "notes")),
            f"{identifier}: incomplete source identity")
    require(text(source["document_number"]) or (
        source["document_number"] is None and source["source_type"] == "other"),
        f"{identifier}: missing document number")
    for key in ("publication_date", "effective_date", "date_accessed"):
        require(source[key] is None or iso_date(source[key]), f"{identifier}: invalid {key}")
    period = source["applicable_period"]
    if period is not None:
        fields(period, "from to notes")
        require(iso_date(period["from"]) and text(period["notes"]) and (
            period["to"] is None or (iso_date(period["to"]) and period["from"] <= period["to"])),
            f"{identifier}: invalid applicable period")
    url = source["official_url"]
    if url is not None:
        require(text(url) and urlsplit(url).scheme == "https" and urlsplit(url).hostname,
                f"{identifier}: invalid official URL")
    provenance = source["provenance"]
    fields(provenance, "repository_manifest local_file local_sha256 copy_origin inspection_scope")
    scope = provenance["inspection_scope"]
    require(scope in {"identified_only", "local_metadata", "local_content", "official_content"},
            f"{identifier}: invalid inspection scope")
    require((scope == "identified_only") == (source["date_accessed"] is None),
            f"{identifier}: inspection scope and access date disagree")
    require(scope != "official_content" or url is not None,
            f"{identifier}: official inspection needs a URL")
    local = provenance["local_file"]
    if local is None:
        require(all(provenance[key] is None for key in
                    ("repository_manifest", "local_sha256", "copy_origin"))
                and scope not in {"local_metadata", "local_content"},
                f"{identifier}: inconsistent local provenance")
        require(url is not None, f"{identifier}: source needs a repository copy or an official URL")
    else:
        require(local == f"data/legal_corpus/{identifier}.txt" and provenance["repository_manifest"] == MANIFEST,
                f"{identifier}: invalid repository provenance")
        require(provenance["copy_origin"] in {"core", "commercial_copy", "official_scan_ocr"},
                f"{identifier}: invalid copy origin")
        require((root / MANIFEST).is_file() and (root / local).is_file()
                and sha256((root / local).read_text(encoding="utf-8").encode("utf-8")).hexdigest()
                == provenance["local_sha256"],
                f"{identifier}: repository copy missing or changed")
    check_verification(source, identifier)
    if source["verification_status"] == "verified":
        require(scope == "official_content" and (source["source_type"] != "statute" or period is not None),
                f"{identifier}: verified source lacks official inspection or applicable period")
    if source["verification"] is not None and source["date_accessed"] is not None:
        require(source["verification"]["reviewed_on"] >= source["date_accessed"],
                f"{identifier}: decision predates source access")


def check_leads(leads, risk_codes, taxonomy, sources):
    expected = Counter(
        (code, ref["law"], tuple(ref["dieu"]))
        for code in risk_codes for ref in taxonomy[code]["citations"]
    )
    actual = Counter()
    for lead in leads:
        fields(lead, "risk_code taxonomy_law_id article_candidates source_id verification_status")
        key = (lead["risk_code"], lead["taxonomy_law_id"], tuple(lead["article_candidates"]))
        require(all(type(n) is int and n > 0 for n in lead["article_candidates"]),
                f"{key}: invalid candidate article")
        require(lead["source_id"] == (key[1] if key[1] in sources else None),
                f"{key}: dangling or mismatched taxonomy lead")
        require(lead["verification_status"] == "pending", f"{key}: taxonomy lead is discovery metadata")
        actual[key] += 1
    require(actual == expected and all(count == 1 for count in actual.values()),
            "Taxonomy leads missing, duplicated or different from source taxonomy")


def check_claim(claim, heuristics):
    fields(claim, "claim_id heuristic_id claim_type claim_text verification_status provenance reviewer_notes")
    identifier = claim["claim_id"]
    heuristic = heuristics.get(claim["heuristic_id"])
    require(heuristic is not None and re.fullmatch(rf"{re.escape(heuristic['id'])}-[0-9]{{2}}", identifier),
            f"{identifier}: invalid heuristic reference or claim ID")
    require(text(claim["claim_text"]) and isinstance(claim["reviewer_notes"], str)
            and claim["claim_type"] in {"editorial", "legal_question"},
            f"{identifier}: invalid claim")
    require(claim["verification_status"] in {"pending", "verified"}, f"{identifier}: invalid claim status")
    provenance = claim["provenance"]
    fields(provenance, "path heuristic_version origin source fields")
    require(provenance["path"] == HEURISTICS and provenance["heuristic_version"] == heuristic["version"]
            and all(text(provenance[key]) and provenance[key] == heuristic["provenance"][key]
                    for key in ("origin", "source")), f"{identifier}: claim provenance differs from snapshot")
    keys = provenance["fields"]
    require(isinstance(keys, list) and keys and len(keys) == len(set(keys))
            and all(key in {"description", "required_context", "cross_clause_checks",
                            "reasoning_checklist", "expected_behavior"} and key in heuristic for key in keys),
            f"{identifier}: invalid provenance fields")


def check_evidence(evidence, claims, sources):
    fields(evidence, "evidence_id claim_id heuristic_id source_id exact_source_locator "
           "evidence_excerpt evidence_summary relationship verification_status reviewer_notes verification")
    identifier = evidence["evidence_id"]
    claim = claims.get(evidence["claim_id"])
    source = sources.get(evidence["source_id"])
    require(claim is not None and source is not None and claim["heuristic_id"] == evidence["heuristic_id"],
            f"{identifier}: dangling source/claim or mismatched heuristic")
    require(text(evidence["exact_source_locator"]) and
            (text(evidence["evidence_excerpt"]) or text(evidence["evidence_summary"]))
            and all(value is None or text(value)
                    for value in (evidence["evidence_excerpt"], evidence["evidence_summary"]))
            and evidence["relationship"] in RELATIONSHIPS and isinstance(evidence["reviewer_notes"], str),
            f"{identifier}: missing traceable locator, evidence text or relationship")
    require(source["provenance"]["inspection_scope"] in {"local_content", "official_content"},
            f"{identifier}: source content must be inspected before mapping evidence")
    check_verification(evidence, identifier)
    if evidence["verification_status"] == "verified":
        require(source["verification_status"] == "verified"
                and evidence["verification"]["reviewed_on"] >= source["verification"]["reviewed_on"],
                f"{identifier}: verified evidence requires a previously verified source")


def claim_coverage(claim_ids, evidence):
    by_relationship = {
        relationship: {row["claim_id"] for row in evidence if row["relationship"] == relationship
                       and row["verification_status"] == "verified"}
        for relationship in sorted(RELATIONSHIPS)
    }
    mapped = {row["claim_id"] for row in evidence if row["verification_status"] != "rejected"}
    return {
        "total_claims": len(claim_ids),
        "verified_support": len(claim_ids & by_relationship["supports"]),
        "verified_contradiction": len(claim_ids & by_relationship["contradicts"]),
        "without_evidence": len(claim_ids - mapped),
    }


def validate(registry, root=ROOT):
    fields(registry, "schema_version heuristic_snapshot_version sources taxonomy_leads claims evidence heuristic_reviews")
    require(registry["schema_version"] == "1.0.0", "Unsupported registry schema")
    snapshot = read_json(root / HEURISTICS)
    require(registry["heuristic_snapshot_version"] == snapshot["version"], "Heuristic snapshot version mismatch")
    heuristics = index(snapshot["heuristics"], "id")
    risks = read_json(root / TAXONOMY)["risks"]
    taxonomy = {risk["code"]: risk for risk in risks}
    require(len(taxonomy) == len(risks), "Duplicate taxonomy codes")
    sources = index(registry["sources"], "source_id")
    claims = index(registry["claims"], "claim_id")
    evidence = index(registry["evidence"], "evidence_id")
    reviews = index(registry["heuristic_reviews"], "heuristic_id")
    require(reviews.keys() == heuristics.keys(), "Heuristic review records do not cover the snapshot exactly")
    require(all(h["provenance"]["status"] == "draft"
                and all(example["status"] == "draft" for example in h["examples"])
                for h in heuristics.values()), "E1 expects a draft production snapshot")
    for source in sources.values():
        check_source(source, root)
    for claim in claims.values():
        check_claim(claim, heuristics)
    seen = set()
    for row in evidence.values():
        check_evidence(row, claims, sources)
        key = (row["claim_id"], row["source_id"], row["exact_source_locator"], row["relationship"])
        require(key not in seen, f"Duplicate evidence mapping: {key}")
        seen.add(key)
    for identifier, claim in claims.items():
        coverage = claim_coverage({identifier}, evidence.values())
        if claim["verification_status"] == "verified":
            require(coverage["verified_support"] and not coverage["verified_contradiction"],
                    f"{identifier}: verified claim lacks uncontradicted verified support")
    all_codes = set()
    for identifier, review in reviews.items():
        fields(review, "heuristic_id risk_codes candidate_status evidence_coverage legal_review_required "
               "reviewer_decision reviewer_notes")
        codes = review["risk_codes"]
        require(codes == heuristics[identifier]["risk_codes"] and len(codes) == len(set(codes))
                and set(codes) <= taxonomy.keys(),
                f"{identifier}: risk codes differ from snapshot or are missing in taxonomy")
        all_codes.update(codes)
        require(review["candidate_status"] in {"pending_review", "in_review", "reviewed"}
                and review["reviewer_decision"] in {None, "request_revision", "reject", "defer"},
                f"{identifier}: invalid status or approval in research registry")
        require((review["candidate_status"] == "reviewed") == (review["reviewer_decision"] is not None)
                and isinstance(review["reviewer_notes"], str)
                and (review["reviewer_decision"] is None or text(review["reviewer_notes"])),
                f"{identifier}: inconsistent review decision or missing notes")
        linked = {key for key, claim in claims.items() if claim["heuristic_id"] == identifier}
        require(linked and type(review["legal_review_required"]) is bool
                and (review["legal_review_required"]
                     or all(claims[key]["claim_type"] != "legal_question"
                            or claims[key]["verification_status"] == "verified" for key in linked)),
                f"{identifier}: missing claims or unresolved legal review")
        coverage = review["evidence_coverage"]
        fields(coverage, "total_claims verified_support verified_contradiction without_evidence")
        require(all(type(count) is int for count in coverage.values())
                and coverage == claim_coverage(linked, evidence.values()),
                f"{identifier}: inconsistent evidence coverage")
    check_leads(registry["taxonomy_leads"], all_codes, taxonomy, sources)


def render_report(registry):
    sources = registry["sources"]
    claims = registry["claims"]
    evidence = registry["evidence"]
    leads = registry["taxonomy_leads"]
    coverage = claim_coverage({claim["claim_id"] for claim in claims}, evidence)
    scopes = Counter(source["provenance"]["inspection_scope"] for source in sources)
    origins = Counter(source["provenance"]["copy_origin"] for source in sources)
    source_status = Counter(source["verification_status"] for source in sources)
    evidence_status = Counter(row["verification_status"] for row in evidence)
    verified = Counter(row["relationship"] for row in evidence if row["verification_status"] == "verified")
    lines = [
        "# Độ bao phủ bằng chứng của registry E1",
        "",
        "Báo cáo được sinh từ [registry nghiên cứu](../../../data/heuristic_evidence/registry.json) "
        "theo [phương pháp rà soát](methodology.md).",
        "",
        "| Chỉ số | Số lượng |",
        "| --- | ---: |",
        f"| Nguồn đã nhận diện | {len(sources)} |",
        f"| Nguồn đã xem siêu dữ liệu bản sao cục bộ | {scopes['local_metadata']} |",
        f"| Nguồn đã đọc nội dung bản sao cục bộ | {scopes['local_content']} |",
        f"| Nguồn đã đối chiếu nội dung bản chính thức | {scopes['official_content']} |",
        f"| Nguồn đã xác minh | {source_status['verified']} |",
        f"| Nguồn chờ xác minh | {source_status['pending']} |",
        f"| Heuristic ứng viên | {len(registry['heuristic_reviews'])} |",
        f"| Mệnh đề và câu hỏi cần kiểm tra | {len(claims)} |",
        f"| Dẫn chiếu taxonomy chờ kiểm tra | {len(leads)} |",
        f"| Mã taxonomy có dẫn chiếu chờ kiểm tra | {len({lead['risk_code'] for lead in leads})} |",
        f"| ID tài liệu trỏ từ các dẫn chiếu taxonomy | {len({lead['taxonomy_law_id'] for lead in leads})} |",
        f"| Ánh xạ bằng chứng đang chờ xác minh | {evidence_status['pending']} |",
        f"| Ánh xạ hỗ trợ đã xác minh | {verified['supports']} |",
        f"| Ánh xạ mâu thuẫn đã xác minh | {verified['contradicts']} |",
        f"| Ánh xạ cung cấp ngữ cảnh đã xác minh | {verified['contextualizes']} |",
        f"| Claim có bằng chứng hỗ trợ đã xác minh | {coverage['verified_support']}/{len(claims)} |",
        f"| Claim có bằng chứng mâu thuẫn đã xác minh | {coverage['verified_contradiction']}/{len(claims)} |",
        f"| Claim chưa có bằng chứng | {coverage['without_evidence']}/{len(claims)} |",
        "",
        "## Kiểm kê bản sao pháp lý trong kho",
        "",
        f"Manifest ghi nhận {origins['core']} bản lõi chưa lưu nguồn gốc tải, "
        f"{origins['commercial_copy']} bản chép từ trang thương mại và "
        f"{origins['official_scan_ocr']} bản OCR từ PDF chính thức. Phụ lục mẫu hợp đồng nằm trong nhóm bản lõi "
        "và được phân loại riêng. Xem [manifest nguồn](../../../data/legal_corpus/SOURCES.md).",
        "",
        "Taxonomy chứa trường mô tả căn cứ và dẫn chiếu có cấu trúc dùng để tìm tài liệu. "
        "Dẫn chiếu giữ nguyên số điều ứng viên để người rà soát kiểm tra phạm vi và phiên bản. "
        "Heuristic gốc và tài liệu rà soát mô tả checklist biên tập và không cung cấp liên kết pháp lý đã xác minh.",
        "",
        "## Theo heuristic",
        "",
        "| Heuristic | Claim | Có hỗ trợ đã xác minh | Có mâu thuẫn đã xác minh | Chưa có bằng chứng |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for review in registry["heuristic_reviews"]:
        item = review["evidence_coverage"]
        lines.append(f"| `{review['heuristic_id']}` | {item['total_claims']} | {item['verified_support']} | "
                     f"{item['verified_contradiction']} | {item['without_evidence']} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-report", action="store_true", help="Regenerate the coverage Markdown after validation")
    args = parser.parse_args()
    try:
        registry = read_json(REGISTRY)
        validate(registry)
        rendered = render_report(registry)
        if args.write_report:
            REPORT.parent.mkdir(parents=True, exist_ok=True)
            REPORT.write_text(rendered, encoding="utf-8", newline="\n")
        else:
            require(REPORT.read_text(encoding="utf-8") == rendered, "Coverage report is stale")
    except (ValueError, TypeError, KeyError, OSError, AttributeError) as exc:
        parser.exit(1, f"Evidence registry validation failed: {exc}\n")
    print(f"Validated {len(registry['heuristic_reviews'])} heuristics, {len(registry['claims'])} claims, "
          f"{len(registry['sources'])} sources, and {len(registry['evidence'])} evidence mappings.")


if __name__ == "__main__":
    main()
