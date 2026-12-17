# E6.1 — Chẩn đoán các ca bỏ sót heuristic

**Kết luận trước E7: chưa thấy lỗi triển khai cần sửa để tiếp tục đo.** Cả 19 nhãn bị bỏ sót ở 18 ca đều dừng ở bước xét bằng chứng từ vựng trước khi xếp hạng. Giữ pipeline hiện hành và ghi nhận giới hạn bao phủ từ vựng. Kết luận chỉ áp dụng cho các ca tổng hợp có nhãn sơ bộ từ AI và mã rủi ro giả định. Chưa có kết quả benchmark được con người rà độc lập.

## Đường đi qua bộ chọn

Script gọi bộ chọn hiện hành với đủ 18 mục, dùng đúng các điều khoản theo thứ tự gốc, mã giả định và chế độ draft offline của E6. Nó quan sát các cổng thực sự được thực thi trong `rental_matching.evidence` và trả lại kết quả nguyên trạng. Thứ hạng đầy đủ khi chạy lại khớp artifact E6 cho cả baseline và selective v2 ở mọi ca có bỏ sót. JSON lưu đoạn chuẩn hóa, cụm KB và alias khớp, cụm bị phủ định, cụm veto, nhóm ngữ cảnh, cửa sổ thực sự được xét, thứ tự qua cổng, đường fallback cấu trúc, mã/nhóm taxonomy và trạng thái điểm/xếp hạng cuối.

| Nguyên nhân | Số nhãn |
|---|---:|
| Không khớp nhóm trigger dương nào trong các cửa sổ hợp lệ | 15 |
| Có nhóm khớp nhưng vẫn thiếu ít nhất một nhóm ở mọi cửa sổ | 4 |
| Các nhóm đều có mặt nhưng nằm ở các cửa sổ khác nhau | 0 |
| Đủ trigger nhưng bị chặn bởi ngữ cảnh, hoặc mọi đoạn bị veto | 0 |
| Đã được chọn làm ứng viên nhưng nằm dưới top 3 | 0 |

Cổng báo lỗi đầu tiên trên **28 cửa sổ** có 23 lần thiếu trigger và 5 lần thiếu ngữ cảnh bắt buộc. Năm cửa sổ lỗi ngữ cảnh thuộc bốn nhãn, đều đã thiếu trigger, nên số lỗi ngữ cảnh không cộng thêm vào 19 nhãn bỏ sót. Fallback cấu trúc được gọi cho cả 19 nhãn và không trả bằng chứng. Với một số heuristic, hàm fallback được gọi nhưng không có nhánh cấu trúc riêng.

## Từng nhãn bỏ sót

“Nhóm khớp” tính cả alias sau chuẩn hóa và xét phủ định. “Cổng dừng” là cổng đầu tiên chặn mỗi cửa sổ. Tất cả các hàng đều có giao mã taxonomy chính xác, không khớp cụm loại trừ KB hoặc distractor riêng và không được tạo ứng viên. Do đó điểm và hạng cuối của full retrieval đều là `null`. Cột hạng C chỉ thể hiện hạng của phép thử theo mã.

| Ca | Heuristic kỳ vọng | Mã trùng | Nhóm khớp | Cổng dừng | Hạng C |
|---|---|---|---|---|---:|
| GV1-003 | deposit_refund_clock | B-DEP-04 | 0/1 | Trigger | 3 |
| GV1-005 | deposit_deductions | B-DEP-02 | 0/1 | Trigger | 1 |
| GV1-006 | deposit_deductions | A-DEP-02 | 0/1 | Trigger | 1 |
| GV1-007 | deposit_forfeiture | B-DEP-03 | 0/1 | Trigger | 1 |
| GV1-011 | renewal_vs_exit | A-TRM-03, B-TRM-04 | 0/2 | Ngữ cảnh bắt buộc | 1 |
| GV1-013 | lessor_identity | B-AUT-01, B-AUT-05 | G1, “bên cho thuê”; thiếu G2 | Trigger | 1 |
| GV1-017 | sublease_scope | B-AUT-01 | 0/1 | Trigger | 2 |
| GV1-019 | deposit_deductions | B-DEP-02 | 0/1 | Trigger | 1 |
| GV1-019 | wear_baseline | B-TRM-05 | 0/1 | Trigger | 2 |
| GV1-021 | repair_reimbursement | B-MNT-04 | 0/2 | Ngữ cảnh bắt buộc | 1 |
| GV1-023 | repair_disruption | A-MNT-05, B-MNT-03 | 0/2 | Trigger | 1 |
| GV1-027 | utility_service_fees | B-DEP-07 | 0/1 | Trigger | 1 |
| GV1-033 | return_milestones | B-PEN-05, B-TRM-06 | G1, “bàn giao”; thiếu G2 | Ngữ cảnh bắt buộc | 1 |
| GV1-037 | deposit_identity | B-DEP-08 | 0/2 | Trigger | 2 |
| GV1-040 | deposit_forfeiture | A-DEP-03 | 0/1 | Trigger | 1 |
| GV1-043 | lessor_identity | B-AUT-05 | G1, “chủ nhà”; thiếu G2 | Trigger | 1 |
| GV1-045 | sublease_scope | A-AUT-01 | 0/1 | Trigger | 2 |
| GV1-048 | repair_disruption | B-MNT-03 | 0/2 | Trigger | 1 |
| GV1-050 | return_milestones | A-TRM-05 | G1, “bàn giao”; thiếu G2 | Ngữ cảnh bắt buộc | 1 |

