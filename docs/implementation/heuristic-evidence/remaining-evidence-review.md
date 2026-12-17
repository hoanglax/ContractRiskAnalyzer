# E3 — Rà soát bằng chứng cho 14 heuristic còn lại

Ngày đối chiếu 28/11/2026. Phạm vi là các ID có trong `heuristic_reviews` nhưng chưa có ánh xạ ở cuối E2. Đã giữ nguyên 13 ánh xạ E2. Trong bảng và các mục dưới đây, hậu tố `-01` là mệnh đề biên tập, `-02` là câu hỏi pháp lý. Nguồn hỗ trợ một phần mệnh đề biên tập có thể giúp thiết kế checklist. Việc đó chưa xác nhận hiệu quả của checklist hay kết luận áp dụng pháp luật. [Registry](../../../data/heuristic_evidence/registry.json) · [Phương pháp E1](methodology.md) · [Nghiên cứu E2](deposit-evidence-review.md)

| Chỉ số | E3 | Toàn registry sau E3 |
| --- | ---: | ---: |
| Heuristic có ánh xạ | 14/14 | 18/18 |
| Claim có ít nhất một ánh xạ đã đối chiếu | 28/28 | 36/36 |
| Claim có hỗ trợ trong phạm vi ghi chú | 14 | 18 |
| Claim chỉ có ngữ cảnh | 14 | 18 |
| Claim có mâu thuẫn đã xác minh | 0 | 0 |
| Claim chưa có ánh xạ đã xác minh | 0 | 0 |
| Claim vẫn chờ kết luận chuyên gia | 28 | 36 |
| Ánh xạ | 42 mới | 55 |
| Nguồn đã đối chiếu và dùng trong ánh xạ | 8 | 10 nguồn đã đối chiếu, trong đó 9 nguồn có ánh xạ |

E3 dùng ba văn bản luật và hai bản án đã kiểm tra ở E2, bổ sung hai bản án và một trả lời chính thức của cơ quan thuế. Trong 42 ánh xạ mới, 16 hỗ trợ một phần hoặc trực tiếp mệnh đề biên tập và 26 cung cấp ngữ cảnh. Không phát hiện nguồn bác trực tiếp claim đã đăng ký. Một dẫn chiếu sai chủ đề trong taxonomy được báo riêng. [Báo cáo độ bao phủ](coverage-report.md)

## Phạm vi và phiên bản của nguồn

