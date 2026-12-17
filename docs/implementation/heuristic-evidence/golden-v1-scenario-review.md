# Golden Set v1 — Hồ sơ tình huống để rà soát

50 tình huống tổng hợp mới. Nhãn do AI gợi ý và đều chờ người rà soát. Đọc tình huống trước khi xem gợi ý. Các mã điều C01, C02 chỉ có ý nghĩa trong từng ca.

[Hướng dẫn gán nhãn](golden-v1-labeling-guide.md) · [Phiếu CSV](../../../data/heuristic_eval/golden_v1/human-review-sheet.csv)

## GV1-001 · positive

- **C01 · đoạn chính** — Điều 2. Khoản chuyển lúc đăng ký làm hồ sơ được người môi giới nhận thay chủ căn hộ.
- **C02 · đoạn đối chiếu** — Điều 6. Bảng nhận tiền ghi khoản đó là tiền thuê quý đầu, còn lịch nghĩa vụ tính đủ cả quý và ghi khoản đã nhận là bảo đảm chìa khóa.

**Gợi ý chọn.** `deposit_identity`. Việc phân bổ khoản chuyển thẳng cho người môi giới cần được đối chiếu trước khi tính kỳ thanh toán.

**Đối chứng cần loại.** `deposit_deductions`.

**Mã rủi ro để tra cứu.** `B-DEP-08`.

**Cần so nhiều điều.** `C01`, `C02`.

**Câu hỏi pháp lý.** Xác định người môi giới có quyền nhận tiền và khoản được chuyển đổi ra sao.

## GV1-002 · ambiguous

- **C01 · đoạn chính** — Phiếu giao tiền ghi riêng dòng tiền đợt một, phần tên giao dịch và số phòng bị bỏ trống.

**Gợi ý chọn.** rỗng. Phiếu thiếu thông tin để nối khoản tiền với cọc hay kỳ thuê.

**Đối chứng cần loại.** `deposit_identity`.

**Mã rủi ro để tra cứu.** `B-DEP-08`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-003 · cross_clause

- **C01 · đoạn chính** — Điều 4. Ngân hàng hoàn khoản tiền bảo đảm cho bên thuê trong ba ngày làm việc sau lúc nhận xác nhận theo Điều 12.
- **C02 · đoạn đối chiếu** — Điều 12. Người quản lý ký trước khi kiểm kê; bên cho thuê xác nhận bản kiểm kê vào buổi khác nhưng không ghi hạn ký.

**Gợi ý chọn.** `deposit_refund_clock`. Hạn được tính từ sự kiện xác nhận danh mục tài sản, nhưng hợp đồng để hai bên xác nhận ở các thời điểm khác nhau.

**Đối chứng cần loại.** `deposit_forfeiture`.

**Mã rủi ro để tra cứu.** `B-DEP-04`.

**Cần so nhiều điều.** `C01`, `C02`.

**Câu hỏi pháp lý.** Xem hiệu lực điều kiện nếu một bên chậm xác nhận.

## GV1-004 · paraphrase

- **C01 · đoạn chính** — Khi ban quản lý ghi nhận thiết bị điều khiển cửa cuốn đã được gửi về quầy, chủ nhà phải mở phong tỏa số tiền ký quỹ cho người thuê chậm nhất vào thứ Sáu kế tiếp.

**Gợi ý chọn.** `deposit_refund_clock`. Cách nói mở phong tỏa vẫn chỉ một khoản bảo đảm và sự kiện bắt đầu hạn.

**Đối chứng cần loại.** `deposit_deductions`.

**Mã rủi ro để tra cứu.** `B-DEP-04`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Hỏi khoản phong tỏa có đúng bản chất được mô tả hay không.

## GV1-005 · positive

- **C01 · đoạn chính** — Bảng quyết toán bên thuê ghi giữ lại hai lượt làm sạch máy hút mùi từ tiền bảo đảm, dù nhật ký dịch vụ chỉ thể hiện một lượt.

**Gợi ý chọn.** `deposit_deductions`. Bảng cấn trừ phải đối chiếu với căn cứ tính khoản vệ sinh.

**Đối chứng cần loại.** `deposit_forfeiture`.

**Mã rủi ro để tra cứu.** `B-DEP-02`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Xác định khoản phí nào đã phát sinh và có thể bù trừ.

