"""Author-designed tuning probes. Not part of either evaluation cohort."""

PROBES = (
    ("same_sentence_refund", "Hồ sơ AX2: Bên cho thuê hoàn tiền cọc trong ba ngày kể từ khi nhận chìa khóa.",
     ["refundable_balance", "refund_deadline", "start_condition"]),
    ("split_keys", "Hồ sơ A1: Bên thuê ứng tiền sửa chữa do ống bị vỡ.\n"
     "Hồ sơ A2: Khoản sửa chữa chưa được hoàn trả.", ["defect_or_work", "tenant_outlay", "repayment_issue"]),
    ("negative_outlay", "Hồ sơ R4: Hãng tự trả thợ; người thuê không ứng tiền.", []),
    ("uncertain_refund", "Có thể hoàn tiền bảo đảm trong ba ngày kể từ khi kiểm kê.", []),
    ("cross_clause_return", "Điều 1. Hồ sơ H7 ghi người thuê dọn hết đồ ngày 4.\n"
     "Điều 2. Hồ sơ H7 ghi lễ tân nhận chìa khóa ngày 6.\n"
     "Điều 3. Hồ sơ H7 ghi ngày 7 mới dừng tính tiền nhà.",
     ["vacating_event", "tender_or_receipt", "rent_cutoff", "different_effect"]),
    ("direct_refund_denial", "Bên cho thuê không hoàn tiền cọc trong ba ngày kể từ khi nhận chìa khóa.", []),
)
