# Dàn ý trình bày — Nghiệm thu kỹ thuật bộ nhớ

## 1. Bài toán ban đầu

- Một điều khoản có thể dẫn đến điều khác ở xa. Chỉ nhìn đoạn đang xét dễ bỏ sót mốc hoàn cọc, điều kiện chấm dứt hoặc phần bổ sung.
- Giải thích cần gắn với trích đoạn có tọa độ và căn cứ được phép dùng. Checklist nghiệp vụ cần dữ liệu có phiên bản và dấu vết rà soát.

## 2. Ba hướng nâng cấp

1. **Short-term Memory cho từng lượt phân tích.** Lập chỉ mục điều khoản theo văn bản và lượt chạy, truy dẫn chiếu tường minh, ưu tiên bằng chứng đã xác minh trong giới hạn byte.
2. **Long-term Memory theo miền thuê nhà.** Xây KB và registry bằng chứng, chọn checklist theo trigger, ngữ cảnh và taxonomy. Giữ 18 heuristic ở trạng thái draft và giữ selective v2 như ứng viên thử nghiệm.
3. **Tích hợp Explanation có kiểm soát và đánh giá tái lập.** Đóng gói bằng chứng, kiểm soát phạm vi trích dẫn, kiểm tra ngân sách và fallback. Dùng Studio để ghi nhận đánh giá độc lập trước khi xem gợi ý AI.

## 3. Cho xem kết quả

- Demo offline `distant-01`. Gói giữ đoạn bằng chứng bắt buộc và truy được điều khoản xa `clause-152-201`. Runtime Short-term là tùy chọn và có trace riêng.
- **P3/P3.1 trên 29 tình huống tổng hợp.** Recall@3 tăng từ 77,27% lên 86,36%. Giữ đoạn bắt buộc trong 27/27 gói được tạo. Hai ca dừng do ngân sách, một ca mất ngữ cảnh bổ sung.
- **E4.3 trên 126 ca phát triển.** Ở K=3, baseline precision/recall 69,05%/69,84%, 20 FP và 23 FN. Selective v2 đạt 70,63%/71,43%, 20 FP và 21 FN. Quy ước chấm và đầu vào khác E6.
- **E6 tạm thời trên 38/50 ứng viên.** Baseline và selective v2 cùng P@3 0,88%, R@3 5,26%, 0 FP và 19 FN. Chỉ taxonomy có P@3 17,54%, R@3 100%, 30 FP và 0 FN. Đây là mã giả định, chưa phải đầu ra Detection.
- **E6.1.** 19 nhãn bị bỏ sót ở 18 ca đều dừng trước xếp hạng. 15 nhãn không khớp nhóm trigger nào, 4 nhãn thiếu nhóm thứ hai. Bỏ veto không cứu được ca nào. GV1-003 là ví dụ trình bày.
- **Kiểm tra E7.** Bộ backend có 164 test đạt, một test bỏ qua do thiếu fixture. Studio có 9 test đạt. E4.3, E6 và E6.1 tái lập. Lần chạy với cờ môi trường kế thừa gặp sai khác cảnh báo trong replay Explanation cũ. [Biên bản và lệnh kiểm tra](final-technical-acceptance.md)

## 4. Giới hạn và việc còn lại

- Ca tổng hợp và nhãn AI có nguy cơ trùng mẫu với tập phát triển. Chưa đo độc lập trên hợp đồng đại diện, mã Detection thực hoặc chất lượng mô hình trực tiếp.
- Rà độc lập 50 ca, đối chiếu bất đồng và kiểm tra trùng ý trước khi chốt benchmark. Chuyên gia pháp lý xác minh nguồn, thời điểm áp dụng và ánh xạ taxonomy.
- **TECHNICALLY ACCEPTED** cho bàn giao nghiên cứu. Giữ KB v1 và retriever hiện hành. Selective v2 là **EXPERIMENTAL CANDIDATE**, Golden v1 là **PENDING HUMAN REVIEW**, các mệnh đề pháp lý là **PENDING LEGAL REVIEW**, và kích hoạt draft là **NOT PRODUCTION APPROVED**.