## GV1-006 · mixed_topic

- **C01 · đoạn nhiễu** — Phụ lục bán ghế gấp cho người thuê chốt giá riêng.
- **C02 · đoạn chính** — Bảng cọc tính tiền tháo rèm của căn thuê, còn biên bản kiểm kê ghi rèm do người thuê tự mang đến.

**Gợi ý chọn.** `deposit_deductions`. Chỉ dòng trừ tiền rèm liên quan đến quyết toán bảo đảm; giá mua ghế thuộc giao dịch khác.

**Đối chứng cần loại.** `deposit_identity`.

**Mã rủi ro để tra cứu.** `A-DEP-02`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Xem căn cứ chịu phí sửa rèm.

## GV1-007 · cross_clause

- **C01 · đoạn chính** — Điều 7. Giữ toàn bộ khoản bảo đảm nếu nhà bị bỏ trống trước cuối kỳ.
- **C02 · đoạn đối chiếu** — Điều 14. Phụ lục cho phép kết thúc không cần chờ cuối kỳ nếu chủ nhà không cung cấp chìa phụ cho lối thoát như đã cam kết.

**Gợi ý chọn.** `deposit_forfeiture`. Điều mất tiền bảo đảm cần đọc cùng quyền kết thúc sớm hợp đồng đã được thỏa thuận.

**Đối chứng cần loại.** `termination_notice_clock`.

**Mã rủi ro để tra cứu.** `B-DEP-03`.

**Cần so nhiều điều.** `C01`, `C02`.

**Câu hỏi pháp lý.** Đánh giá khoản giữ khi người thuê dùng đúng quyền đã ghi.

## GV1-008 · negation

- **C01 · đoạn chính** — Biên bản kết thúc ghi hai bên đã nhận đủ tài sản và không giữ bất kỳ phần nào của khoản đặt cọc vì việc đổi chỗ ở.

**Gợi ý chọn.** rỗng. Câu phủ định giữ cọc trong đúng tình huống đã mô tả, chưa có tình tiết trái chiều.

**Đối chứng cần loại.** `deposit_forfeiture`.

**Mã rủi ro để tra cứu.** `B-DEP-03`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-009 · cross_clause

- **C01 · đoạn chính** — Điều 10. Yêu cầu sửa vi phạm được giao cho người đại diện ghi tại Điều 2. Người nhận có quyền nộp ảnh chứng minh đã xử lý.
- **C02 · đoạn đối chiếu** — Điều 15. Hợp đồng chấm dứt nếu quá hạn xử lý tính từ ngày bên cho thuê đưa thư vào hộp thư nhà.

**Gợi ý chọn.** `termination_notice_clock`. Thời gian nhận thông báo và hạn nộp kết quả khắc phục nằm ở hai điều.

**Đối chứng cần loại.** `renewal_vs_exit`.

**Mã rủi ro để tra cứu.** `B-TRM-01`, `A-PEN-06`.

**Cần so nhiều điều.** `C01`, `C02`.

**Câu hỏi pháp lý.** Kiểm tra khi nào xác nhận nhận thông báo hợp lệ.

## GV1-010 · ambiguous

- **C01 · đoạn chính** — Cuống thư bảo đảm chỉ ghi đã tiếp nhận bưu phẩm số 27, không có bản sao giấy gửi hoặc ghi chú về mục đích.

**Gợi ý chọn.** rỗng. Có dấu vết gửi nhưng thiếu nội dung thư, người nhận và sự kiện chấm dứt.

**Đối chứng cần loại.** `termination_notice_clock`.

**Mã rủi ro để tra cứu.** `B-TRM-03`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-011 · positive

- **C01 · đoạn chính** — Mỗi kỳ ghi 11 tháng; ngày cuối kỳ nếu chưa thống nhất giá mới thì tổng thời hạn tiếp theo theo xác nhận của chủ nhà. Dòng dưới quy định chỉ giữ chỗ thêm một tháng.

**Gợi ý chọn.** `renewal_vs_exit`. Điều khoản kỳ kế tiếp và xác nhận lại giá có thể dẫn đến hai cách hiểu về gia hạn.

**Đối chứng cần loại.** `termination_notice_clock`.

