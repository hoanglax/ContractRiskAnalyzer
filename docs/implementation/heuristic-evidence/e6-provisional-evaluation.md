# E6 — Đánh giá tạm thời trên ứng viên Golden Set v1

**Khuyến nghị: Chưa đủ kết luận, chờ rà soát độc lập của con người.** Giữ baseline v1 trong cấu hình hiện hành và lưu selective v2 như một ứng viên thử nghiệm. Hai KB cho cùng thứ hạng trên cả 50 ca. Phép thử chỉ dùng mã phân loại có sẵn trong ca tổng hợp và chỉ đánh giá chọn heuristic. Kết quả độc lập do con người rà soát hiện chưa có.

## Ba nguồn kết quả

1. **E4.3 đã đo trên 126 ca phát triển tổng hợp.** Ở K=3, baseline A có precision 69,05%, recall 69,84%, 20 FP và 23 FN. Selective v2, ký hiệu C trong E4.3, có precision 70,63%, recall 71,43%, 20 FP và 21 FN. Hai chế độ văn bản và điều khoản cho cùng tổng số. E4.3 dùng mã rủi ro rỗng và precision theo số mục trả về và recall theo số nhãn đúng, cho cả hai điểm 1 khi nhãn và kết quả đều rỗng. Các số này thuộc phép đo cũ; khác bộ ca, mã đầu vào và cách tính so với E6. E4.3 dùng lại tập E4.2 để chọn hai thay đổi trigger cho `deposit_refund_clock` và `renewal_vs_exit`.
2. **E6 mới đo trên 50 ứng viên Golden Set v1.** Có 38 ca vào phép đo chính và cả 50 ca vào phân tích độ nhạy dùng nhãn ứng viên gốc.
3. **Chưa có kết quả Golden Set do con người rà soát độc lập.** ACCEPT ở đây là quyết định sơ bộ của AI. Tệp kết quả giữ nguyên bản ghi AI và trạng thái người rà/pháp lý từ nguồn.

## Ca đủ điều kiện

| Loại ca | Có nhãn | Nhãn rỗng có căn cứ | REVISE chưa chốt | DEFER | Tổng |
|---|---:|---:|---:|---:|---:|
| ambiguous | 0 | 5 | 0 | 2 | 7 |
| cross_clause | 7 | 0 | 4 | 0 | 11 |
| mixed_topic | 1 | 3 | 1 | 0 | 5 |
| negation | 0 | 6 | 1 | 0 | 7 |
| negative | 0 | 5 | 0 | 0 | 5 |
| paraphrase | 6 | 0 | 1 | 1 | 7 |
| positive | 5 | 0 | 2 | 0 | 7 |
| **Tổng** | **19** | **19** | **9** | **3** | **50** |

Phép đo chính dùng các ca AI ghi ACCEPT. Với chuỗi expected rỗng, chỉ đưa vào nếu nhãn ứng viên là danh sách rỗng và AI ghi heuristic loại trừ cụ thể. Chẳng hạn GV1-010 giữ nhãn rỗng vì thiếu bằng chứng phù hợp. Có 0 ca thiếu bản ghi hoặc thiếu nhãn trong nhóm ACCEPT. Tất cả 9 REVISE mới có đề xuất sửa trong dữ liệu, chưa có bản chốt, kể cả GV1-001. Ba DEFER là GV1-002, GV1-012 và GV1-039. Các heuristic bị loại trừ được giữ riêng để nhận diện FP đã nêu đích danh.

## Đầu vào và kiến trúc

