# Gói rà soát chuyên gia cho 18 heuristic hợp đồng thuê nhà ở

Rà soát sơ bộ do AI soạn cho bộ dữ liệu phiên bản `1.0.0` và bộ truy xuất v2. Tất cả heuristic và ví dụ nguồn đang ở trạng thái dự thảo. Các nhãn đề xuất chỉ phục vụ rà soát. `approve_candidate` nghĩa là có thể đưa vào vòng thẩm định, `revise` nghĩa là cần sửa và thử lại, `defer` nghĩa là cần bổ sung căn cứ để quyết định, còn `reject` nghĩa là đề xuất loại khỏi phạm vi sử dụng.

Mỗi nhóm kích hoạt gốc chấp nhận một trong các cụm được liệt kê. Đường khớp từ khóa cần đủ các nhóm. V2 bổ sung biến thể, điều kiện và một số cách nối bằng chứng giữa đoạn. Cụm loại trừ có thể loại cả đoạn chứa nó. Ví dụ dương và âm dưới đây là tình huống tổng hợp để người rà soát kiểm tra tính phù hợp của checklist. Chúng mô tả kết quả mong đợi và có thể phơi bày lỗi truy xuất.

Trong [CSV rà soát](human-review-v1.csv), bốn cột đánh giá và cột pháp lý để trống cho người rà soát điền `yes`, `no`, `uncertain` hoặc `not_applicable` nếu phù hợp. Ghi quyết định và lý do vào hai cột cuối, kèm phiên bản và tình huống đã kiểm tra. Trước khi chốt, thử thêm cách diễn đạt tương đương và đặt điều kiện loại trừ trong cùng đoạn rồi tách sang đoạn khác.

Nguồn đối chiếu gồm [heuristic gốc](../../../data/heuristics/vn_residential_rental.json), [taxonomy](../../../data/taxonomy/taxonomy.json), [mẫu phiếu gốc](review-sheet.csv), [hướng dẫn người rà soát](reviewer-guide.md), [báo cáo hiện có](heuristic-review.md), [các vấn đề ưu tiên](prioritized-issues.md) và [quy tắc v2](../../../backend/application/modules/heuristic_memory/rental_matching.py).

## 01. `deposit_identity` — Phân biệt tiền cọc với tiền thuê trả trước

- **Mục đích.** Xác định từng khoản chuyển tiền dùng để giữ chỗ, bảo đảm hay thanh toán tiền thuê.
- **Taxonomy.** `B-DEP-08` — Tiền thuê/phương thức thanh toán không được xác định rõ (Không rõ giá thuê, kỳ hạn hoặc phương thức thanh toán) / `B-DEP-04` — Không có cơ chế rõ ràng để hoàn trả tiền cọc (Không xác định rõ thời điểm/điều kiện hoàn cọc).
- **Kích hoạt.** (`đặt cọc` / `tiền cọc` / `tiền giữ chỗ`) và (`trả trước` / `ứng trước` / `cấn trừ`). Hai nhóm hợp lý để tìm giao điểm giữa cọc và trả trước. V2 có thể nối đoạn bằng dấu hiệu giữ chỗ, nên cần xác nhận hai cụm nói về cùng khoản tiền.
- **Loại trừ.** Cụm loại trừ gốc gồm `không có khoản đặt cọc`.. V2 còn chặn cửa sổ có ngôn ngữ chế tài hoặc quyết toán. Có thể bỏ sót khoản giữ chỗ được chuyển thành cọc trong cùng đoạn.
- **Bằng chứng và đối chiếu.** Ghép biên nhận, điều khoản ký hợp đồng và bảng tiền thuê kỳ đầu theo số tiền, ngày, người nhận và mục đích.
- **Ví dụ dương.** Biên nhận ghi 5 triệu giữ chỗ. Lịch thanh toán ghi cấn khoản này vào tháng đầu, còn điều tiền cọc ghi cùng khoản là tiền bảo đảm.
- **Ví dụ âm.** Biên nhận tách rõ cọc 5 triệu và tiền thuê trả trước 8 triệu, mỗi khoản có lịch xử lý riêng.
- **Sai số.** Dương giả khi gộp hai khoản khác nhau. Âm giả khi biên nhận dùng từ «tiền thiện chí» hoặc nằm trong phụ lục xa.
- **Pháp lý cần kiểm chứng.** Bản chất và điều kiện hoàn lại của khoản giữ chỗ hoặc khoản đã chuyển đổi.
- **Đề xuất sơ bộ.** `revise`. Chỉ dùng B-DEP-08 khi giá, kỳ hạn hoặc phương thức thanh toán thực sự chưa rõ và B-DEP-04 khi cơ chế hoàn cọc chưa rõ. Thêm kiểm tra định danh giao dịch.

## 02. `deposit_refund_clock` — Xác định mốc bắt đầu tính hạn hoàn cọc

- **Mục đích.** Tìm sự kiện bắt đầu tính hạn và điều kiện có thể làm chậm hoàn cọc.
- **Taxonomy.** `B-DEP-04` — Không có cơ chế rõ ràng để hoàn trả tiền cọc (Không xác định rõ thời điểm/điều kiện hoàn cọc) / `A-DEP-04` — Không hoàn trả cọc khi nghĩa vụ hoàn trả đã phát sinh (Nghĩa vụ bảo đảm đã hoàn thành nhưng vẫn giữ cọc).
- **Kích hoạt.** (`hoàn cọc` / `hoàn trả tiền cọc` / `trả lại tiền cọc`). Hợp lý để tìm điều khoản hoàn cọc. V2 còn tìm hành động trả tiền, khoản bảo đảm và dấu hiệu thời gian. Cần gắn thời hạn với đúng khoản.
- **Loại trừ.** Cụm loại trừ gốc gồm `cọc giữ chỗ mua nhà`.. Có thể bỏ sót hoàn cọc thuê khi đoạn cũng mô tả cọc mua nhà.
- **Bằng chứng và đối chiếu.** So lịch hoàn tiền với ngày bàn giao chìa khóa, người ký biên bản và kỳ chốt điện nước. Tách số dư đang tranh chấp nếu hợp đồng có quy định.
- **Ví dụ dương.** «Hoàn cọc trong 10 ngày kể từ khi ký biên bản trả nhà». Điều trả nhà bỏ trống thời hạn bên cho thuê ký.
- **Ví dụ âm.** «Hoàn cọc giữ chỗ mua nhà trong 10 ngày» trong thỏa thuận mua bán riêng.
- **Sai số.** Dương giả nếu hạn 10 ngày thuộc khoản khác. Âm giả với «gửi lại phần bảo chứng» như nhóm diễn đạt cần thử ở HO-13.
- **Pháp lý cần kiểm chứng.** Thời điểm nghĩa vụ hoàn trả phát sinh và căn cứ trì hoãn hoặc giữ lại một phần cọc.
- **Đề xuất sơ bộ.** `revise`. Bổ sung biến thể đã được người rà soát xác nhận và tách trường hợp cơ chế chưa rõ khỏi trường hợp nghĩa vụ đã phát sinh nhưng chưa hoàn.

