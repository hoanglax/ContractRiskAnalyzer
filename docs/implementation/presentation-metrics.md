# Số liệu trình bày · Contract Risk Analyzer

## 1. Kho tri thức pháp lý

| Chỉ số | Trước | Sau | Chênh lệch |
|---|---:|---:|---:|
| Tệp lập chỉ mục trên main | 15 | 15 | 0 |
| Văn bản pháp lý riêng biệt trên main | 14 | 14 | 0 |
| Đoạn truy xuất trên main | 5.749 | 5.749 | 0 |
| Truy xuất từ khóa, tìm thấy Điều gắn nhãn trong top 5 | 10/13 (76,92%) | 10/13 (76,92%) | 0 điểm % |

**Câu dùng trên slide:** “Hai mốc trên main có cùng kho luật và cùng thứ hạng trên 13 truy vấn test có nhãn. Nhánh mở rộng có thêm 15 tệp .txt và một tệp ngoài mẫu nạp. Lần dựng chỉ mục thử nghiệm dừng ở bước kiểm tra nội dung nguồn.”

**Biểu đồ:** Hai cặp cột 15→15 và 5.749→5.749 ở hai ô riêng. Ghi 14 văn bản riêng biệt vì phụ lục mẫu thuộc NĐ 96/2024.

*Chú thích.* Bộ truy xuất có 29 truy vấn gồm 15 dev và 14 test. Trong test có 7 nhãn viết tay, 4 đề xuất theo tiêu đề, 2 neo taxonomy và 1 ca thiếu nhãn được loại khỏi phép tính. Chỉ số là tỷ lệ tìm được Điều có khóa khớp nhãn hiện có. Chưa đo độ chính xác trích dẫn. 22 nguồn nghiên cứu và 55 ánh xạ là số liệu của Evidence Registry.

## 2. Bộ nhớ dài hạn

| Tập đo và chỉ số tại K=3 | Trước | Sau | Chênh lệch |
|---|---:|---:|---:|
| E4.3, 126 ca phát triển · Precision macro | 69,05% | 70,63% | +1,59 điểm % |
| E4.3 · Recall macro | 69,84% | 71,43% | +1,59 điểm % |
| E4.3 · FP / FN | 20 / 23 | 20 / 21 | 0 / −2 |
| E6, 38 ca AI sơ duyệt · Precision theo 3 vị trí | 0,88% | 0,88% | 0 |
| E6 · Recall macro trên 19 ca có nhãn dương | 5,26% | 5,26% | 0 |
| E6 · FP / FN | 0 / 19 | 0 / 19 | 0 / 0 |

**Câu dùng trên slide:** “Selective v2 tìm thêm hai nhãn trên 126 ca dùng để phát triển, giữ nguyên số dương giả. Trên 38 ca E6 sơ duyệt, v1 và v2 cho cùng thứ hạng. Chưa có benchmark được con người thẩm định độc lập.”

**Biểu đồ:** Hai ô độc lập cho E4.3 và E6, có ghi công thức dưới mỗi ô. Có thể dùng thêm biểu đồ FP/FN so sánh taxonomy-only với truy xuất đầy đủ trên E6, tương ứng 30/0 và 0/19. Đây là phép thử thành phần với mã rủi ro giả định.

*Chú thích.* E4.3 chấm 1 điểm cho ca nhãn rỗng và trả rỗng. E6 chia precision cho 114 vị trí và bỏ ca nhãn rỗng khi tính recall. E6 lấy 38 trong 50 ca ứng viên, gồm 19 ca có nhãn dương (20 nhãn) và 19 ca ghi rõ nhãn rỗng. Mười hai ca chưa chốt bị loại. Cả hai tập dùng dữ liệu tổng hợp và nhãn sơ bộ.

## 3. Bộ nhớ ngắn hạn

| Cùng 5 ca tổng hợp, đổi cờ short-term | Tắt | Bật | Chênh lệch |
|---|---:|---:|---:|
| Recall@3 macro của đích dẫn chiếu được gửi, 3 ca có đích | 0% | 50% | +50 điểm % |
| Đích gắn nhãn được gửi trong top 3 | 0/4 | 2/4 | +2 |
| Lượt gửi prompt dạng gói strict | 0/5 | 4/5 | +4 |
| Prompt trong hạn mức byte | 5/5 | 5/5 | 0 |
| Kích thước prompt trung bình | 1.442,4 byte | 1.821,2 byte | +378,8 byte (+26,26%) |

**Câu dùng trên slide:** “Khi bật cờ, hệ thống đưa 2 trong 4 đích dẫn chiếu gắn nhãn vào prompt ở bộ 5 ca. Một ca quay về luồng cũ vì bằng chứng bắt buộc vượt ngân sách. Chất lượng câu giải thích và độ trễ chưa được đo.”

**Biểu đồ:** Cột Recall@3 0→50%, ghi rõ 3 ca có đích. Bên cạnh có biểu đồ byte 1.442,4→1.821,2 và chú thích một lần fallback.

*Chú thích.* Hai cấu hình chạy cùng phiên bản và cùng đầu vào, với LLM giả lập. Trong 5 đoạn bổ sung có 2 đích gắn nhãn và 3 đoạn lân cận chưa được đánh giá mức liên quan. Giới hạn theo byte của prompt không quy đổi thành token hoặc chi phí mô hình.

[Báo cáo kiểm toán, công thức và lệnh tái lập](evaluation-evidence-audit.md)
