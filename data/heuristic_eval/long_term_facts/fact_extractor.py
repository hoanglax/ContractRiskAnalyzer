"""Conservative, local extraction for three rental evidence families."""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "backend"))

from application.modules.context_packet import clause_id
from application.modules.ingestion.structure import segment

SUPPORTED = ("deposit_refund_clock", "repair_reimbursement", "return_milestones")
TOPICS = {
    "refund": r"tiền cọc|hoàn cọc|tiền bảo chứng|khoản bảo chứng|tiền bảo đảm|khoản bảo đảm",
    "repair": r"đã\s+(?:sửa chữa|thay|sửa ống)|gọi thợ|bị vỡ|ống.{0,15}vỡ|bị hỏng",
}
FLAGS = re.I
KEY = re.compile(r"\b(?:hồ sơ|giao dịch|mã)\s+([A-Z]{1,8}[-]?\d{1,6})\b", FLAGS)
REF = re.compile(r"\b(?:theo|tại|nêu ở)\s+Điều\s+(\d{1,3})\b", FLAGS)
HEADER = re.compile(r"^\s*Điều\s+(\d{1,3})\b", FLAGS)
SENTENCE = re.compile(r"(?:[^\n;.!?]|\.(?=\d))+(?:[.!?](?!\d))?")
NEG = r"(?:không|chưa|chẳng)\s+(?:(?:được|có|phải|sẽ|hề|cần|đã)\s+){0,3}"
HEDGE = re.compile(r"\b(?:có thể|dự kiến|chưa rõ|nếu|chưa xác định|đề xuất|trường hợp)\b", FLAGS)
REFUND = r"\b(?:hoàn(?:\s+trả)?|trả\s+lại|gửi\s+lại)\b"
PERIOD = r"\b(?:trong|vòng)\s+(?:\d+|một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười)\s+ngày(?:\s+làm\s+việc)?\b"
CONDITION = r"\b(?:kể\s+từ|chỉ\s+tính\s+sau\s+khi|sau\s+khi|sau\s+lúc)\s+[^.!?;]+"
TENANT = r"(?:bên thuê|người thuê)"
PAY = r"(?:ứng(?:\s+trước)?|tạm\s+ứng|đã\s+chi|tự\s+trả)\s+(?:tiền|chi\s+phí)\b"
NO_PAY = rf"\b{TENANT}\s+{NEG}(?:ứng|tạm\s+ứng|chi|trả)(?:\s+bất\s+kỳ\s+khoản\s+nào)?(?:\s+(?:tiền|chi\s+phí))?"
REPAY_ISSUE = r"\b(?:chưa|không)\s+(?:được\s+)?(?:hoàn\s+trả|đối\s+trừ|hoàn\s+chi\s+phí)\b"
VACATE = r"\b(?:dọn\s+hết\s+đồ|dọn\s+ra|rời\s+căn\s+hộ)\b"
TENDER = r"\b(?:giao|nhận|nộp)\s+(?:lại\s+)?(?:chìa\s+khóa|bộ\s+thẻ|thẻ\s+ra\s+vào)\b"
CUTOFF = r"\b(?:dừng|ngừng|chấm\s+dứt)\s+tính\s+tiền(?:\s+(?:nhà|thuê))?\b"
DATE = re.compile(r"\bngày\s+([0-3]?\d)(?:[/-](\d{1,2})(?:[/-](\d{2,4}))?)?\b", FLAGS)
ACTOR = r"(?P<party>bên cho thuê|chủ nhà|bên thuê|người thuê|lễ tân|hãng|bên bảo hành)"
ACTOR_EVENT = {
    "stated_refund": REFUND, "stated_refund_interval": REFUND,
    "tenant_payment": rf"(?:{NEG})?(?:{PAY}|ứng\b|chi\b|trả\b)",
    "third_party_payment": r"(?:tự\s+)?(?:trả|thanh\s+toán)\b",
    "vacating": VACATE, "access_transfer": TENDER, "rent_cutoff": CUTOFF,
}