**Mã rủi ro để tra cứu.** `A-TRM-03`, `B-TRM-04`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Kiểm tra có cần thỏa thuận lại giá hoặc ký thêm để phát sinh kỳ mới.

## GV1-012 · paraphrase

- **C01 · đoạn chính** — Sau đợt ở mùa mưa, khách cũ có thể ở trọn mùa tiếp theo nếu đặt lại lịch phòng trước phiên chốt. Bảng lịch không nói đặt lịch có đủ để kéo dài hợp đồng hay cần ký lại.

**Gợi ý chọn.** `renewal_vs_exit`. Cách diễn đạt ở thêm một mùa có thể chỉ kỳ thuê mới, cần đọc cùng điều xác nhận.

**Đối chứng cần loại.** `rent_increase`.

**Mã rủi ro để tra cứu.** `B-TRM-04`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Kiểm tra giá và thời hạn khi việc tiếp tục chỉ thể hiện bằng hành vi.

## GV1-013 · cross_clause

- **C01 · đoạn chính** — Điều 1. Người ký thay bên cho thuê theo giấy đính kèm, toàn bộ tiền thanh toán vào tài khoản người quản lý cụm nhà.
- **C02 · đoạn đối chiếu** — Phụ lục A. Giấy đính kèm chỉ cho người ký thay quyền giao chìa và kiểm tra nhà, không nói việc ký hoặc thu.

**Gợi ý chọn.** `lessor_identity`. Văn bản ủy quyền và tài khoản liên quan hai hành vi riêng là ký và nhận tiền.

**Đối chứng cần loại.** `co_owner_consent`.

**Mã rủi ro để tra cứu.** `B-AUT-05`, `B-AUT-01`.

**Cần so nhiều điều.** `C01`, `C02`.

**Câu hỏi pháp lý.** Kiểm tra phạm vi ủy quyền, tài khoản nhận và hành vi công nhận.

## GV1-014 · negative

- **C01 · đoạn chính** — Phiếu internet ghi nhân viên bán gói cước thu tiền hộ nhà mạng. Hợp đồng thuê không dẫn phiếu này và phí internet được giao dịch riêng.

**Gợi ý chọn.** rỗng. Người thu là đại diện nhà cung cấp internet; tên này không liên quan chữ ký thuê.

**Đối chứng cần loại.** `lessor_identity`.

**Mã rủi ro để tra cứu.** `B-AUT-05`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-015 · positive

- **C01 · đoạn chính** — Căn nhà do ba anh chị em cùng sở hữu. Tờ thống nhất chỉ giao chị cả khai thác sân thượng, còn hợp đồng do chị ký bao gồm kho tầng một.

**Gợi ý chọn.** `co_owner_consent`. Quyền dùng tầng mái theo thỏa thuận của các đồng chủ không bao trùm phần kho được đem cho thuê.

**Đối chứng cần loại.** `sublease_scope`.

**Mã rủi ro để tra cứu.** `A-AUT-02`, `B-AUT-02`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Kiểm tra loại sở hữu, quyền quản lý và phạm vi đồng ý.

## GV1-016 · mixed_topic

- **C01 · đoạn chính** — Người thuê tầng hai và tầng ba góp mua máy giặt dùng chung tại sân. Chủ nhà ghi mỗi gia đình nhận một chìa riêng; hợp đồng thuê không nói máy giặt là một phần nhà.

**Gợi ý chọn.** rỗng. Cùng dùng sân giặt không xác lập cùng sở hữu căn thuê.

**Đối chứng cần loại.** `co_owner_consent`.

**Mã rủi ro để tra cứu.** `B-AUT-02`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-017 · cross_clause

- **C01 · đoạn chính** — Điều 11. Bên thuê được giao lại chỗ ở cho người nêu tại Giấy đồng ý B trong đợt đi công tác.
- **C02 · đoạn đối chiếu** — Phụ lục B. Giấy đồng ý chỉ ghi một người trong sáu tuần, còn tờ nhận phòng của người khác ghi đến hết năm.

**Gợi ý chọn.** `sublease_scope`. Sự cho phép chỉ áp dụng cho một người đã được nêu và thời gian cụ thể, trong khi hợp đồng sau thay cả hai.

**Đối chứng cần loại.** `co_owner_consent`.

**Mã rủi ro để tra cứu.** `B-AUT-01`.