## 03. `deposit_deductions` — Kiểm tra các khoản trừ cọc và chứng từ

- **Mục đích.** Lập bảng số tiền cọc, từng khoản bị trừ và phần còn lại để phát hiện khoản thiếu căn cứ trong hồ sơ.
- **Taxonomy.** `B-DEP-02` — Nguy cơ mất/khấu trừ tiền cọc không có căn cứ (Cho phép bên A giũ/trừ cọc quá rộng) / `A-DEP-02` — Giữ/Khấu trừ tiền cọc không có căn cứ (Cho phép giữ/khấu trừ tiền cọc trong những trường hợp không có căn cứ).
- **Kích hoạt.** (`khấu trừ tiền cọc` / `trừ vào cọc` / `cấn trừ tiền cọc`). Phù hợp với khấu trừ trực tiếp. V2 bổ sung cách gọi khoản bảo đảm trong một đoạn. Cụm cấn trừ cần được hiểu theo mục đích của khoản tiền.
- **Loại trừ.** Danh sách loại trừ gốc rỗng.. Nếu bổ sung bộ lọc cấn tiền thuê, cần giữ trường hợp quyết toán vừa cấn tiền thuê vừa trừ tiền sửa.
- **Bằng chứng và đối chiếu.** Ghép bảng quyết toán, hóa đơn, điều bảo trì và công nợ theo khoản, kỳ và tài sản. Kiểm tra số dư bằng phép tính độc lập.
- **Ví dụ dương.** «Khấu trừ tiền cọc 2 triệu để sửa cửa» nhưng bảng quyết toán bỏ trống tình trạng cửa và căn cứ tính tiền.
- **Ví dụ âm.** Tiền giữ chỗ được cấn toàn bộ vào tiền thuê tháng đầu theo biên nhận và bảng thanh toán, khoản bảo đảm được quản lý riêng.
- **Sai số.** Dương giả với cấn thanh toán đã thỏa thuận hoặc khoản bảo đảm khác. Âm giả với câu «chỉ gửi phần dư sau khi tính lại chi phí» nằm ngoài điều cọc.
- **Pháp lý cần kiểm chứng.** Căn cứ giữ tiền và chứng từ cần thiết khi tranh chấp từng loại chi phí.
- **Đề xuất sơ bộ.** `approve_candidate`. Yêu cầu người rà soát xác nhận cặp mã A/B và thử đối chứng giữa tiền giữ chỗ, cọc và khoản bù trừ khi trả nhà.

## 04. `deposit_forfeiture` — Phân biệt mất cọc do vi phạm với kết thúc theo thỏa thuận

- **Mục đích.** Xác định hành vi và chủ thể dẫn đến mất cọc, kể cả khi điều khoản khác cho phép kết thúc sớm.
- **Taxonomy.** `B-DEP-03` — Điều kiện mất cọc không phù hợp với trường hợp vi phạm (Mất cọc dù chưa đủ căn cứ phát sinh hậu quả) / `A-DEP-03` — Xử lý tiền cọc không phù hợp khi bên thuê vi phạm (Tự động giữ toàn bộ cọc cho mọi trường hợp bên B vi phạm).
- **Kích hoạt.** (`mất cọc` / `tịch thu tiền cọc` / `không hoàn cọc`). V2 bổ sung dạng giữ toàn bộ hoặc từ chối hoàn. Hợp lý để phát hiện hậu quả, cần nối với sự kiện gây ra hậu quả.
- **Loại trừ.** Danh sách loại trừ gốc rỗng.. V2 lọc đoạn đề cập thẻ xe, chỗ đỗ xe hoặc cọc mua. Đoạn gộp cọc xe và cọc thuê có thể làm mất cả hai tín hiệu.
- **Bằng chứng và đối chiếu.** So điều mất cọc với quyền rời sớm, chấm dứt đồng thuận, thu hồi nhà, báo trước và khắc phục. Xác định ai khởi xướng.
- **Ví dụ dương.** Một điều cho bên thuê rời sớm nếu báo trước 30 ngày. Điều khác ghi «mất cọc khi rời trước hạn» mà bỏ trống ngoại lệ.
- **Ví dụ âm.** Chỉ khoản cọc thẻ xe bị giữ nếu thẻ mất, còn cọc thuê xử lý theo điều riêng.
- **Sai số.** Dương giả khi bắt câu phủ định hoặc sự kiện được miễn. Âm giả khi khoản giữ cọc được mô tả bằng cách nói gián tiếp về số dư bằng không.
- **Pháp lý cần kiểm chứng.** Điều kiện xử lý cọc theo từng loại vi phạm và khi các bên đồng thuận kết thúc.
- **Đề xuất sơ bộ.** `revise`. Gắn loại trừ với đối tượng của từng khoản và thử riêng ba trường hợp bên thuê vi phạm, hai bên đồng thuận và bên cho thuê thu hồi.

## 05. `termination_notice_clock` — Tính mốc báo trước và thời hạn khắc phục