| Nguồn | Phạm vi đã đọc và giới hạn áp dụng |
| --- | --- |
| Bộ luật Dân sự 91/2015/QH13, Quốc hội | Công báo ngày 28/12/2015, hiệu lực 01/01/2017 theo Điều 689. Dùng quy định chung về đại diện, sở hữu chung, nghĩa vụ và thuê tài sản. Xét Điều 688 khi giao dịch qua thời kỳ chuyển tiếp. [Phần 1](https://vbpl.vn/FileData/TW/Lists/vbpq/Attachments/95942/VanBanGoc_91.2015.QH13.P1.pdf) · [Phần 2](https://vbpl.vn/FileData/TW/Lists/vbpq/Attachments/95942/VanBanGoc_91.2015.QH13.P2.pdf) |
| Luật Nhà ở 27/2023/QH15, Quốc hội | Công báo ngày 08/01/2024. Điều 2 Luật 43/2024/QH15 chuyển mốc hiệu lực sang 01/08/2024. E3 đọc bản hợp nhất 132/VBHN-VPQH ngày 29/08/2025 và sử dụng theo phạm vi Điều 1, kể cả ngoại lệ đối với một số giao dịch nhà ở thương mại. Cần rà Điều 198 và lịch sử sau bản hợp nhất nếu áp dụng vào hồ sơ. [Bản hợp nhất](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/132-vbhn-vpqh.pdf) · [Luật sửa mốc hiệu lực](https://vbpl.vn/FileData/TW/Lists/vbpq/Attachments/170509/VanBanGoc_2024_987%20%2B%20988_43-2024-QH15..pdf) |
| Luật Kinh doanh bất động sản 29/2023/QH15, Quốc hội | Công báo ngày 08/01/2024. Hiệu lực 01/08/2024 theo Điều 3 Luật 43/2024/QH15. Dùng bản Công báo để kiểm tra chủ đề các điều được taxonomy dẫn. Cần xác định giao dịch có thuộc phạm vi kinh doanh bất động sản. [Bản Công báo](https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/01/luat29.pdf) |
| Hỏi đáp số 166039, Thuế tỉnh Đồng Tháp | Đã đọc phần Trả lời mục 1–3 trên cổng Bộ Tài chính. Phạm vi là tổ chức thuê đất của cá nhân có thỏa thuận nộp thay trong năm 2026. Mã 166039 là ID hỏi đáp, nguồn không có ngày hiệu lực riêng. Ngày công bố chưa xác nhận. [Hỏi đáp](https://isa.mof.gov.vn/hoidapcstc/home/cthoidap/166039) |

Với Luật Quản lý thuế 108/2025/QH15 và NĐ 68/2026, 141/2026, đã mở trang Công báo và xác nhận siêu dữ liệu. Mốc hiệu lực chung trên trang là 01/07/2026, 05/03/2026 và 01/01/2026 tương ứng. NĐ 68 đăng Công báo ngày 19/03/2026. Các lượt tải bản Công báo trả lỗi 502 hoặc hết thời gian, còn PDF trên Cổng Chính phủ và bản hợp nhất 25/2026/VBHN-NĐ-BTC không có lớp văn bản đọc được trong phiên này. Registry giữ ba nguồn ở `pending`. Cần đọc Điều 37 và điều thi hành của Luật 108, khoản 3 Điều 8 NĐ 68 trong bản áp dụng, thay đổi theo NĐ 141 và văn bản hướng dẫn theo thời kỳ trước khi kết luận về hồ sơ hoặc hóa đơn. [Luật 108](https://congbao.chinhphu.vn/van-ban/luat-so-108-2025-qh15-468670/61635.htm) · [NĐ 68](https://congbao.chinhphu.vn/van-ban/nghi-dinh-so-68-2026-nd-cp-469047.htm) · [NĐ 141](https://congbao.chinhphu.vn/van-ban/nghi-dinh-so-141-2026-nd-cp-469455/64634.htm) · [Bản hợp nhất](https://vanban.chinhphu.vn/?classid=0&docid=219194&pageid=27160)

## Bản án được dùng

Ngày dưới đây là ngày tuyên ghi trên bản án. Ngày công bố trên cổng chưa xác nhận. Các bản án đều có yếu tố kinh doanh, trong đó một vụ về ki-ốt. Chúng giúp kiểm tra cách Tòa đánh giá chứng cứ trong từng hồ sơ. Việc áp dụng cho thuê nhà riêng để ở cần xác định lại chủ thể, mục đích, luật áp dụng và thời kỳ.

| Bản án và tình trạng | Tình tiết | Nhận định của Tòa | Kết quả đã đọc |
| --- | --- | --- | --- |
| 12/2022/DS-ST, TAND thành phố Bắc Giang, 20/04/2022. Sơ thẩm, chưa xác minh hiệu lực hoặc kháng cáo. | Có tranh chấp về đòi lại nhà kinh doanh, tiền điện, sửa chữa và việc bên thứ ba sử dụng nhà. | Nhận định [2] xem thời điểm nhắn tin đòi nhà và phân biệt hợp đồng hợp tác với chứng cứ bị viện dẫn để cho rằng có cho thuê lại. | Quyết định mục 1–2 tuyên chấm dứt và ghi riêng các khoản phải trả của hai phía. Mục 7 ghi quyền kháng cáo. [PDF](https://congbobanan.toaan.gov.vn/3ta940650t1cvn/) |
| 657/2024/DS-PT, TAND cấp cao tại TP.HCM, 20/08/2024. Hiệu lực từ ngày tuyên. | Thuê nhà kinh doanh. Tranh chấp cách hiểu giá, quyền nộp thuế thay và chi phí sửa chữa. | Nhận định [2.1]–[2.3] xét chứng từ và trao đổi về giá, phân biệt quyền nộp thay với nghĩa vụ chịu thuế trong vụ án. Nhận định [3] xét mục đích sửa, thông báo và thỏa thuận chi phí. | Nhận định [4]–[5] và phần Quyết định giữ án sơ thẩm, gồm tiền thuê và lãi, bác yêu cầu hoàn tiền thuế và bác phản tố sửa chữa. [PDF](https://congbobanan.toaan.gov.vn/5ta1658024t1cvn/DS__BAPTpha%CC%81t_ha%CC%80nh__Pha%CC%A3m_Thi%CC%A3_T__Co%CC%82ng_ty_D__ma%CC%83_hoa%CC%81.pdf) |
| 49/2021/DS-PT, TAND thành phố Đà Nẵng, 16/09/2021. Hiệu lực từ ngày tuyên. | Nhà dùng kinh doanh và cho thuê lại. Có mốc giao chìa khóa, tranh chấp tiền thuê và yêu cầu sửa phần thấm dột. | Nhận định [5]–[7] xét trình tự trả nhà. Nhận định [9] xét hiện trạng ban đầu, các việc đã sửa và chứng cứ về lỗi gây thấm. | Quyết định mục 1–3 xác định tiền thuê, ngày chấm dứt, bác phần yêu cầu tiếp tục sửa và buộc trả cọc sửa chữa. [PDF](https://congbobanan.toaan.gov.vn/3ta798171t1cvn/) |
| 302/2023/DS-PT, TAND tỉnh Bình Dương, 31/07/2023. Hiệu lực từ ngày tuyên. | Phần Nội dung vụ án ghi bổ sung điều kiện sang lại ki-ốt, hoàn cọc và việc bên thuê đồng ý trừ phí kỳ cuối. | Nhận định [2] xem tính tự nguyện và hợp pháp của thỏa thuận đạt ở giai đoạn phúc thẩm. | Quyết định mục 1 sửa án sơ thẩm để công nhận thỏa thuận. Phán quyết này chưa xác định cách xử lý từng dòng phí hoặc ưu tiên phụ lục trong tranh chấp khác. [PDF](https://congbobanan.toaan.gov.vn/3ta1258476t1cvn/) |

## 1. `termination_notice_clock` — Mốc báo trước và khắc phục

**Nguồn và ánh xạ.** BLDS Điều 428 khoản 2–3 hỗ trợ trực tiếp `-01` về sự kiện nhận thông báo. Luật Nhà ở Điều 172 khoản 2–4 cung cấp ngữ cảnh cho `-02`. Điểm e khoản 2 nói tới lập biên bản lần thứ ba trong hoàn cảnh cụ thể về trật tự và vệ sinh. Bản án 12/2022 cho thấy thời điểm tin nhắn và chứng cứ về căn cứ chấm dứt có thể được xem cùng nhau.

**Giới hạn và câu hỏi mở.** Kiểm tra căn cứ, bên khởi xướng, ngày gửi, ngày nhận, thời hạn báo trước và hạn khắc phục theo từng điều. Cần chuyên gia xác định hiệu lực của kênh gửi và cách phối hợp Điều 428 với Điều 172. Dẫn chiếu của A-PEN-06 chưa xác lập quy trình biên bản cho mọi vi phạm.

## 2. `renewal_vs_exit` — Gia hạn và rời trước hạn

**Nguồn và ánh xạ.** Điều 170 khoản 1, Điều 171 khoản 2 và Điều 172 khoản 4 Luật Nhà ở hỗ trợ `-01` về việc tách hết kỳ, thỏa thuận kết thúc và đơn phương chấm dứt. Điều 401, 404, 474 BLDS cung cấp ngữ cảnh cho `-02`.

**Giới hạn và câu hỏi mở.** So ngày hết kỳ, điều tự gia hạn, thời điểm thông báo và chứng từ trả tiền sau kỳ. Thời hạn 90 ngày tại điểm a khoản 2 Điều 171 có phạm vi riêng cho hợp đồng chưa xác định thời hạn. Chưa có phán quyết phù hợp trong tập đã kiểm tra về tự gia hạn khi người thuê nhà riêng tiếp tục ở và trả tiền.

## 3. `lessor_identity` — Chủ thể cho thuê và phạm vi đại diện

**Nguồn và ánh xạ.** Điều 141 khoản 1 và 4 BLDS hỗ trợ `-01` về xác định và thông báo phạm vi đại diện. Điều 142–143 cung cấp ngữ cảnh cho `-02` về thiếu quyền, vượt quyền và ngoại lệ. Điều 160 khoản 2 điểm d, khoản 3, Điều 161 và 163 Luật Nhà ở bổ sung điều kiện và dữ kiện nhận diện. Bản án 12/2022 cung cấp ngữ cảnh về việc đối chiếu người đứng tên giấy chứng nhận với người ký.

**Giới hạn và câu hỏi mở.** Ghép căn nhà, người ký, người nhận tiền, giấy tờ và hành vi công nhận sau giao dịch. Xác định riêng quyền ký và quyền nhận tiền. Điều 14 Luật Kinh doanh bất động sản mà B-AUT-05 dẫn có phạm vi tài sản đưa vào kinh doanh. Cần kiểm tra ngoại lệ giấy chứng nhận của Điều 160 trước khi yêu cầu loại giấy tờ cụ thể. Chưa có bản án phù hợp về người nhận tiền vượt phạm vi ủy quyền trong thuê nhà riêng.

## 4. `co_owner_consent` — Sự đồng ý của đồng chủ sở hữu

**Nguồn và ánh xạ.** BLDS Điều 141, 213, 216–217 hỗ trợ `-01` về phạm vi quản lý, sử dụng và đại diện. Điều 212–213, 216–218 cung cấp ngữ cảnh cho `-02`. Điều 11 Luật Nhà ở được taxonomy dẫn cho A/B-AUT-02 nói về nghĩa vụ của chủ sở hữu, với phạm vi khác câu hỏi về sự đồng ý. Bản án 12/2022 minh họa vụ cả hai người cùng ký dù giấy chứng nhận đứng tên một người.

**Giới hạn và câu hỏi mở.** Xác định sở hữu theo phần, hợp nhất, hộ gia đình hay vợ chồng và tách quyền sử dụng khỏi định đoạt. So phạm vi văn bản đồng ý với việc cho thuê toàn bộ hoặc một phần. Còn thiếu án phù hợp về việc đồng chủ chỉ cho phép quản lý hoặc thu tiền.

## 5. `sublease_scope` — Phạm vi cho thuê lại

**Nguồn và ánh xạ.** Điều 170 khoản 4, Điều 172 khoản 2 điểm đ Luật Nhà ở hỗ trợ `-01` về sự đồng ý. Điều 475 và 422 BLDS cung cấp ngữ cảnh cho `-02`. Bản án 12/2022 cho thấy Tòa xem bản chất hợp tác và chất lượng chứng cứ trước khi xác định có cho thuê lại.

**Giới hạn và câu hỏi mở.** So căn, mục đích, thời hạn và nội dung chấp thuận giữa hai hợp đồng. Điều 117, 141 và 142 BLDS trong A/B-AUT-01 liên quan năng lực và đại diện. Điều 475 và Điều 170 khoản 4 sát hơn cho tình huống cho thuê lại. Cần chuyên gia kiểm tra quyền bên thứ ba khi hợp đồng thuê gốc chấm dứt.

## 6. `wear_baseline` — Hao mòn và hiện trạng ban đầu

**Nguồn và ánh xạ.** Điều 476 khoản 1, 479 khoản 1 và 482 khoản 1 BLDS hỗ trợ `-01` về việc đối chiếu hiện trạng cùng hạng mục. Bản án 49/2021 Nhận định [9] hỗ trợ ở góc độ chứng cứ. Điều 479 và 482 cung cấp ngữ cảnh cho `-02`.

**Giới hạn và câu hỏi mở.** Đối chiếu bàn giao đầu kỳ, ảnh, tuổi sử dụng, nguyên nhân và hóa đơn theo từng món. Kiểm tra cách chứng minh hao mòn và mức thiệt hại trước khi quy chi phí thay mới. Bản án xử lý chứng cứ của riêng vụ thấm dột.

## 7. `repair_reimbursement` — Tự sửa và hoàn chi phí

**Nguồn và ánh xạ.** Điều 477 khoản 3 và 479 khoản 2 BLDS trực tiếp hỗ trợ `-01` về việc tách tự sửa do không được xử lý kịp khỏi tu sửa làm tăng giá trị có đồng ý. Bản án 657/2024 Nhận định [3] hỗ trợ theo chứng cứ. Điều 132 khoản 1 và 4 Luật Nhà ở cung cấp ngữ cảnh cho `-02`.

**Giới hạn và câu hỏi mở.** Kiểm tra nguyên nhân, bên thực hiện, văn bản báo trước, mức độ, kinh phí, đơn giá và chứng từ. Ngoại lệ khẩn cấp ở khoản 1 điều chỉnh bên cho thuê thực hiện. Cần xác định quan hệ giữa quy định tự sửa chung và thủ tục bảo trì nhà ở ở khoản 4 cho từng sự cố.

## 8. `repair_disruption` — Mất công năng và tiền thuê

**Nguồn và ánh xạ.** Điều 132 khoản 3 Luật Nhà ở trực tiếp hỗ trợ `-01` trong tình huống phải chuyển chỗ ở, có quy định về bố trí tạm và tiền thuê đã trả trước. Điều 477 khoản 1–2 BLDS cung cấp ngữ cảnh cho `-02` về suy giảm giá trị sử dụng, giảm giá thuê và căn cứ chấm dứt.

**Giới hạn và câu hỏi mở.** So khu vực, ngày thi công thực tế, khả năng sử dụng, lý do phải di chuyển và chứng từ trả trước. Chưa xác minh công thức giảm tiền thuê khi mất công năng một phần hoặc bản án cùng hoàn cảnh trong thuê nhà riêng. Nếu viện dẫn chấm dứt do hư hỏng nặng, kiểm tra Điều 172 khoản 3 điểm a.

## 9. `rent_increase` — Tăng giá và kỳ hiệu lực

**Nguồn và ánh xạ.** Điều 132 khoản 2, Điều 170 khoản 1–2 và Điều 172 khoản 3 điểm b Luật Nhà ở hỗ trợ `-01` và cung cấp ngữ cảnh cho `-02`. Khoản 2 Điều 170 đề cập sự đồng ý cải tạo, thời hạn còn lại và việc thỏa thuận giá mới.

**Giới hạn và câu hỏi mở.** Tách tăng theo lịch, tăng giữa kỳ, giá thời kỳ gia hạn và giá sau cải tạo. Kiểm tra đồng ý, mốc thông báo, kỳ hiệu lực và căn nhà. A/B-DEP-05 dẫn Điều 68 và 72 Luật Kinh doanh bất động sản, lần lượt về dịch vụ tư vấn/quản lý và hạ tầng thông tin. Điều 47 khoản 1 liên quan giá trong phạm vi luật đó. Chưa có án phù hợp về tăng giá giữa kỳ của hợp đồng thuê nhà riêng. Cần chuyên gia giải thích cách áp dụng đồng thời Điều 132 và 170.

## 10. `utility_service_fees` — Phí dịch vụ và tiền điện nước

**Nguồn và ánh xạ.** Điều 151 Luật Nhà ở hỗ trợ trực tiếp `-01` về việc phân biệt giá quản lý vận hành chung cư với các phí riêng. Điều 398 và 481 BLDS là ngữ cảnh cho `-02`. Bản án 12/2022 và 302/2023 minh họa xử lý khoản phí theo hồ sơ, với vai trò ngữ cảnh.

**Giới hạn và câu hỏi mở.** So điều giá trọn gói, bảng phí, công tơ, kỳ tính, số tiền thu và chủ thể cung cấp. Chưa xác minh biểu giá theo loại đồng hồ, địa phương và kỳ hóa đơn. Điều 14 Luật Kinh doanh bất động sản trong B-DEP-08 nói về điều kiện kinh doanh tài sản, thiếu căn cứ trực tiếp về mức phí.

## 11. `tax_incidence` — Giá đã gồm thuế và quyền nộp thay

**Nguồn và ánh xạ.** Bản án 657/2024 Nhận định [2.1]–[2.3] hỗ trợ `-01` về việc tách điều khoản giá, quyền nộp thay và nghĩa vụ chịu chi phí trong vụ án. Trả lời 166039 mục 1–3 cung cấp ngữ cảnh cho `-02` về thỏa thuận khai thay và kỳ thanh toán trong một trường hợp năm 2026.

**Giới hạn và câu hỏi mở.** Tách giá đã gồm hay chưa gồm thuế, chủ thể chịu chi phí theo hợp đồng, chủ thể có nghĩa vụ theo luật và trách nhiệm phối hợp hồ sơ. Vụ 657 áp dụng chế độ thuế trước 2026. Điều 37 Luật 108 trong B-TAX-03 còn chờ đọc nguyên văn và đối chiếu cùng NĐ 68, NĐ 141, thời kỳ chuyển tiếp và quy định hóa đơn. Chưa kết luận về nghĩa vụ cụ thể của người thuê nhà là cá nhân.

## 12. `overlapping_remedies` — Chế tài cùng sự kiện

**Nguồn và ánh xạ.** Điều 328, 378–379 và 418 khoản 3 BLDS hỗ trợ `-01` về phân loại cọc, bù trừ, phạt và bồi thường theo điều kiện riêng. Điều 357, 418 và 482 khoản 4 cung cấp ngữ cảnh cho `-02`. Bản án 12/2022 minh họa cách ghi từng khoản, gồm cả lãi thi hành án.

**Giới hạn và câu hỏi mở.** Ghép căn cứ và công thức với cùng sự kiện, thời kỳ, thiệt hại, số đã trả và khoản ghi có. Chưa có án trong tập này xác nhận cùng một hành vi chịu đồng thời mọi loại chế tài trong claim. Cần thẩm định thỏa thuận cộng dồn và tách lãi do chậm thực hiện nghĩa vụ với lãi thi hành án.

## 13. `return_milestones` — Mốc trả nhà và chậm bàn giao

**Nguồn và ánh xạ.** Điều 482 khoản 1 và 4 BLDS hỗ trợ `-01` về thời điểm, hiện trạng trả và hệ quả chậm trả. Bản án 49/2021 Nhận định [1], [5]–[7] và Quyết định mục 1, 3.1 cung cấp ngữ cảnh cho `-02`. Điều 355 khoản 1 và Điều 359 BLDS bổ sung quy định chung về chậm tiếp nhận.

**Giới hạn và câu hỏi mở.** Đối chiếu ngày dọn đi, trả chìa, bàn giao thực tế, ngày ký, kỳ tiền thuê và điều cọc. B-PEN-05 dẫn Điều 418 về cơ chế phạt chung. Khoản 4 Điều 482 sát hơn với chậm trả tài sản thuê. Chưa xác minh trường hợp người nhận vắng mặt hoặc từ chối nhận.

## 14. `annex_conflict` — Mâu thuẫn giữa phụ lục và hợp đồng

**Nguồn và ánh xạ.** Điều 403–404 BLDS hỗ trợ trực tiếp `-01` về đối chiếu nội dung, ý chí và việc chấp nhận sửa điều khoản. Điều 401, 403 và 421 cung cấp ngữ cảnh cho `-02`. Bản án 302/2023 minh họa sự xuất hiện của điều khoản bổ sung và kết quả hòa giải, chỉ dùng làm ngữ cảnh.

**Giới hạn và câu hỏi mở.** Ghép cùng trường, kỳ áp dụng, căn nhà và chữ ký trước khi so phiên bản. Dẫn chiếu cọc, giá hoặc thời hạn trong taxonomy giúp tìm chủ đề. Điều 403 mới trực tiếp điều chỉnh quan hệ hợp đồng và phụ lục. Chưa có bản án phù hợp về một phụ lục thuê nhà riêng và bảng thanh toán xung đột được Tòa phân xử nội dung.

## Cần xác minh tiếp

Đọc lịch sử sửa đổi và chuyển tiếp theo ngày giao dịch, đặc biệt bản hợp nhất Luật Nhà ở sau 29/08/2025 nếu có. Các trang lịch sử VBPL của ba luật đã gặp lỗi ở E2. Với thuế, mở bản quét có thể đọc được hoặc bản Công báo có lớp văn bản, rồi đối chiếu điều khoản cụ thể. Tiếp tục tìm các bản án về hợp đồng thuê chỉ để ở cho những tình huống được đánh dấu chưa có án phù hợp. [Cơ sở dữ liệu VBPL](https://vbpl.vn/) · [Công báo](https://congbao.chinhphu.vn/) · [Cổng công bố bản án](https://congbobanan.toaan.gov.vn/)