**Cần so nhiều điều.** `C01`, `C02`.

**Câu hỏi pháp lý.** Kiểm tra phạm vi đồng ý và quyền của người thuê lại khi thuê gốc kết thúc.

## GV1-018 · negation

- **C01 · đoạn chính** — Nội quy cho khách ngủ lại tối đa hai đêm, cấm nhận bất kỳ khoản tiền nào từ khách và ghi khách không tiếp nhận quyền thuê.

**Gợi ý chọn.** rỗng. Khách ngủ lại được mô tả rõ và không có giao dịch cho thuê lại.

**Đối chứng cần loại.** `sublease_scope`.

**Mã rủi ro để tra cứu.** `A-AUT-01`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-019 · cross_clause

- **C01 · đoạn chính** — Biên bản đầu kỳ. Khung cửa sổ phía bếp đã bị ố và ron có khe hở.
- **C02 · đoạn đối chiếu** — Quyết toán. Tính tiền thay toàn bộ cụm cửa sổ phía bếp từ khoản cọc vì ron và vết ố khi trả.

**Gợi ý chọn.** `wear_baseline`, `deposit_deductions`. Biên bản trước và sau cùng nói đến cụm cửa sổ; phát sinh cả hiện trạng và trừ tiền bảo đảm.

**Đối chứng cần loại.** `deposit_forfeiture`.

**Mã rủi ro để tra cứu.** `B-TRM-05`, `B-DEP-02`.

**Cần so nhiều điều.** `C01`, `C02`.

**Câu hỏi pháp lý.** Xác định nguyên nhân, giá trị thiệt hại và căn cứ giữ tiền.

## GV1-020 · negative

- **C01 · đoạn chính** — Biên bản hai bên ghi người giao hàng làm rơi thang vào đèn trần còn mới và chấp nhận sửa đúng mẫu. Không có khoản yêu cầu cho hạng mục khác.

**Gợi ý chọn.** rỗng. Đèn hỏng do va đập mới có hồ sơ đồng nhất, chưa có dữ kiện hao mòn hoặc hiện trạng có sẵn.

**Đối chứng cần loại.** `wear_baseline`.

**Mã rủi ro để tra cứu.** `B-MNT-01`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-021 · positive

- **C01 · đoạn chính** — Tiệm kỹ thuật thay ổ khóa hỏng khi người thuê không thể khóa cửa. Người thuê đã gửi báo giá trước và xin hoàn chi phí; chủ nhà phản hồi chỉ thanh toán công thợ.

**Gợi ý chọn.** `repair_reimbursement`. Có ứng tiền sửa, thông báo và phần chi phí bị từ chối hoàn cần đối chiếu.

**Đối chứng cần loại.** `repair_disruption`.

**Mã rủi ro để tra cứu.** `B-MNT-04`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Kiểm tra điều kiện yêu cầu hoàn chi phí và mức hợp lý.

## GV1-022 · negation

- **C01 · đoạn chính** — Biên bản bảo hành ghi hãng tự thanh toán công thay bộ nguồn, người thuê không ứng tiền và không có đề nghị hoàn khoản nào.

**Gợi ý chọn.** rỗng. Hóa đơn là hồ sơ bảo hành, không có yêu cầu hay quy định hoàn chi phí thuê.

**Đối chứng cần loại.** `repair_reimbursement`.

**Mã rủi ro để tra cứu.** `A-MNT-03`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-023 · cross_clause

- **C01 · đoạn chính** — Điều 5. Khi thay cầu thang, lối duy nhất lên căn gác được đóng trong sáu ngày.
- **C02 · đoạn đối chiếu** — Điều 13. Tiền thuê giữ nguyên nếu chủ nhà bố trí được phòng tạm; kế hoạch không chỉ định phòng nào cho sáu ngày đó.

**Gợi ý chọn.** `repair_disruption`. Lịch mất lối vào có ngày cụ thể; lịch tính tiền và phòng tạm nằm ở điều khác.

**Đối chứng cần loại.** `rent_increase`.

**Mã rủi ro để tra cứu.** `B-MNT-03`, `A-MNT-05`.

**Cần so nhiều điều.** `C01`, `C02`.

**Câu hỏi pháp lý.** Rà điều kiện điều chỉnh tiền thuê hoặc chi phí ở tạm.

