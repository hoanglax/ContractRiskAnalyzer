"""New authored probes, excluded from tuning and from the frozen 50-case cohort."""

CASES = (
    ("FACT-01", "B-DEP-04", ["deposit_refund_clock"],
     "Hồ sơ CD42: Bên cho thuê gửi lại khoản bảo chứng trong sáu ngày kể từ khi hai bên ký biên bản."),
    ("FACT-02", "B-MNT-04", ["repair_reimbursement"],
     "Hồ sơ P41: Người thuê tạm ứng tiền gọi thợ vì ống bị vỡ.\n"
     "Hồ sơ P41: Biên nhận sửa ống ghi khoản đó chưa được đối trừ."),
    ("FACT-03", "B-TRM-06", ["return_milestones"],
     "Điều 1. Hồ sơ K45 ghi người thuê dọn ra ngày 10/7.\n"
     "Điều 2. Hồ sơ K45 ghi lễ tân nhận bộ thẻ ngày 12/7.\n"
     "Điều 3. Theo Điều 1, ngày 15/7 mới dừng tính tiền thuê."),
    ("FACT-04", "B-MNT-04", [],
     "Hồ sơ P11: Người thuê ứng tiền gọi thợ thay ống.\n"
     "Hồ sơ P12: Khoản sửa ống chưa được hoàn trả."),
    ("FACT-05", "B-DEP-04", [],
     "Hồ sơ H51: Bên cho thuê chưa hoàn tiền cọc trong bảy ngày kể từ khi nhận chìa khóa."),
    ("FACT-06", "B-MNT-04", [],
     "Hồ sơ XL9: Bên bảo hành thanh toán cho thợ. Người thuê không ứng tiền.\n"
     "Hồ sơ XL9: Hồ sơ sửa chữa chưa được hoàn chi phí."),
    ("FACT-07", "B-TRM-06", [],
     "Hồ sơ Q8: Người thuê dọn hết đồ ngày 08/7.\n"
     "Hồ sơ Q8: Lễ tân nhận chìa khóa ngày 8/7.\n"
     "Hồ sơ Q8: Ngày 8/7 dừng tính tiền."),
    ("FACT-08", "B-DEP-04", ["deposit_refund_clock"],
     "Bên cho thuê chuyển phần bảo chứng còn lại về trong bốn ngày làm việc sau lúc ký xác nhận."),
    ("FACT-09", "B-MNT-04", ["repair_reimbursement"],
     "Hồ sơ M71: Người thuê bỏ tiền túi mua van mới khi ống bể.\n"
     "Hồ sơ M71: Khoản tiền ấy vẫn treo trong sổ của chủ căn hộ."),
    ("FACT-10", "B-DEP-04", [],
     "Bên cho thuê dự kiến hoàn tiền cọc trong ba ngày kể từ khi nhận chìa khóa."),
)