- **Mục đích.** Dựng trình tự từ gửi và nhận thông báo đến hết hạn khắc phục và ngày chấm dứt có hiệu lực.
- **Taxonomy.** `B-TRM-01` — Bị chấm dứt hợp đồng/thu hồi nhà trước thời hạn không có căn cứ (Hợp đồng cho phép bên A lấy lại nhà bất cứ lúc nào) / `B-TRM-03` — Quyền đơn phương chấm dứt bị hạn chế (Phủ nhận quyền đơn phương chấm dứt trong trường hợp pháp luật cho phép) / `A-PEN-06` — Thiếu quy trình ghi nhận và thông báo vi phạm (Hợp đồng không nêu cách gửi thông báo, thời điểm nhận thông báo hoặc cách lưu bằng chứng).
- **Kích hoạt.** (`chấm dứt` / `thu hồi nhà`) và (`thông báo` / `báo trước` / `khắc phục`). V2 bổ sung cách nói rời sớm và báo bằng văn bản. Hai nhóm hợp lý, nhưng thông báo phải thuộc cùng sự kiện chấm dứt.
- **Loại trừ.** Cụm loại trừ gốc gồm `chấm dứt hợp đồng môi giới`.. V2 còn lọc một số hợp đồng dịch vụ. Đoạn chung về kết thúc dịch vụ và kết thúc thuê có thể bị bỏ sót.
- **Bằng chứng và đối chiếu.** Đọc điều vi phạm, kênh thông báo, thời điểm nhận, quy ước đếm ngày, hạn khắc phục và ngày trả nhà.
- **Ví dụ dương.** «Chấm dứt sau 10 ngày kể từ thông báo vi phạm», trong khi điều thông báo cho 15 ngày khắc phục kể từ ngày nhận.
- **Ví dụ âm.** Báo trước 10 ngày để chấm dứt hợp đồng môi giới riêng.
- **Sai số.** Dương giả nếu ghép thông báo kiểm tra nhà với thu hồi nhà. Âm giả nếu thủ tục gửi và quyền kết thúc nằm ở các điều riêng.
- **Pháp lý cần kiểm chứng.** Căn cứ chấm dứt, thời hạn bắt buộc và hiệu lực của hình thức gửi hoặc nhận.
- **Đề xuất sơ bộ.** `revise`. Gắn mỗi hạn với chủ thể, sự kiện và kênh gửi. Giới hạn A-PEN-06 vào tình huống thiếu quy trình ghi nhận hoặc thông báo vi phạm.

## 06. `renewal_vs_exit` — Phân biệt không gia hạn với kết thúc trước hạn

- **Mục đích.** Tách hạn báo không gia hạn khi hết kỳ khỏi hạn báo để rời trong kỳ thuê.
- **Taxonomy.** `A-TRM-03` — Thời hạn thuê/điều kiện gia hạn không rõ ràng (Thời gian kết thúc, điều kiện gia hạn hoặc thời điểm yêu cầu trả nhà mâu thuẫn/không xác định rõ ràng) / `B-TRM-04` — Thời hạn thuê/điều kiện gia hạn không rõ ràng (Thời gian kết thúc, điều kiện gia hạn hoặc thời điểm yêu cầu trả nhà mâu thuẫn/không xác định rõ ràng).
- **Kích hoạt.** (`gia hạn` / `tự động gia hạn`) và (`hết hạn` / `báo trước` / `không gia hạn`). V2 thêm cách nói tiếp tục và dùng dấu hiệu hợp đồng thuê hoặc tự gia hạn. Hợp lý nếu xác định đối tượng được kéo dài là kỳ thuê.
- **Loại trừ.** Danh sách loại trừ gốc rỗng.. V2 lọc nhóm thẻ và bảo hành. Điều gia hạn hợp đồng kèm gia hạn thẻ có thể bị loại cùng đoạn.
- **Bằng chứng và đối chiếu.** So ngày hết hạn, cơ chế tiếp tục, hạn báo, giá kỳ mới với phụ lục và điều rời trước hạn.
- **Ví dụ dương.** «Tự động gia hạn nếu không báo trước 30 ngày khi hết hạn», trong khi rời giữa kỳ cần báo 60 ngày.
- **Ví dụ âm.** Thẻ ra vào tự động gia hạn mỗi tháng, thời hạn thuê giữ nguyên.
- **Sai số.** Dương giả khi hợp đồng dịch vụ tự kéo dài. Âm giả với «sang kỳ sau các bên tiếp tục như cũ nếu không ai phản hồi», như dạng HO-18 cần thử.
- **Pháp lý cần kiểm chứng.** Hiệu lực điều tự gia hạn và hệ quả pháp lý của việc tiếp tục sử dụng sau ngày hết hạn.
- **Đề xuất sơ bộ.** `revise`. Thêm mẫu tiếp tục kỳ thuê nói gián tiếp. Giữ hai mã theo bên chịu ảnh hưởng và yêu cầu xác nhận kỳ, đối tượng, giá.

## 07. `lessor_identity` — Kiểm tra chuỗi thẩm quyền của bên cho thuê