## GV1-024 · mixed_topic

- **C01 · đoạn chính** — Dịch vụ rửa xe tạm dừng vì thay máy bơm. Điện nước, lối vào và diện tích người thuê sử dụng theo hợp đồng không bị ảnh hưởng.

**Gợi ý chọn.** rỗng. Gián đoạn chỉ ảnh hưởng khu rửa xe không thuộc căn hoặc lối đi.

**Đối chứng cần loại.** `repair_disruption`.

**Mã rủi ro để tra cứu.** `B-MNT-03`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-025 · cross_clause

- **C01 · đoạn chính** — Điều 4. Giá căn hộ tăng theo chỉ số có trần sau mỗi năm thuê.
- **C02 · đoạn đối chiếu** — Phụ lục giá. Kể từ kỳ thứ sáu, cùng căn thu theo bảng niêm yết từng tháng và không ghi trần.

**Gợi ý chọn.** `rent_increase`, `annex_conflict`. Phụ lục và điều giá có hai cách tính cho cùng căn và kỳ.

**Đối chứng cần loại.** `utility_service_fees`.

**Mã rủi ro để tra cứu.** `B-DEP-05`, `B-DEP-08`.

**Cần so nhiều điều.** `C01`, `C02`.

**Câu hỏi pháp lý.** Kiểm tra hiệu lực phụ lục, thỏa thuận giá và phạm vi quyền điều chỉnh.

## GV1-026 · negative

- **C01 · đoạn chính** — Nhà đăng hai mức chào cho thuê theo lựa chọn có nội thất và không nội thất. Khách chỉ hỏi giá, chưa đặt ngày nhận hoặc ký hợp đồng.

**Gợi ý chọn.** rỗng. Hai giá là hai lựa chọn trước khi ký, chưa tạo thay đổi trong kỳ thuê.

**Đối chứng cần loại.** `rent_increase`.

**Mã rủi ro để tra cứu.** `B-DEP-05`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-027 · paraphrase

- **C01 · đoạn chính** — Tiền thắp sáng sân và hành lang được san đều vào giấy thu của bốn phòng, nhưng bảng giá phòng đã gộp dịch vụ chiếu sáng chung.

**Gợi ý chọn.** `utility_service_fees`. Khoản dùng chung được tính vào hóa đơn từng căn cần đối chiếu với dịch vụ gồm trong giá.

**Đối chứng cần loại.** `rent_increase`.

**Mã rủi ro để tra cứu.** `B-DEP-07`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Kiểm tra đơn giá, chủ thể thu và kỳ tính phí.

## GV1-028 · negation

- **C01 · đoạn chính** — Bên thuê nộp theo số công tơ của phòng, không phải đóng thêm khoản bơm nước; phiếu tháng không có dòng phí bơm.

**Gợi ý chọn.** rỗng. Điều khoản ghi bên thuê không chịu phí riêng và chưa có giấy thu trái với điều đó.

**Đối chứng cần loại.** `utility_service_fees`.

**Mã rủi ro để tra cứu.** `A-DEP-07`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-029 · cross_clause

- **C01 · đoạn chính** — Điều 4. Tiền thuê ghi theo số chủ nhà nhận đủ sau các khoản bắt buộc.
- **C02 · đoạn đối chiếu** — Điều 9. Bên thuê làm thủ tục nộp thay nếu phát sinh nghĩa vụ, khoản đã nộp được trừ vào tiền thuê quý sau; mục tài liệu chủ nhà cung cấp còn trống.

**Gợi ý chọn.** `tax_incidence`. Điều giá và nhiệm vụ nộp thay phân bổ khoản thanh toán khác nhau, thiếu hồ sơ phối hợp.

**Đối chứng cần loại.** `utility_service_fees`.

**Mã rủi ro để tra cứu.** `A-TAX-05`, `B-TAX-03`.

**Cần so nhiều điều.** `C01`, `C02`.

**Câu hỏi pháp lý.** Chuyên gia cần kiểm tra chủ thể nộp, thời kỳ áp dụng và chứng từ.

## GV1-030 · mixed_topic

- **C01 · đoạn nhiễu** — Biên nhận mua bình nóng lạnh đã gồm thuế giao hàng.
- **C02 · đoạn chính** — Lịch thuê chỉ ghi khoản thuê nhà và không viện dẫn biên nhận mua thiết bị.