- **A và E tương đương.** Cả hai dùng KB v1 và gọi trực tiếp `HeuristicRetriever.select` với bộ điều kiện hiện hành. E trỏ đến A. B dùng cùng mã chọn, thay KB bằng selective candidate của E4.3.
- **C** bỏ bước xét bằng chứng từ vựng tại điểm nối trong bộ chọn, giữ xếp hạng của bộ chọn rồi chỉ lấy heuristic có giao `risk_codes` chính xác. Hòa điểm mã dùng số nhóm taxonomy trùng và ID. Đây là đối chứng lấy theo mã, với bộ lọc giao mã chỉ áp dụng cho C.
- **D** dùng KB v1, bỏ cả cụm loại trừ trong KB và cụm gây nhiễu định nghĩa sẵn. Các điều kiện nghĩa trong matcher vẫn có hiệu lực, gồm phủ định, ngữ cảnh bắt buộc, nhóm trigger, alias và nhận diện cấu trúc. Hai ablation chỉ thay cấu hình hoặc điểm nối trong tiến trình đánh giá offline.
- **Mã rủi ro là tín hiệu xếp hạng trong bộ chọn hiện hành.** Một heuristic đủ bằng chứng từ vựng vẫn có thể được chọn khi không trùng mã hay nhóm. Thứ tự là số mã trùng giảm dần, số nhóm trùng giảm dần, số cụm từ vựng khớp giảm dần, ID tăng dần. Nhóm được suy ra từ mã qua taxonomy. Tầng dựng gói Explanation sau đó còn kiểm tra phạm vi và bằng chứng hỗ trợ. E6 đo trực tiếp bộ chọn.
- **Trigger** là OR trong một nhóm và AND giữa mọi nhóm. Matcher dùng casefold, Unicode NFC và token hóa theo từ. Các luật thuê nhà thêm alias, hạn chế cụm dương bị phủ định và kiểm tra nhóm/ngữ cảnh bắt buộc. Chúng xét từng đoạn dùng được; một số luật xét cả cặp đoạn liền kề trong danh sách đoạn còn dùng được khi có từ nối phù hợp. Heuristic tùy chỉnh không có luật riêng dùng các đoạn còn lại chung một cửa sổ. Khi cửa sổ trigger không đạt, một số luật thử nhận diện quan hệ cấu trúc, kể cả liên đoạn.
- **Loại trừ** áp dụng cho từng passage đã chuẩn hóa. Một cụm loại trừ hoặc gây nhiễu khớp sẽ bỏ đoạn đó khỏi heuristic tương ứng. Cụm phủ định vẫn có thể khớp khi tìm veto. Không có bước veto nguyên hợp đồng theo một chuỗi, cũng không có trường bằng chứng Risk Detection riêng trong API bộ chọn. Với E6 mỗi passage là một điều khoản nguồn, kể cả đoạn gây nhiễu ngoài vị trí bằng chứng gợi ý. Chế độ truyền chuỗi của API có quy tắc tách câu riêng.
- **Mã giả định (oracle-code).** Các mã `relevant_taxonomy_codes` do bộ ứng viên cung cấp khớp tập mã trong AI pre-review trên cả 50 ca và tồn tại trong taxonomy. Chúng chưa được đối chiếu với đầu ra Detection. Mã cùng nguồn với nhãn có thể ưu ái C. Không suy ra chất lượng Risk Detection hoặc hiệu quả Explanation từ phép thử này.

Mọi cấu hình dùng cùng điều khoản theo thứ tự gốc, cùng mã, cùng danh mục truyền trực tiếp rỗng, cùng domain, cùng K=3 và `include_drafts=True` chỉ trong đánh giá offline. Bộ chọn trả thứ hạng đến 18 mục để phân biệt không qua điều kiện chọn với rơi dưới K.

## Kết quả mới

Precision@3 là trung bình TP/3 trên mọi ca. Vị trí không lấp không có điểm. Recall@3 là trung bình TP/số nhãn đúng trên các ca có ít nhất một nhãn. Ca nhãn rỗng có mọi kết quả trả về tính là FP và được đếm vào chỉ số trả rỗng đúng nếu không chọn gì. CSV để trống và JSON ghi `null` khi mẫu số bằng 0. Precision trên mục trả về, TP/(TP+FP), và micro recall cũng có trong dữ liệu.

| Cấu hình | Precision@3 | Recall@3 | TP | FP | FN | Trả rỗng đúng |
|---|---:|---:|---:|---:|---:|---:|
| A / E · đầy đủ, KB v1 | 0,88% | 5,26% | 1 | 0 | 19 | 19/19 |
| B · đầy đủ, selective v2 | 0,88% | 5,26% | 1 | 0 | 19 | 19/19 |
| C · chỉ taxonomy | 17,54% | 100% | 20 | 30 | 0 | 0/19 |
| D · taxonomy và matcher, bỏ veto theo đoạn | 0,88% | 5,26% | 1 | 0 | 19 | 19/19 |