- **Mục đích.** Xác định quan hệ giữa người có tên trên giấy tờ, người ký và người nhận tiền.
- **Taxonomy.** `B-AUT-01` — Thuê từ người không có quyền/thẩm quyền (Bên A không phải chủ sở hữu và không có căn cứ chứng minh quyền cho thuê) / `B-AUT-05` — Thông tin chủ thể/quyền cho thuê/ủy quyền ghi nhận không đầy đủ (Bên A không cung cấp đầy đủ thông tin chủ thể ký hợp đồng, quyền hoặc ủy quyền cho thuê từ chủ sở hữu) / `A-AUT-01` — Cho thuê nhà khi không có quyền/thẩm quyền (Bên A không phải chủ sở hữu và không có căn cứ chứng minh quyền cho thuê).
- **Kích hoạt.** (`bên cho thuê` / `chủ nhà`) và (`giấy chứng nhận` / `ủy quyền` / `uỷ quyền` / `đứng tên`). V2 thêm biến thể giấy tờ và có thể nối đoạn liền kề. Hợp lý khi loại giấy tờ và căn nhà được xác nhận.
- **Loại trừ.** Danh sách loại trừ gốc rỗng.. Lọc theo tên chứng từ quá rộng có thể loại đoạn ghi cả giấy sở hữu và hóa đơn tài sản bàn giao.
- **Bằng chứng và đối chiếu.** Ghép căn nhà, chủ thể trên giấy tờ, văn bản ủy quyền, khối chữ ký và chỉ dẫn nhận tiền. Kiểm tra phạm vi và thời hạn.
- **Ví dụ dương.** Giấy chứng nhận căn A ghi người X, người Y ký cho thuê và nhận cọc, giấy ủy quyền chỉ giao Y quản lý căn A.
- **Ví dụ âm.** Hóa đơn mua bàn ghế đứng tên người X và chủ nhà được nhắc trong điều bàn giao nội thất.
- **Sai số.** Dương giả với hóa đơn nội thất như HO-11. Âm giả nếu văn bản chỉ gọi người ký là «đại diện» và giấy tờ nằm ngoài hợp đồng.
- **Pháp lý cần kiểm chứng.** Giá trị giấy tờ, phạm vi đại diện và hệ quả của chữ ký hoặc nhận tiền vượt quyền.
- **Đề xuất sơ bộ.** `revise`. Ràng buộc loại giấy tờ và mã căn, tách thiếu thông tin theo B-AUT-05 khỏi nghi vấn thiếu thẩm quyền.

## 08. `co_owner_consent` — Kiểm tra phạm vi đồng ý của đồng chủ sở hữu

- **Mục đích.** Làm rõ ai cùng sở hữu căn nhà và họ đồng ý cho thuê phần nào, theo điều kiện nào.
- **Taxonomy.** `B-AUT-02` — Thuê tài sản chung mà không đầy đủ ủy quyền (Bên A không có quyền đại diện tất cả đồng sở hữu của nhà cho thuê) / `A-AUT-02` — Cho thuê tải sản chung nhưng thiếu ủy quyền cần thiết (Bên A không có quyền đại diện tất cả đồng sở hữu của nhà cho thuê).
- **Kích hoạt.** (`đồng sở hữu` / `tài sản chung` / `sở hữu chung`). Dấu hiệu tài sản chung là điểm khởi đầu hợp lý. V2 yêu cầu thêm dấu hiệu nhà ở, ký, thuê hoặc giấy tờ và lọc cụm khu vực chung.
- **Loại trừ.** Danh sách loại trừ gốc rỗng.. Bộ lọc khu vực chung có thể bỏ sót điều mô tả căn thuê cùng lối đi chung.
- **Bằng chứng và đối chiếu.** So tên đồng chủ trên giấy tờ với chữ ký, phụ lục đồng ý và tầng hoặc căn được cho thuê. Phân biệt quyền thu tiền với phạm vi đồng ý cho thuê.
- **Ví dụ dương.** Hai người đồng sở hữu căn nhà. Một người ký cho thuê cả nhà, chữ ký của người kia chỉ xác nhận việc cho thuê tầng trệt.
- **Ví dụ âm.** Hai người cùng ký nhận chìa khóa với tư cách người ở, hồ sơ ghi cả hai là bên thuê.
- **Sai số.** Dương giả khi hiểu cùng cư trú thành cùng sở hữu. Âm giả nếu hai tên chỉ nằm trên giấy tờ và không có cụm «tài sản chung».
- **Pháp lý cần kiểm chứng.** Trường hợp cần đồng ý hoặc ủy quyền, hình thức và phạm vi cần thiết.
- **Đề xuất sơ bộ.** `approve_candidate`. Thêm đối chứng hai người cùng ở và một trường hợp đồng ý giới hạn theo tầng, thời gian hoặc mục đích.

## 09. `sublease_scope` — Đối chiếu phạm vi cho thuê lại với hợp đồng gốc

- **Mục đích.** Kiểm tra quyền cho thuê lại có bao phủ đúng căn, mục đích và thời hạn cam kết hay không.
- **Taxonomy.** `B-AUT-01` — Thuê từ người không có quyền/thẩm quyền (Bên A không phải chủ sở hữu và không có căn cứ chứng minh quyền cho thuê) / `A-AUT-01` — Cho thuê nhà khi không có quyền/thẩm quyền (Bên A không phải chủ sở hữu và không có căn cứ chứng minh quyền cho thuê).
- **Kích hoạt.** (`cho thuê lại` / `hợp đồng thuê gốc` / `thuê lại`). V2 thêm ngôn ngữ hợp đồng gốc và cho bên thứ ba thuê. Hợp lý nếu xác định được quan hệ thuê gốc và giao dịch tiếp theo.
- **Loại trừ.** Cụm loại trừ gốc gồm `cho thuê lại chỗ đỗ xe`.. Có thể bỏ sót giao dịch thuê lại căn hộ khi điều khoản cùng đoạn nhắc cả chỗ đỗ xe.
- **Bằng chứng và đối chiếu.** So điều cho phép hoặc cấm trong hợp đồng thuê gốc, văn bản đồng ý và hợp đồng thuê lại theo căn, mục đích, các chủ thể và ngày hết hạn.
- **Ví dụ dương.** Hợp đồng gốc kết thúc tháng 6, bên thuê cho thuê lại đến tháng 9 dù giấy đồng ý chỉ có hiệu lực đến tháng 6.
- **Ví dụ âm.** «Cho thuê lại chỗ đỗ xe» theo thỏa thuận riêng, không liên quan căn hộ.
- **Sai số.** Dương giả nếu hiểu nội quy khách ở qua đêm là cho thuê lại. Âm giả khi giao dịch dùng cụm «giao phòng có thu tiền cho người thứ ba».
- **Pháp lý cần kiểm chứng.** Điều kiện đồng ý, hiệu lực cho thuê lại và hệ quả khi hợp đồng thuê gốc kết thúc.
- **Đề xuất sơ bộ.** `approve_candidate`. Thử đối chứng người ở ghép và trường hợp bãi xe cùng đoạn. Phân luồng với `lessor_identity` dựa trên vai trò bên thuê gốc.