**Gợi ý chọn.** rỗng. Dòng thuế là của việc mua thiết bị, giá thuê không dẫn đến hóa đơn này.

**Đối chứng cần loại.** `tax_incidence`.

**Mã rủi ro để tra cứu.** `A-TAX-05`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-031 · cross_clause

- **C01 · đoạn chính** — Điều 13. Nếu trả nhà trễ thì thu khoản phạt cố định, không ghi đã bao gồm tiền sử dụng thêm.
- **C02 · đoạn đối chiếu** — Phụ lục quyết toán. Khoản giữ cọc cùng sự kiện trả trễ được ghi làm khoản bảo đảm và còn cộng thêm một dòng phí.

**Gợi ý chọn.** `overlapping_remedies`. Cùng lần trễ trả nhà có phạt và giữ cọc, cần xác định khoản nào được dùng để thanh toán.

**Đối chứng cần loại.** `deposit_deductions`.

**Mã rủi ro để tra cứu.** `B-PEN-03`, `B-DEP-03`.

**Cần so nhiều điều.** `C01`, `C02`.

**Câu hỏi pháp lý.** Đánh giá khả năng cộng khoản và cơ chế ghi có.

## GV1-032 · negative

- **C01 · đoạn chính** — Sổ thanh toán ghi cùng khoản phí ở cột phải thu và cột đã thanh toán qua chuyển khoản. Số dư bằng không và biên nhận ghi chỉ thu một lần.

**Gợi ý chọn.** rỗng. Một nghĩa vụ ghi ở hai cột do thay đổi cách thanh toán, kết toán ghi rõ chỉ thu một lần.

**Đối chứng cần loại.** `overlapping_remedies`.

**Mã rủi ro để tra cứu.** `B-PEN-03`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-033 · cross_clause

- **C01 · đoạn chính** — Điều 8. Bên thuê để thẻ trong tủ bàn giao ngày 6; chủ nhà kiểm tra nhà và xác nhận nhận lại ngày 9.
- **C02 · đoạn đối chiếu** — Điều 12. Tiền chậm trả bắt đầu tính khi chưa hoàn tất bước nhận tài sản, không nói bước nào tại Điều 8.

**Gợi ý chọn.** `return_milestones`. Giao thiết bị và bàn giao nhà thực tế có ngày khác nhau, còn điều chậm trả không rõ cách tính.

**Đối chứng cần loại.** `renewal_vs_exit`.

**Mã rủi ro để tra cứu.** `B-TRM-06`, `B-PEN-05`.

**Cần so nhiều điều.** `C01`, `C02`.

**Câu hỏi pháp lý.** Kiểm tra khi nào được coi là giao trả và quá hạn.

## GV1-034 · ambiguous

- **C01 · đoạn chính** — Tin nhắn chỉ ghi sẽ để lại túi đồ cho bảo vệ vào cuối tuần, không nêu căn hay thiết bị nào.

**Gợi ý chọn.** rỗng. Một tin nhắn dự kiến giao thiết bị chưa xác định khu nhà, mốc giao hay nhận.

**Đối chứng cần loại.** `return_milestones`.

**Mã rủi ro để tra cứu.** `A-TRM-05`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-035 · positive

- **C01 · đoạn chính** — Phụ lục thay lịch học của người thuê và kéo dài ngày trả căn thêm hai tháng, nhưng lịch kết thúc đính kèm cùng bộ hồ sơ vẫn ghi ngày trả gốc và đều có chữ ký.

**Gợi ý chọn.** `annex_conflict`. Cùng thời hạn nhưng hai tài liệu ký cùng kỳ cho hai ngày kết thúc khác nhau.

**Đối chứng cần loại.** `renewal_vs_exit`.

**Mã rủi ro để tra cứu.** `B-TRM-04`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Xem phạm vi sửa đổi và điều khoản ưu tiên.

## GV1-036 · negation

- **C01 · đoạn chính** — Phụ lục thay số tổng đài quản lý. Giá thuê, kỳ thu và phương thức trả trong bảng đính kèm giữ nguyên theo hợp đồng đã ký.

