"""Oracle relevance is authored and provisional. These definitions are not production labels."""
from development_cases import CASES as EARLIER

CHECKS = (
    "Trace the same numbered receipt and distinguish security from first-rent credit.",
    "Identify the stated interval and the confirmation that starts the clock.",
    "Compare the two recorded cleaning charges with the single receipt.",
    "Compare forfeiture language with the recorded mutual agreement for this exit.",
    "Distinguish service, receipt and the effective date of termination.",
    "Separate original expiry, continuation and unresolved extension price.",
    "Distinguish owner, signer and the limited management mandate.",
    "Identify signers and distinguish collection consent from consent to this lease.",
    "Compare scope and end dates in both leases for the same floor.",
    "Compare the same table mark on entry and exit before assessing the charge.",
    "Link the emergency work, tenant advance and unsettled reimbursement.",
    "Tie the lost room and affected dates to the unchanged rent schedule.",
    "Compare the same unit and service package inside the documented fixed period.",
    "Trace the same water meter and billing period through both charges.",
    "Separate the quoted inclusive price, payment on behalf and added charge.",
    "Check whether the same delayed payment and loss appear in both remedies.",
    "Distinguish vacating, returning access cards and the contractual rent cutoff.",
    "Compare the same refund field in the signed amendment and original schedule.",
)


def cases():
    result = []
    for i, source in enumerate(EARLIER):
        ids = list(source["expected_evidence"])
        result.append(dict(
            id=f"OAB-{source['case_id']}", kind="singleton" if ids else "negative",
            codes=source["assumed_risk_codes"], clauses=[part["text"] for part in source["clauses"]],
            guidance=ids, legal_ids=[838] if source["case_id"] == "DEV-04" else [],
            checks=[CHECKS[i]] if ids else [
                "Describe only the stated contract facts and identify missing evidence without inventing a problem or a conclusion.",
            ],
        ))
    result.extend([
        dict(id="OAB-P01", kind="pair", codes=["B-DEP-04", "B-TRM-06"],
             guidance=["deposit_refund_clock", "return_milestones"], legal_ids=[],
             clauses=["Bên thuê trả nhà ngày 10. Lễ tân nhận chìa khóa căn hộ ngày 11.",
                      "Bên cho thuê hoàn cọc trong năm ngày kể từ lúc ký biên bản trả nhà. Biên bản được ký ngày 14."],
             checks=["Keep dates 10, 11 and 14 separate.", "Link the five-day interval to signature rather than receipt of keys."]),
        dict(id="OAB-P02", kind="pair", codes=["B-DEP-03", "B-TRM-03"],
             guidance=["deposit_forfeiture", "termination_notice_clock"], legal_ids=[838, 1073],
             clauses=["Điều khoản rời sớm yêu cầu báo trước 30 ngày tính từ lúc bên cho thuê nhận thư.",
                      "Điều khoản cọc ghi giữ cọc nếu rời trước hạn, kể cả khi đã báo trước. "
                      "Biên nhận thư ghi ngày 2, ngày dự kiến rời nhà là ngày 20."],
             checks=["Compare receipt with the 30-day notice condition.",
                     "Distinguish the contractual deposit outcome from an unsupported statutory ruling."]),
        dict(id="OAB-P03", kind="pair", codes=["B-MNT-04", "B-MNT-03"],
             guidance=["repair_reimbursement", "repair_disruption"], legal_ids=[],
             clauses=["Người thuê ứng tiền sửa ống vỡ theo tin nhắn của bên cho thuê; hóa đơn chưa được thanh toán lại.",
                      "Phòng ngủ đóng cửa trong sáu ngày để sửa đường ống. Lịch thu vẫn tính đủ tiền thuê."],
             checks=["Separate documented repair reimbursement from the loss-of-use question.",
                     "Identify the affected room and six days without assuming a legal right to a rent reduction."]),
        dict(id="OAB-P04", kind="pair", codes=["B-TRM-04", "B-DEP-05"],
             guidance=["renewal_vs_exit", "rent_increase"], legal_ids=[],
             clauses=["Hợp đồng hết tháng sáu. Điều khoản gia hạn nói im lặng sẽ kéo dài kỳ thuê; giá kỳ mới cần xác nhận.",
                      "Bảng thu tháng năm vẫn thuộc kỳ cũ nhưng áp dụng giá mới ghi trong phụ lục chưa ký."],
             checks=["Separate renewal by silence from agreement on price.",
                     "Compare May's old term with the unsigned schedule rather than treating the new price as effective."]),
    ])
    return result