## 10. `wear_baseline` — So hao mòn với hiện trạng lúc nhận nhà

- **Mục đích.** Phân biệt hư hỏng có sẵn, hao mòn trong sử dụng và thiệt hại mới trước khi đánh giá chi phí.
- **Taxonomy.** `B-MNT-01` — Phải chịu trách nhiệm sửa chữa hư hỏng không do mình gây ra/hao mòn tự nhiên (Bên B phải sửa chữa mọi hư hỏng, kể cả khuyêt tật/hư hỏng lớn) / `B-TRM-05` — Phải bồi thường cả hao mòn tự nhiên khi hoàn trả nhà (Bên B phải sửa chữa/bồi thường hao mòn tự nhiên) / `B-PEN-02` — Bị yêu cầu bồi thường cả hao mòn tự nhiên (Điều khoản yêu cầu bồi thường mọi hư hỏng nhưng không phân biệt hao mòn tự nhiên với hư hỏng do lỗi của người thuê).
- **Kích hoạt.** (`hao mòn tự nhiên` / `hao mòn thông thường` / `xuống cấp` / `nguyên trạng`). V2 yêu cầu dấu hiệu hiện trạng, mốc nhận hoặc trả và có đường nối bằng chứng với chi phí. Hợp lý nếu hai đầu nói đến cùng hạng mục.
- **Loại trừ.** Danh sách loại trừ gốc rỗng.. V2 lọc ví dụ về xe hoặc bảng tên. Đoạn kiểm kê chung có thể làm mất tín hiệu về căn nhà.
- **Bằng chứng và đối chiếu.** So ảnh, biên bản nhận và trả, tuổi hạng mục, nguyên nhân và khoản trừ cọc theo mã hoặc vị trí tài sản.
- **Ví dụ dương.** Ảnh nhận nhà ghi sàn phòng khách trầy sẵn. Biên bản trả nhà tính tiền thay sàn cùng vị trí và trừ vào cọc.
- **Ví dụ âm.** Bên thuê chịu sửa kính bị vỡ do va đập mới, biên bản và ảnh hai đầu xác định đúng tấm kính.
- **Sai số.** Dương giả khi ghép lỗi của hai phòng. Âm giả khi hồ sơ dùng «thay sàn vì có vệt xước» và không nhắc hao mòn, như HO-25.
- **Pháp lý cần kiểm chứng.** Trách nhiệm đối với hao mòn và điều kiện tính chi phí thay mới.
- **Đề xuất sơ bộ.** `revise`. Kiểm tra ở cấp hạng mục và tách ba bối cảnh sửa trong kỳ, trả nhà và đòi bồi thường tương ứng ba mã.

## 11. `repair_reimbursement` — Kiểm tra quy trình duyệt và hoàn chi phí sửa chữa

- **Mục đích.** Xác định ai được gọi thợ, khi nào được ứng tiền và hồ sơ cần có để yêu cầu thanh toán.
- **Taxonomy.** `A-MNT-03` — Không thanh toán chi phí bảo trì, sửa chữa hợp lý cho bên thuê (Loại trừ nghĩa vụ hoàn trả chi phí dù bên thuê sửa chữa đúng điều kiện) / `B-MNT-04` — Bị hạn chế quyền yêu cầu sửa chữa hoặc hoàn trả chi phí hợp lý (Hợp đồng cấm yêu cầu chủ nhà sửa chữa hoặc cấm tự sửa chữa trong trường hợp luật cho phép).
- **Kích hoạt.** (`sửa chữa` / `bảo trì`) và (`hoàn trả chi phí` / `chi phí hợp lý` / `khẩn cấp` / `thông báo`). V2 cần dấu hiệu tài trợ hoặc khẩn cấp ngoài việc thông báo. Hợp lý để tìm ứng chi phí nhưng khẩn cấp riêng lẻ chưa chứng minh có cơ chế hoàn.
- **Loại trừ.** Cụm loại trừ gốc gồm `chi phí sửa chữa xe`.. Có thể bỏ sót điều có cả sửa xe và sửa nhà. Bộ lọc phủ định ngắn có thể hiểu sai phủ định lồng.
- **Bằng chứng và đối chiếu.** Ghép sự cố, thông báo, hạn phản hồi, đồng ý, hóa đơn và điều hoàn trả. Tách sửa khẩn cấp khỏi nâng cấp tự chọn.
- **Ví dụ dương.** Vỡ ống nước, bên thuê được gọi thợ nếu chủ nhà không phản hồi trong hai giờ, nhưng hợp đồng bỏ trống thời điểm hoàn chi phí đã ứng.
- **Ví dụ âm.** Phụ lục chỉ ghi «văn bản này không xác định ai được yêu cầu hoàn trả chi phí sửa chữa». Với mục tiêu truy xuất quy trình đã quy định, đây là đối chứng phủ định lồng.
- **Sai số.** Dương giả nếu xem phủ định của HO-21 là cơ chế đang có hiệu lực. Âm giả với «bỏ tiền túi xử lý rồi chủ nhà gửi lại», dạng HO-14 cần thử.
- **Pháp lý cần kiểm chứng.** Quyền tự sửa, điều kiện hoàn chi phí và cách xác định khoản hợp lý.
- **Đề xuất sơ bộ.** `revise`. Gắn phủ định với động từ và chủ thể, giữ điều kiện khẩn cấp có thật. Người rà soát cần quyết định riêng có truy xuất checklist cho trường hợp điều khoản bị thiếu hay không.

## 12. `repair_disruption` — Kiểm tra tiền thuê khi sửa chữa làm gián đoạn sử dụng