**Gợi ý chọn.** rỗng. Phụ lục chủ động giữ nguyên bảng thanh toán và chỉ đổi đầu mối liên lạc.

**Đối chứng cần loại.** `annex_conflict`.

**Mã rủi ro để tra cứu.** `B-DEP-08`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-037 · paraphrase

- **C01 · đoạn chính** — Số tiền gửi làm tin đã nhận được ghi vào mục thanh toán ba tháng cuối. Phiếu thu do người giữ sổ lại ghi khoản phải trả sau khi dọn đi.

**Gợi ý chọn.** `deposit_identity`. Cụm ghi có vào kỳ thanh toán trái với mô tả tiền gửi làm tin.

**Đối chứng cần loại.** `deposit_forfeiture`.

**Mã rủi ro để tra cứu.** `B-DEP-08`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Kiểm tra bản chất khoản và phụ lục thanh toán.

## GV1-038 · negative

- **C01 · đoạn chính** — Cửa hàng gửi lại tiền đơn hàng đã hủy sau khi nhận lại món hàng, giấy thuê căn không có quan hệ với đơn này.

**Gợi ý chọn.** rỗng. Tiền gửi trả lại là phí mua cửa đã hủy, không phải khoản bảo đảm thuê.

**Đối chứng cần loại.** `deposit_refund_clock`.

**Mã rủi ro để tra cứu.** `A-DEP-04`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-039 · ambiguous

- **C01 · đoạn chính** — Ảnh chụp góc bảng ghi một dòng âm 420 nghìn, không còn tiêu đề bảng hoặc mã giao dịch.

**Gợi ý chọn.** rỗng. Thiếu nội dung từng dòng và thiếu số tiền gốc, chưa đủ để xác định khoản trừ.

**Đối chứng cần loại.** `deposit_deductions`.

**Mã rủi ro để tra cứu.** `B-DEP-02`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-040 · paraphrase

- **C01 · đoạn chính** — Khi người thuê tự ý giao căn cho người khác để rời trước kỳ, số gửi làm tin chuyển hẳn về bên cho thuê. Phụ lục chấp thuận đổi người ở đang được để trống.

**Gợi ý chọn.** `deposit_forfeiture`. Hậu quả phần tiền bảo đảm chuyển hẳn cho bên cho thuê gắn với một điều về vi phạm.

**Đối chứng cần loại.** `deposit_refund_clock`.

**Mã rủi ro để tra cứu.** `A-DEP-03`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Xem điều kiện và hiệu lực của việc chuyển hẳn khoản bảo đảm.

## GV1-041 · mixed_topic

- **C01 · đoạn nhiễu** — Kế toán gửi thông báo thời điểm kê khai cho chủ nhà.
- **C02 · đoạn chính** — Điều 15. Bên thuê chỉ phải dọn sau khi hồ sơ vi phạm được giao trực tiếp và đã quá thời hạn giải trình ghi tại Điều 14.

**Gợi ý chọn.** `termination_notice_clock`. Đơn thông báo thuế ở đoạn riêng; chỉ điều giao hồ sơ vi phạm gắn với ngày kết thúc.

**Đối chứng cần loại.** `tax_incidence`.

**Mã rủi ro để tra cứu.** `B-TRM-01`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Kiểm tra sự kiện gửi và người được nhận.

## GV1-042 · negation

- **C01 · đoạn chính** — Phiếu nhắc hết kỳ ghi việc trao đổi lịch lần sau chưa phải là gia hạn, và bên thuê đã xác nhận trả nhà đúng lịch.

**Gợi ý chọn.** rỗng. Câu loại việc kéo dài tự động và chỉ nêu yêu cầu thỏa thuận riêng, không có kỳ mới đang tranh chấp.

**Đối chứng cần loại.** `renewal_vs_exit`.

**Mã rủi ro để tra cứu.** `A-TRM-03`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-043 · paraphrase

- **C01 · đoạn chính** — Người trông coi căn hộ đứng ra chốt giấy thuê, yêu cầu chuyển tiền vào ví của mình. Chủ nhà chỉ gửi tin giao nhiệm vụ giữ chìa trong tuần.

**Gợi ý chọn.** `lessor_identity`. Tên người cầm chìa không đủ thay thế thẩm quyền ký hoặc thu.

**Đối chứng cần loại.** `sublease_scope`.