@dataclass(frozen=True)
class Fact:
    role: str
    subject: str
    polarity: str
    clause_id: str
    start: int
    end: int
    quote: str
    party: str | None
    event: str
    conditions: tuple[str, ...]
    referenced_clauses: tuple[str, ...]
    uncertainty: str | None = None

    def gate_record(self):
        return {k: getattr(self, k) for k in ("role", "subject", "polarity", "clause_id", "start", "end", "quote")}


def clauses_from_text(text):
    """Use the deterministic production clause map, or newline paragraphs for unstructured text."""
    structure, _ = segment(text)
    if structure.clauses:
        spans = [(c.char_start, c.char_end) for c in structure.clauses]
        if spans[0][0] and text[:spans[0][0]].strip():
            spans.insert(0, (0, spans[0][0]))
    else:
        spans = [(m.start(), m.end()) for m in re.finditer(r"[^\n]+", text) if m.group().strip()]
    return [dict(clause_id=clause_id(start, end), text=text[start:end], start=start, end=end) for start, end in spans]


def clauses_from_packet(document, packet, findings=()):
    """Read existing ContractExcerpt objects. Ignore risk inference and legal passages."""
    rows = []
    for excerpt in packet.contract:
        if (not 0 <= excerpt.start < excerpt.end <= len(document.text)
                or document.text[excerpt.start:excerpt.end] != excerpt.text
                or excerpt.clause_id != clause_id(excerpt.start, excerpt.end)):
            raise ValueError("Packet excerpt no longer matches the document.")
        codes = sorted({f.code for f in findings if f.code and f.kind == "present" and not f.elided
                        and type(f.char_start) is int and type(f.char_end) is int
                        and excerpt.start <= f.char_start < f.char_end <= excerpt.end
                        and document.text[f.char_start:f.char_end] == f.quote})
        rows.append(dict(clause_id=excerpt.clause_id, text=excerpt.text, start=excerpt.start, end=excerpt.end,
                         relation=excerpt.relation, grounded_codes=codes))
    return rows


def hit(pattern, text):
    return re.search(pattern, text, FLAGS)


def event_date(text):
    matches = DATE.findall(text)
    if len(matches) == 1 and 1 <= int(matches[0][0]) <= 31:
        return tuple(int(part) if part else None for part in matches[0])
    return None


def responsible_party(event, text):
    action = ACTOR_EVENT.get(event)
    match = hit(rf"\b{ACTOR}\s+(?:(?:đã|sẽ|phải)\s+|{NEG})?(?:{action})", text) if action else None
    if not match:
        return None
    value = match["party"].casefold()
    if value in {"bên thuê", "người thuê"}:
        return "tenant"
    if value in {"bên cho thuê", "chủ nhà"}:
        return "lessor"
    return "reception" if value == "lễ tân" else "warranty_provider"