- **Mục đích.** Xác định phần nhà không dùng được, thời gian ảnh hưởng và cách hợp đồng xử lý tiền thuê trong thời gian đó.
- **Taxonomy.** `B-MNT-03` — Phải chịu tiền thuê trong thời gian nhà được bảo trì/cải tạo làm gián đoạn sử dụng (Không hoàn tiền hoặc vẫn tính thời gian bảo trì vào thời hạn thuê) / `A-MNT-05` — Không duy trì tài sản đúng tình trạng và mục đích thuê (Không bảo đảm tài sản tiếp tục phù hợp với thỏa thuận/mục đích thuê).
- **Kích hoạt.** (`bảo trì` / `cải tạo`) và (`gián đoạn` / `không sử dụng được` / `tạm ngừng sử dụng`). V2 thêm từ về thi công và mất công năng. Hai nhóm trong cùng đoạn hợp lý để tìm ứng viên nhưng phải cùng nói về căn thuê.
- **Loại trừ.** Danh sách loại trừ gốc rỗng.. Nếu thêm bộ lọc xe, cần giữ trường hợp công việc ở bãi xe thật sự chặn lối duy nhất vào nhà.
- **Bằng chứng và đối chiếu.** Ghép vị trí, ngày thi công, diện tích bị ảnh hưởng, quyền ra vào, chỗ ở tạm và lịch tiền thuê hoặc điều rời sớm.
- **Ví dụ dương.** Điều sửa chữa ghi nhà tạm ngừng sử dụng hai tuần. Điều tiền thuê vẫn tính đủ cả tháng mà không nêu cách xử lý thời gian này.
- **Ví dụ âm.** Bảo trì xe cá nhân làm gián đoạn lối xe vào ga-ra tạm thời, người thuê vẫn sử dụng căn hộ bình thường.
- **Sai số.** Dương giả với bảo trì xe như HO-09. Âm giả khi lịch thi công, hạn chế ở và tiền thuê tách đoạn như HO-26.
- **Pháp lý cần kiểm chứng.** Điều kiện được điều chỉnh tiền thuê, bố trí chỗ ở hoặc kết thúc hợp đồng khi mất công năng.
- **Đề xuất sơ bộ.** `revise`. Liên kết đoạn bằng cùng căn, khu vực và khoảng thời gian. Dùng A-MNT-05 khi có vấn đề duy trì công năng, B-MNT-03 khi có hệ quả tiền thuê.

## 13. `rent_increase` — Đối chiếu lịch tăng giá và quyền đổi giá thuê

- **Mục đích.** Phân biệt giá cố định, lộ trình đã thỏa thuận và quyền tự đổi giá.
- **Taxonomy.** `B-DEP-05` — Quyền tăng tiền thuê đơn phương (Bên A được tự quyêt định tăng giá) / `A-DEP-05` — Quyền thay đổi tiền thuê không có căn cứ (Cho phép tự ý tăng giá không theo thỏa thuận/căn cứ pháp luật) / `A-MNT-04` — Điều chỉnh giá thuê sau cải tạo không đúng điều kiện (Cho phép tăng giá bất kỳ lúc nào sau cải tạo).
- **Kích hoạt.** (`tăng giá thuê` / `điều chỉnh giá thuê` / `thay đổi giá thuê`). V2 thêm «giá thuê mới» và các biến thể. Tín hiệu đơn phù hợp để tìm đoạn cần đọc, dễ lẫn báo giá ban đầu với thay đổi giữa kỳ.
- **Loại trừ.** Danh sách loại trừ gốc rỗng.. Nếu loại mọi câu có «giá niêm yết», có thể bỏ quyền đổi giá giữa kỳ theo bảng niêm yết.
- **Bằng chứng và đối chiếu.** So bảng giá, kỳ áp dụng, công thức, trần, thông báo và ngày hiệu lực với điều gia hạn, cải tạo và sửa đổi.
- **Ví dụ dương.** Hợp đồng giữ giá 12 tháng nhưng cho bên cho thuê «điều chỉnh giá thuê bất kỳ tháng nào» mà chưa ghi tiêu chí.
- **Ví dụ âm.** Báo giá mới áp dụng cho căn B trong hợp đồng lần đầu, điều khoản giá của căn A giữ nguyên.
- **Sai số.** Dương giả với giá kỳ đầu hoặc căn khác. Âm giả khi quyền tự đặt khoản phải đóng tháng sau được diễn đạt gián tiếp như HO-15.
- **Pháp lý cần kiểm chứng.** Điều kiện thay giá giữa kỳ, yêu cầu thông báo và điều kiện đổi giá sau cải tạo.
- **Đề xuất sơ bộ.** `revise`. Bắt buộc xác định căn, giá gốc, giá mới và kỳ hiệu lực. Chỉ dùng A-MNT-04 cho thay giá có liên hệ cải tạo.

## 14. `utility_service_fees` — Đối chiếu phí dịch vụ và hóa đơn điện nước

- **Mục đích.** Xác định từng khoản đã gồm trong giá thuê hay tính riêng, ai thu và căn cứ tính tiền.
- **Taxonomy.** `B-DEP-07` — Nghĩa vụ thanh toán các khoản không có căn cứ (Phải trả khoản tiền không xác định rõ nghĩa vụ/căn cứ) / `A-DEP-07` — Yêu cầu khoản thanh toán không có căn cứ (Thu khoản tiền không xác định rõ nghĩa vụ/căn cứ) / `B-DEP-08` — Tiền thuê/phương thức thanh toán không được xác định rõ (Không rõ giá thuê, kỳ hạn hoặc phương thức thanh toán).
- **Kích hoạt.** (`phí quản lý` / `phí dịch vụ` / `tiền điện` / `tiền nước` / `phí gửi xe`). V2 thêm phí vận hành và cụm điện nước gộp. Tên một khoản phí hữu ích để tìm điều, nhưng cần thêm dấu hiệu thu tiền hoặc bất nhất để ưu tiên.
- **Loại trừ.** Cụm loại trừ gốc gồm `phí dịch vụ môi giới`.. Một đoạn ghi cả môi giới và điện nước có thể bị loại ngay cả khi phí điện nước đang bị tính trùng.
- **Bằng chứng và đối chiếu.** So giá thuê trọn gói với phụ lục phí, công tơ, kỳ hóa đơn, người thu, đơn giá và quyết toán cuối kỳ.
- **Ví dụ dương.** Giá thuê ghi đã gồm phí quản lý, phụ lục yêu cầu nộp cùng phí hằng tháng cho bên cho thuê.
- **Ví dụ âm.** Khoản duy nhất được đề cập là phí dịch vụ môi giới trong giao dịch riêng.
- **Sai số.** Dương giả khi gặp tên phí trong phần giới thiệu tiện ích. Âm giả với «thu theo số trên đồng hồ» không nêu điện nước hoặc khi gặp loại trừ cùng đoạn.
- **Pháp lý cần kiểm chứng.** Căn cứ thu, cách áp giá và nghĩa vụ cung cấp chứng từ theo từng khoản.
- **Đề xuất sơ bộ.** `revise`. Gắn bộ lọc với loại dịch vụ thay vì cả đoạn. Chỉ dùng B-DEP-08 khi thông tin tiền thuê hoặc thanh toán tương ứng thực sự chưa rõ.