A→B và D→A có chênh lệch 0 ở mọi chỉ số và không đổi thứ hạng. Từ C sang A/E, precision@3 giảm 16,67 điểm phần trăm, recall@3 giảm 94,74 điểm, FP giảm 30 và FN tăng 19; 37/38 ca đổi danh sách top 3. C có precision trên mục trả về là 40%. A/E đạt 100% theo chỉ số này từ đúng **một** mục trả về.

**Độ nhạy, nhãn ứng viên gốc trên 50 ca.** A/B/D/E cùng đạt precision@3 0,67%, recall@3 3,57%, 0 FP và 29 FN. C đạt 20,00%, 100%, 45 FP và 0 FN. Nhãn expected của 38 ca chính trùng nhãn ứng viên ở các ca tương ứng. Phân tích này mở rộng quần thể bằng các nhãn gốc của 12 ca chưa chốt; danh sách rỗng ở đó vẫn mang tính sơ bộ.

## Sai số và nguy cơ trùng ý

- **GV1-015** là ca đúng duy nhất của A/B/D/E với `co_owner_consent`. Các bỏ sót của A/E đều xảy ra ở bước chọn, trước top 3. Có 8 FN ở 7 ca liên điều khoản, 6 FN ở 6 ca diễn đạt lại, 4 FN ở 5 ca positive và 1 FN ở 4 ca mixed_topic.
- **GV1-003** và **GV1-011** vẫn bỏ sót hai heuristic đã sửa trigger trong v2. **GV1-019** bỏ sót cả `wear_baseline` và `deposit_deductions`. D không cứu được các ca này. Kết quả không quy các lỗi này cho veto theo đoạn.
- **GV1-008** cho thấy hạn chế của mã giả định. C trả `deposit_forfeiture` dù AI ghi loại trừ, đồng thời trả thừa `overlapping_remedies`. **GV1-003** cho thấy một mã có thể dẫn đến nhiều heuristic. C tìm được nhãn đúng và trả thừa `annex_conflict` cùng `deposit_identity`. Trong 30 FP của C có 19 mục thuộc danh sách loại trừ rõ ràng.
- So sánh cả 50 ứng viên với 126 ca phát triển E4.2/E4.3 không thấy văn bản trùng hệt sau chuẩn hóa Unicode và token hóa. Tệp JSON giữ ba hàng xóm gần nhất theo độ giống ký tự trong cùng heuristic trọng tâm. Đây là cách sàng lọc văn bản; đối chiếu nội dung vẫn phát hiện mẫu gần nhau. **GV1-048 / E42-078** cùng mô tả nhà không sử dụng được khi sửa nhưng lịch thu vẫn tính tiền. **GV1-021 / E42-071** cùng mô tả người thuê yêu cầu hoàn tiền sau khi gọi thợ, dù khác loại sự cố và phản hồi. **GV1-017 / E42-062** cùng đặt sự cho phép thuê lại cạnh dữ kiện vượt phạm vi cho phép. Ngược lại, cặp giống chữ nhất **GV1-036 / E42-120** khác điều cốt lõi, một phụ lục giữ nguyên giá còn ca kia đổi giá. Mẫu tình huống tương tự làm giảm mức độc lập của phép đo; phép sàng lọc không xác lập nguồn gốc chung hay chứng minh đã phát hiện hết các cặp trùng ý.

Kết quả phù hợp để ưu tiên kiểm tra các trigger và cấu trúc trên ca liên điều khoản hoặc diễn đạt lại. Trước khi dùng để chọn KB, cần nhãn độc lập đã chốt và một phép đo dùng mã từ Detection thật.

## Tái lập

Kết quả theo ca, loại tình huống và heuristic nằm trong các tệp JSON/CSV. Manifest lưu mã băm đầu vào, thiết lập và ánh xạ E→A. Các lệnh đã chạy, kết quả kiểm thử và sai khác của bộ kiểm thử Explanation có trong [RUNS.md](../../../data/heuristic_eval/e6_provisional/RUNS.md).