def extract(clauses):
    """Emit exact sentence spans, with explicit key or uniquely compatible clause-reference linkage."""
    numbers = {}
    for row in clauses:
        header = HEADER.match(row["text"])
        if header:
            numbers.setdefault(header[1], []).append(row)
    facts, issues = [], []
    for row in clauses:
        cid = row["clause_id"]
        for match in SENTENCE.finditer(row["text"]):
            source = match.group()
            text = source.strip()
            if not text:
                continue
            start = match.start() + len(source) - len(source.lstrip())
            end = start + len(text)
            keys = {k.upper() for k in KEY.findall(text)}
            refs = {number for number in REF.findall(text)}
            referenced = [numbers[number][0] for number in sorted(refs)
                          if len(numbers.get(number, [])) == 1 and numbers[number][0]["clause_id"] != cid]
            linked_keys = {k.upper() for part in referenced for k in KEY.findall(part["text"])}
            contested = len(keys | linked_keys) > 1
            if contested or (refs and len(referenced) != len(refs)):
                issues.append(dict(clause_id=cid, start=start, reason="ambiguous_subject_or_clause_reference"))
            subject = (f"key:{next(iter(keys | linked_keys))}" if len(keys | linked_keys) == 1 and not contested
                       else f"local:{cid}:{start}")
            condition = hit(CONDITION, text)
            uncertain = "qualified_or_hypothetical" if HEDGE.search(text) else None
            if contested or (refs and len(referenced) != len(refs)):
                uncertain = "ambiguous_subject_or_clause_reference"

            def add(role, family, event, polarity="affirmed", reason=None):
                why = reason or uncertain
                facts.append(Fact(role, f"{family}:{subject}", "uncertain" if why and polarity == "affirmed" else polarity,
                                  cid, start, end, text, responsible_party(event, text), event,
                                  (condition.group(),) if condition else (),
                                  tuple(part["clause_id"] for part in referenced), why))

            if hit(TOPICS["refund"], text) and hit(REFUND, text):
                negative = hit(NEG + REFUND, text) is not None
                add("refundable_balance", "refund", "stated_refund", "negated" if negative else "affirmed")
                if hit(PERIOD, text):
                    add("refund_deadline", "refund", "stated_refund_interval",
                        "uncertain" if negative else "affirmed", "refund_is_negated" if negative else None)
                if condition:
                    add("start_condition", "refund", "clock_prerequisite",
                        "uncertain" if negative else "affirmed", "refund_is_negated" if negative else None)
            elif condition and hit(r"\b(?:hạn hoàn|hạn trả|thời hạn hoàn|ngày hoàn|ngày trả)\b", text):
                add("start_condition", "refund", "clock_prerequisite")

            if hit(TOPICS["repair"], text):
                add("defect_or_work", "repair", "repair_or_defect",
                    "uncertain" if hit(NEG + r"(?:sửa|thay|bị\s+hỏng)", text) else "affirmed")
            if hit(NO_PAY, text):
                add("tenant_outlay", "repair", "tenant_payment", "negated")
            elif hit(rf"\b{TENANT}\s+{PAY}", text):
                add("tenant_outlay", "repair", "tenant_payment")
            if hit(REPAY_ISSUE, text):
                add("repayment_issue", "repair", "repayment_unresolved")
            if hit(r"\b(?:hãng|bên bảo hành)\s+(?:tự\s+)?(?:trả|thanh\s+toán)\b", text) and hit(NO_PAY, text):
                add("third_party_pays_only", "repair", "third_party_payment")

            for pattern, role, event in ((VACATE, "vacating_event", "vacating"),
                                         (TENDER, "tender_or_receipt", "access_transfer"),
                                         (CUTOFF, "rent_cutoff", "rent_cutoff")):
                event_hit = hit(pattern, text)
                if event_hit:
                    conditional_event = condition and condition.start() < event_hit.start()
                    add(role, "return", event, "negated" if hit(NEG + pattern, text) else "affirmed",
                        "event_is_a_condition" if conditional_event else None)

    # Two affirmative events for the same keyed return must carry distinct comparable dates.
    for cutoff in [f for f in facts if f.role == "rent_cutoff" and f.polarity == "affirmed"]:
        end_date = event_date(cutoff.quote)
        anchors = [f for f in facts if f.subject == cutoff.subject and f.role == "vacating_event"
                   and f.polarity == "affirmed" and event_date(f.quote)]
        if end_date and len(anchors) == 1:
            left = event_date(anchors[0].quote)
            if left[1:] == end_date[1:] and left[0] != end_date[0]:
                facts.append(replace(cutoff, role="different_effect",
                                     referenced_clauses=tuple(dict.fromkeys((*cutoff.referenced_clauses, anchors[0].clause_id)))))
    return {"facts": [asdict(f) for f in facts], "issues": issues}


def gate_records(extracted):
    return [Fact(**row).gate_record() for row in extracted["facts"] if row["role"] != "rent_cutoff"]