## 15. `tax_incidence` — Phân biệt giá đã gồm thuế với việc nộp thuế thay

- **Mục đích.** Tách người chịu chi phí theo thỏa thuận khỏi người làm thủ tục và cung cấp hồ sơ.
- **Taxonomy.** `A-TAX-04` — Phân bổ chi phí thuế, tiền phạt hoặc khoản tài chính không rõ ràng (Không xác định rõ loại khoản thuế, phần chi phí mỗi bên chịu khi khoản tiền phát sinh do lỗi của 1 bên) / `A-TAX-05` — Giá thuê và khoản thuế mâu thuẫn (Giá thuê, khoản thuế hoặc giá thanh toán không thống nhất giữa hợp đồng và phụ lục) / `B-TAX-03` — Nộp thuế thay nhưng thiếu nghĩa vụ về hồ sơ/phối hợp của người cho thuê (Bên B thực hiện nghĩa vụ đóng thuế thay bên A nhưng bên A không có nghĩa vụ cung cấp hồ sơ thuế).
- **Kích hoạt.** (`thuế` / `hóa đơn` / `hoá đơn`) và (`nộp thay` / `đã bao gồm` / `chưa bao gồm` / `giá thuê`). V2 thêm biến thể khai, nộp và yêu cầu dấu hiệu thuế hoặc nộp thay. Hợp lý nếu xác định được tiền thuế thuộc giao dịch thuê.
- **Loại trừ.** Danh sách loại trừ gốc rỗng.. Loại mọi đoạn có hóa đơn bên thứ ba có thể làm mất dòng kê khai thuế thuê trong cùng phụ lục.
- **Bằng chứng và đối chiếu.** Đọc bảng giá, điều thuế, hóa đơn và chứng từ nộp. Ghi riêng số tiền đã gồm, phần thu thêm, chủ thể thực hiện và hồ sơ phải cung cấp.
- **Ví dụ dương.** Bảng giá ghi giá thuê đã gồm thuế, điều khác yêu cầu bên thuê nộp thay ngoài giá nhưng thiếu cam kết cung cấp hồ sơ.
- **Ví dụ âm.** Thuế trên hóa đơn mua tủ xuất hiện trong biên bản bàn giao nội thất, không liên quan tiền thuê.
- **Sai số.** Dương giả khi cụm thuế của hóa đơn khác nằm cạnh giá thuê. Âm giả khi dùng cách nói «giá thực nhận» và mô tả nộp thay ở văn bản riêng.
- **Pháp lý cần kiểm chứng.** Chủ thể có nghĩa vụ theo luật, kỳ áp dụng, điều kiện khai hoặc nộp thay, hóa đơn và trách nhiệm với tiền phạt.
- **Đề xuất sơ bộ.** `defer`. Cần thẩm định độc lập các ví dụ liên quan nghĩa vụ thuế trước khi chốt. Trong vòng rà soát, giới hạn checklist ở mâu thuẫn giá và thiếu hồ sơ.

## 16. `overlapping_remedies` — Đối chiếu các chế tài cho cùng một vi phạm

- **Mục đích.** Xác định khi nào các khoản phạt, lãi, bồi thường và mất cọc cộng thêm vào số phải trả.
- **Taxonomy.** `B-PEN-03` — Bị áp dụng mức phạt vi phạm không rõ ràng (Hợp đồng không ghi rõ mức phạt hoặc cách tính tiền phạt khi bên B vi phạm nghĩa vụ) / `B-PEN-04` — Bị yêu cầu sửa chữa và thay mới tài sản vượt quá thiệt hại thực tế (Hợp đồng yêu cầu bên B sửa chữa hoặc thay mới tài sản mà không phân biệt mức độ hư hỏng và giá trị thiệt hại thực tế) / `B-DEP-03` — Điều kiện mất cọc không phù hợp với trường hợp vi phạm (Mất cọc dù chưa đủ căn cứ phát sinh hậu quả).
- **Kích hoạt.** (`phạt vi phạm` / `bồi thường` / `lãi chậm trả`) và (`mất cọc` / `khấu trừ` / `cộng dồn` / `đồng thời` / `cấn trừ`). V2 kiểm tra nhiều cụm chế tài hoặc bù trừ và có cách nối dẫn chiếu. Hợp lý để tìm ứng viên, vì một khoản có thể được diễn đạt bằng nhiều cụm.
- **Loại trừ.** Danh sách loại trừ gốc rỗng.. Không nên loại toàn bộ trường hợp ghi có vì cùng điều có thể vừa giảm một khoản vừa cộng một khoản khác.
- **Bằng chứng và đối chiếu.** Ghép sự kiện vi phạm, thời điểm, công thức, thiệt hại và thứ tự bù trừ giữa điều phạt, cọc và quyết toán. Tính số ròng.
- **Ví dụ dương.** Cùng lần chậm trả tháng 5 phát sinh lãi và một khoản phạt cố định; điều quyết toán ghi giữ thêm tiền cọc.
- **Ví dụ âm.** Một khoản phạt 1 triệu được trừ vào cọc, số dư cọc trả lại và không phát sinh khoản thu thứ hai.
- **Sai số.** Dương giả với bù trừ hoặc hai vi phạm riêng như nhóm đối chứng VN-44 và HO-29. Âm giả khi hai khoản cùng sự kiện được nối bằng cách nói khác như HO-01.
- **Pháp lý cần kiểm chứng.** Phạm vi áp dụng đồng thời, giới hạn khôi phục thiệt hại và điều kiện của từng chế tài.
- **Đề xuất sơ bộ.** `revise`. Chỉ báo khả năng cộng dồn sau khi ghép cùng sự kiện và kiểm tra số ròng. Giới hạn B-PEN-04 vào yêu cầu sửa hoặc thay vượt thiệt hại thực tế.