**Mã rủi ro để tra cứu.** `B-AUT-05`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Kiểm tra chấp thuận chủ nhà và phạm vi giao tiền.

## GV1-044 · ambiguous

- **C01 · đoạn chính** — Tin nhắn ghi hỏi thêm người nhà trước khi xem phòng; hai số điện thoại được gửi để tiện hẹn giờ, thiếu giấy hoặc lời xác nhận sở hữu.

**Gợi ý chọn.** rỗng. Cách xưng hô gia đình và hai số điện thoại chưa xác lập sở hữu chung.

**Đối chứng cần loại.** `co_owner_consent`.

**Mã rủi ro để tra cứu.** `B-AUT-02`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-045 · paraphrase

- **C01 · đoạn chính** — Người thuê giao phần đang sử dụng cho hộ khác có trả tiền đều mỗi tuần. Chủ nhà chỉ chấp thuận cho dùng buồng dưới, thỏa thuận mới gồm cả phòng chứa đồ.

**Gợi ý chọn.** `sublease_scope`. Người thuê cũ chuyển quyền sử dụng có thu tiền vượt diện tích đồng ý.

**Đối chứng cần loại.** `renewal_vs_exit`.

**Mã rủi ro để tra cứu.** `A-AUT-01`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Xác minh bản chất giao dịch và hiệu lực đồng ý.

## GV1-046 · negation

- **C01 · đoạn chính** — Màu tường phai theo thời gian đã được ghi nhận trong biên bản và bị gạch khỏi cột yêu cầu bồi thường tại buổi bàn giao.

**Gợi ý chọn.** rỗng. Hai bên đã ghi loại phần xuống màu khỏi danh sách đền và không có yêu cầu trái chiều.

**Đối chứng cần loại.** `wear_baseline`.

**Mã rủi ro để tra cứu.** `B-PEN-02`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-047 · ambiguous

- **C01 · đoạn chính** — Tin nhắn từ thợ ghi nếu đồng ý sẽ qua vào chiều mai, không ghi người đặt việc, hạng mục hay người chịu giá.

**Gợi ý chọn.** rỗng. Chỉ có báo giá và chưa có nội dung xác định công việc, báo trước hoặc ai chịu phí.

**Đối chứng cần loại.** `repair_reimbursement`.

**Mã rủi ro để tra cứu.** `B-MNT-04`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-048 · paraphrase

- **C01 · đoạn chính** — Trong đợt chống thấm sàn, căn buộc đóng cửa và người thuê ở nhờ chỗ khác. Phiếu thu vẫn tính tiền cho những ngày chủ nhà dặn không vào.

**Gợi ý chọn.** `repair_disruption`. Việc mất công năng do công trình và lịch tính tiền cần cùng thời kỳ.

**Đối chứng cần loại.** `wear_baseline`.

**Mã rủi ro để tra cứu.** `B-MNT-03`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Xác minh việc phải ở nơi khác và tác động đến tiền thuê.

## GV1-049 · ambiguous

- **C01 · đoạn chính** — Mẫu giao nhận có một ô sẽ gửi hóa đơn sau. Nội dung ô bỏ trống và chưa có chứng từ nào kèm theo.

**Gợi ý chọn.** rỗng. Câu nhắc hóa đơn không có giá, chủ thể chịu hoặc thỏa thuận nộp thay.

**Đối chứng cần loại.** `tax_incidence`.

**Mã rủi ro để tra cứu.** `B-TAX-03`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Không chuyển chuyên gia trong phạm vi gán nhãn của ca này.

## GV1-050 · positive

- **C01 · đoạn chính** — Bên thuê cất chìa vào hộp niêm phong và báo thời điểm gửi. Điều bàn giao ghi quản lý mở hộp sau cuối tuần nhưng không xác định bên nào ký hoặc ngày hoàn tất.

**Gợi ý chọn.** `return_milestones`. Cụm điều bàn giao không xác định thời điểm nhận nếu hộp khóa được mở muộn.

**Đối chứng cần loại.** `deposit_deductions`.

**Mã rủi ro để tra cứu.** `A-TRM-05`.

**Cần so nhiều điều.** Không bắt buộc.

**Câu hỏi pháp lý.** Kiểm tra dấu vết tiếp nhận chìa khóa và quyền người giữ hộp.