Mỗi nhóm chứa các cụm thay thế OR; cổng trigger đòi tất cả nhóm có ít nhất một cụm dương trong cùng cửa sổ. Điều khoản có G1 trong bốn hàng trên đều là C01. Không tìm thấy cụm KB hay alias bị loại do phủ định trong các cặp bỏ sót. Dạng NFD của chính các điều khoản cũng không thay đổi kết quả bỏ sót. Matcher vẫn có giới hạn với diễn đạt khác nghĩa bề mặt. Ví dụ GV1-037 dùng “số tiền gửi làm tin”; GV1-048 kể việc chống thấm và phải ở nhờ thay vì dùng các cụm cố định về sửa chữa hoặc mất khả năng ở. Đây là thiếu bao phủ cụm đã cấu hình; phép thử không chứng minh sự cố chuẩn hóa Unicode hoặc xác nhận nhãn đúng về pháp lý.

## Đối chiếu harness và selective v2

- E4.3 dùng 126 ca phát triển tổng hợp và chạy hai chế độ. `text` đưa chuỗi đầy đủ vào bộ chọn để tách theo dấu câu; `clauses` truyền `passages` của ca với ID `part-N`. Cả hai truyền mã rủi ro và nhóm rỗng, đo K=1, 3, 5. E6 chính dùng 38 ca, truyền mọi điều khoản có ID nguồn và mã taxonomy giả định, đo K=3. Cả hai dùng cùng bộ chọn và cho phép draft trong tiến trình offline.
- Chạy lại 19 cặp với điều khoản gốc nhưng bỏ mã, với toàn văn có và không có mã, chỉ các điều khoản liên quan và toàn văn gộp làm một passage. Không phép thử nào đưa các nhãn này vào danh sách ứng viên. Gộp passage chỉ là kiểm tra giả thuyết nhóm nằm khác cửa sổ, không phải cấu hình đề xuất. Điều này loại trừ các khác biệt đầu vào đã thử như nguyên nhân trực tiếp. E6 chưa đo cách runtime lập cửa sổ từ bằng chứng Detection hoặc tác động của tầng dựng gói Explanation.
- Trong full retrieval, taxonomy chỉ tham gia xếp hạng sau khi có bằng chứng từ vựng. Mọi nhãn bỏ sót đều giao mã chính xác và xuất hiện trong ba hạng đầu của C. Với mã giả định, điều đó cho thấy cổng lexical làm giảm recall; không phải lý do để bỏ cổng hoặc coi C là kết quả Detection.
- Selective v2 sửa đúng các ca kiểm soát phát triển. Trên E42-013, “gửi lại khoản bảo chứng” khớp trigger mới. Trên E42-041, “tiếp tục thuê” và “không phản hồi” lấp hai nhóm mới. Hai ca đều được chọn trong top 3 ở cả chế độ `text` và `clauses`. GV1-003 dùng “hoàn khoản tiền bảo đảm”, không khớp các lựa chọn mới; fallback của heuristic cũng không nhận cụm đó làm hành động hoàn trả. GV1-011 mô tả việc chưa thống nhất giá mới rồi chờ xác nhận; các cụm thêm vào không khớp nhóm nào và cửa sổ thiếu ngữ cảnh bắt buộc. Sửa đổi không tác động các heuristic còn lại.

## Kiểm toán công thức

E6 dùng Precision@3 = tổng TP / (3 × số ca), kể cả khi trả ít hơn ba mục. Recall@3 lấy trung bình TP / số nhãn trên các ca có nhãn. Ca nhãn rỗng luôn đóng góp 0 vào tổng TP, vắng mặt khỏi mẫu số của recall và có thể tạo FP. Ca nhãn rỗng trả rỗng được báo riêng. Với A/E, Precision@3 = 1/114, Recall@3 = 1/19 và micro recall = 1/20 vì một ca có hai nhãn. Precision trên số mục trả về là 1/1.

E4.3 lấy precision theo số mục trả về và recall theo số nhãn, rồi lấy trung bình trên mọi ca. Với nhãn và kết quả đều rỗng, cả hai được tính 1; nếu chỉ một bên rỗng, cả hai bằng 0. Dùng quy ước này trên đúng thứ hạng E6 của A/E cho precision và recall cùng 20/38 = 52,63%, gồm 19 ca rỗng đúng và một ca dương đúng. FN vẫn là 19. Với C, quy ước cũ cho precision 39,91% và recall 50,00%, trong khi E6 cho 17,54% và 100%. Kết quả E4.3 đã công bố dùng ca phát triển và công thức riêng; chênh lệch số tổng hợp không chứng minh sai khác bộ chọn.

## Trước E7

Không cần thay đổi sản phẩm dựa trên các lỗi này. Thay đổi tối thiểu nên nằm ở harness E7: chốt quy ước điểm và báo riêng tỷ lệ trả rỗng đúng, ghi rõ chế độ tạo passage, rồi tách phép thử dùng mã giả định khỏi phép thử dùng mã Detection thực tế. Giữ hai ca kiểm soát E4.3 để xác nhận KB selective được tải đúng. Chốt nhãn độc lập trước khi chọn hướng cải thiện bao phủ, và dùng các ca phát triển riêng nếu cần thử thay đổi trong tương lai. Không dùng 19 nhãn sơ bộ để thêm phrase hay nới cổng.

[Tệp trace JSON](../../../data/heuristic_eval/e6_1_diagnosis/failure-traces.json) · [Lệnh tái lập và kết quả kiểm thử](../../../data/heuristic_eval/e6_1_diagnosis/RUNS.md)
