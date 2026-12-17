# Golden Set v1 — Độ bao phủ và kiểm tra rò rỉ

Kiểm tra đạt với **50 ca ứng viên**, 18/18 heuristic có nhãn dương đề xuất và 65 vị trí bằng chứng khớp lát cắt Unicode. Có 22 ca nhãn rỗng và 2 ca đa nhãn.

Xuất xứ toàn bộ là tình huống hợp đồng tổng hợp do AI viết riêng cho E5.1. Có 28 ca cần chuyển câu hỏi pháp lý và 22 ca không cần trong phạm vi gán nhãn. Không có ca trích dẫn hoặc chuyển thể từ tranh chấp. Tất cả nhãn chờ rà soát và chưa chạy retrieval.

## Theo heuristic

| Heuristic | Ca lấy làm trọng tâm | Ca gợi ý chọn | Ca gợi ý loại |
| --- | ---: | ---: | ---: |
| `annex_conflict` | 2 | 2 | 1 |
| `co_owner_consent` | 3 | 1 | 4 |
| `deposit_deductions` | 3 | 3 | 5 |
| `deposit_forfeiture` | 3 | 2 | 5 |
| `deposit_identity` | 3 | 2 | 2 |
| `deposit_refund_clock` | 3 | 2 | 2 |
| `lessor_identity` | 3 | 2 | 1 |
| `overlapping_remedies` | 2 | 1 | 1 |
| `renewal_vs_exit` | 3 | 2 | 5 |
| `rent_increase` | 2 | 1 | 4 |
| `repair_disruption` | 3 | 2 | 2 |
| `repair_reimbursement` | 3 | 1 | 2 |
| `return_milestones` | 3 | 2 | 1 |
| `sublease_scope` | 3 | 2 | 3 |
| `tax_incidence` | 3 | 1 | 3 |
| `termination_notice_clock` | 3 | 2 | 3 |
| `utility_service_fees` | 2 | 1 | 3 |
| `wear_baseline` | 3 | 1 | 3 |

## Theo loại

| Loại | Số ca |
| --- | ---: |
| `ambiguous` | 7 |
| `cross_clause` | 11 |
| `mixed_topic` | 5 |
| `negation` | 7 |
| `negative` | 5 |
| `paraphrase` | 8 |
| `positive` | 7 |

## So với dữ liệu đã có

| Tệp đầu vào | Ca |
| --- | ---: |
| `data/heuristic_eval/vn_residential_rental_v1.json` | 46 |
| `data/heuristic_eval/vn_residential_rental_holdout_v2.json` | 30 |
| `data/heuristic_eval/explanation_ab_v1.json` | 11 |
| `data/heuristic_eval/e4_2/synthetic-scenarios.json` | 126 |
| `data/context_eval/context_selection_synthetic_v1.json` | 5 |
| `data/context_eval/offline_context_synthetic_v1.json` | 29 |

So toàn văn sau chuẩn hóa NFC, chữ thường, bỏ dấu câu và rút gọn khoảng trắng, giữ dấu tiếng Việt. Đánh dấu trùng chính xác, Jaccard cụm 4 token từ 0,45 hoặc SequenceMatcher từ 0,82. Kiểm tra cả các cặp trong tập mới và giữa tập mới với các đầu vào trên.

| Phạm vi | Số cặp | Trùng hoặc gần trùng qua ngưỡng | Jaccard cao nhất | SequenceMatcher cao nhất |
| --- | ---: | ---: | --- | --- |
| Tập mới với tập cũ | 12350 | 0 | 0.043 · GV1-043 / vn_residential_rental_v1.json / VN-07 | 0.516 · GV1-036 / synthetic-scenarios.json / E42-120 |
| Trong tập mới | 1225 | 0 | 0.018 · GV1-014 / GV1-016 | 0.456 · GV1-034 / GV1-047 |

Kiểm tra thêm rằng sáu tệp phát triển và các script đánh giá hiện có không chứa ID tập mới hoặc tham chiếu tới thư mục tập mới. Các script đang trỏ đến đầu vào riêng. Tập E5.1 nằm ngoài các đầu vào đó và không được dùng để chọn trigger.

Đọc thêm hai cặp gần nhất với dữ liệu cũ. GV1-043 có tin nhắn giao nhiệm vụ giữ chìa và yêu cầu chuyển tiền vào ví của người trông coi; VN-07 dựa trên việc tên giấy chứng nhận khác tên người ký. GV1-036 thay đầu mối liên lạc và giữ nguyên bảng giá; E42-120 thay giá cùng kỳ nên kiểm tra xung đột. Các cặp vẫn chia sẻ chủ đề và cần người gán nhãn độc lập đối chiếu.

**Rủi ro còn lại.** Ngưỡng đo theo chữ không phát hiện mọi bản diễn đạt tương đương. Người soạn đã biết taxonomy, mục tiêu heuristic và kết quả nghiên cứu trước đó. Cần người rà soát độc lập đối chiếu các cặp gần nhất ở trên và sửa hoặc thay ca nếu thấy lặp về tình huống. Đây là tập giữ lại cho đánh giá sau khi khóa nhãn, với mức độ độc lập về nhãn còn chờ người rà soát.

## Khối lượng rà soát

Một lượt có 50 dòng để quyết định, gồm 12 ca bắt buộc so nhiều điều. Có 28 câu hỏi để phân luồng pháp lý. Rà từng nhóm nhỏ và lưu ý kiến bất đồng trước khi khóa tập.

## Dấu vết dữ liệu

| Đầu vào | SHA-256 |
| --- | --- |
| `data/heuristic_eval/golden_v1/candidate-scenarios.json` | `8f041a8d91df5b126cb1f14555fb8d411722c27e64b59b6e5eef14511a7644bc` |
| `data/heuristics/vn_residential_rental.json` | `110a3d323211c9e7d1031ad216669c0350b057b7a73ee6a62766a018c23f7884` |
| `data/heuristic_eval/e4_3/selective-candidate-knowledge.json` | `45fa6ec79f717eeb08a5227b29353a5ec0069273955139684d45a3e93cd22962` |
| `data/heuristic_evidence/registry.json` | `98d1ef4cf1c05bf40a0beab0b2359528a2e56460be889e440807555d65368595` |
| `data/taxonomy/taxonomy.json` | `0800de52f5f06c15b95640e8f6270d2f518d6cf891a4e4b7e19c5eb80f0b33d6` |
| `data/heuristic_eval/vn_residential_rental_v1.json` | `52f28fdc819fad22534e113167678898be760a9bf7c39721bf222315b697b1ff` |
| `data/heuristic_eval/vn_residential_rental_holdout_v2.json` | `99f1bd12fe2bf8d3cedd65b4663522d007da1c90eeffde5f37133c28342a62b0` |
| `data/heuristic_eval/explanation_ab_v1.json` | `559a1dff9485010dd88e6a8ccb1dcbec4702ad6d673a08be6d75c287d704946e` |
| `data/heuristic_eval/e4_2/synthetic-scenarios.json` | `ecdd8de9fdbfbe1601ef06079a4a2c8fe1ab670690da14a3aba06b30058b7a00` |
| `data/context_eval/context_selection_synthetic_v1.json` | `8abae57fdb0a69fd0f442c824cff7bbd8f4dc98a76a34d806d76bb4e5c554e82` |
| `data/context_eval/offline_context_synthetic_v1.json` | `e5130787c7d49b75caad66a35c2ddff1841d4428a6a06eb373bd8bd6842443ca` |