## 17. `return_milestones` — Xác định các mốc trả nhà có chứng từ

- **Mục đích.** Tách ngày dọn khỏi nhà, giao chìa khóa, chốt công tơ và xác nhận bàn giao để tìm mốc áp dụng của từng nghĩa vụ.
- **Taxonomy.** `B-TRM-06` — Không xác định rõ hiện trạng và nghĩa vụ hoàn trả tài sản (Không mô tả rõ hiện trạng, thiết bị hoặc tình trạng tài sản khi giao nhận) / `A-TRM-05` — Không xác định rõ hiện trạng và tiêu chí khi hoàn trả nhà (Không mô tả rõ hiện trạng, thiết bị hoặc tình trạng tài sản khi giao nhận) / `B-PEN-05` — Bị phạt do chậm bàn giao nhà không rõ cách tính (Khi bàn giao nhà chậm nhưng không xác định rõ thời điểm bàn giao hoặc cách tính số ngày chậm).
- **Kích hoạt.** (`bàn giao` / `trả nhà`) và (`chìa khóa` / `chìa khoá` / `công tơ` / `biên bản` / `chậm bàn giao`). V2 cần dấu hiệu trả nhà và có thể ghép đoạn gần với dấu hiệu chìa khóa, công tơ hoặc bàn giao chậm. Hợp lý khi các đoạn thuộc cùng lần trả.
- **Loại trừ.** Danh sách loại trừ gốc rỗng.. Dựa vào tín hiệu trả nhà giúp giảm nhiễu lúc nhận nhà nhưng có thể bỏ cụm «giao lại phòng» không có biến thể tương ứng.
- **Bằng chứng và đối chiếu.** So kiểm kê ban đầu, thẻ và chìa khóa, số công tơ, ngày đề nghị giao, thời điểm nhận và ngày ký với điều ngừng tính tiền thuê, phạt và hoàn cọc.
- **Ví dụ dương.** Bên thuê giao chìa ngày 28, biên bản ký ngày 30, điều phạt «chậm bàn giao» bỏ trống mốc dùng để tính.
- **Ví dụ âm.** Biên bản nhận nhà đầu kỳ ghi giao chìa khóa và số công tơ ban đầu.
- **Sai số.** Dương giả khi ghép chìa khóa lúc vào với biên bản lúc ra. Âm giả với cách diễn đạt trả phòng như HO-16.
- **Pháp lý cần kiểm chứng.** Hệ quả của việc đề nghị trả khi người nhận vắng mặt và hiệu lực của việc giao thực tế hoặc ký biên bản.
- **Đề xuất sơ bộ.** `revise`. Gắn bằng chứng với chiều nhận hoặc trả, thêm cách nói về phòng thuê và chỉ dùng B-PEN-05 khi có vấn đề về cách tính phạt chậm.

## 18. `annex_conflict` — Kiểm tra điều khoản bất nhất giữa phụ lục và hợp đồng chính

- **Mục đích.** Tìm hai giá trị khác nhau cho cùng một điều khoản và xác định tài liệu nào tuyên bố sửa giá trị đó.
- **Taxonomy.** `B-DEP-04` — Không có cơ chế rõ ràng để hoàn trả tiền cọc (Không xác định rõ thời điểm/điều kiện hoàn cọc) / `B-DEP-08` — Tiền thuê/phương thức thanh toán không được xác định rõ (Không rõ giá thuê, kỳ hạn hoặc phương thức thanh toán) / `B-TRM-04` — Thời hạn thuê/điều kiện gia hạn không rõ ràng (Thời gian kết thúc, điều kiện gia hạn hoặc thời điểm yêu cầu trả nhà mâu thuẫn/không xác định rõ ràng).
- **Kích hoạt.** (`phụ lục` / `thỏa thuận bổ sung` / `thoả thuận bổ sung`) và (`ưu tiên áp dụng` / `mâu thuẫn` / `thay thế` / `tiền cọc` / `giá thuê` / `thời hạn thuê`). V2 cần dấu hiệu thay đổi ở đường khớp cục bộ và có thể nối trường chung hoặc khoản phí được dẫn chiếu. Nhắc cùng chủ đề chỉ là tín hiệu để đối chiếu.
- **Loại trừ.** Danh sách loại trừ gốc rỗng.. Lọc mọi bản chưa ký có thể làm mất dấu vết mâu thuẫn cần hỏi. Tình trạng chữ ký cần được ghi riêng.
- **Bằng chứng và đối chiếu.** Ghép đúng trường giá, cọc hoặc thời hạn theo căn, kỳ, phiên bản, ngày hiệu lực, chữ ký và câu quy định phạm vi sửa đổi.
- **Ví dụ dương.** Hợp đồng ghi tiền thuê 8 triệu, phụ lục đã ký ghi mức thay thế 9 triệu từ tháng 4, bảng thanh toán tháng 4 vẫn ghi 8 triệu.
- **Ví dụ âm.** Phụ lục lặp lại đúng tiền thuê và kỳ thanh toán, phần sửa duy nhất là số điện thoại liên hệ.
- **Sai số.** Dương giả khi so giá ở hai kỳ có hiệu lực khác nhau. Âm giả khi tiêu đề phụ lục tách khỏi dòng phí như HO-23.
- **Pháp lý cần kiểm chứng.** Giá trị văn bản bổ sung, phạm vi sửa đổi, điều kiện hiệu lực và cách xử lý văn bản mâu thuẫn.
- **Đề xuất sơ bộ.** `revise`. Nối theo trường dữ liệu, phiên bản và kỳ, kiểm tra tiêu đề bị tách đoạn. Chỉ dùng các mã hiện có trong phạm vi hoàn cọc, tiền thuê hoặc thời hạn tương ứng.
