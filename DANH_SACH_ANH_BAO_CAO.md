# Checklist ảnh cho báo cáo hệ thống chống trộm ESP32

Đối chiếu ngày 11/12/2026 với `Bao_Cao_He_Thong_Chong_Trom_ESP32_Bo_Sung_2026-12-05.docx`, firmware `401d3a2`.

Báo cáo ban đầu có **17 khung hình cần chuẩn bị**. Ngày 11/12/2026 đã cập nhật trực tiếp `Bao_Cao_He_Thong_Chong_Trom_ESP32_Bo_Sung_2026-12-05.docx`: điền 9 khung bằng 8 sơ đồ/pinout và 1 ảnh Wokwi editor, đồng thời thêm 9 ảnh web/cloud. Báo cáo hiện có 48 trang, 21 hình (giữ 3 hình cũ); mục lục đã cập nhật và bố cục đã kiểm tra bằng Word. Còn 8 khung cần ảnh phần cứng thật. Email nhận được, Telegram và vận hành thiết bị thật do người khác cung cấp theo phân công.

## Cập nhật DOCX ngày 11/12/2026

- Sơ đồ đã chèn: Hình 3.2; 4.1–4.3; 4.6; 4.8–4.10; 5.2. Hình Wokwi là ảnh editor, chưa chạy mô phỏng.
- Ảnh web/cloud đã chèn: Hình 4.15 đăng nhập; 4.16 tổng quan; 4.17 cấu hình/lịch; 4.18 sự cố; 4.19 audit; 4.20 backup; 4.21 Designer; 5.4 run history; 6.1 báo cáo ngày đang tải.
- Giữ 8 khung ảnh phần cứng: Hình 4.4, 4.5, 4.7, 4.11–4.14 và 5.3. Các hình nguyên lý vẫn cần đối chiếu linh kiện/mạch thật.
- Đã sửa phần minh chứng, giới hạn và bảng T01–T24; chưa đánh dấu Đạt cho thử nghiệm chưa thực hiện. Màn hình báo cáo đang tải không được dùng làm kết quả thống kê.
- [Bản sao trước cập nhật](anh-bao-cao/ban-sao/Bao_Cao_He_Thong_Chong_Trom_ESP32_Bo_Sung_2026-12-05_truoc_cap_nhat_2026-12-11.docx).

## 1. Các khung hình đã có trong báo cáo

Giữ số hình hiện tại khi thay vào khung. Chương 4 chủ yếu minh họa linh kiện; ảnh sơ đồ không thay thế minh chứng sản phẩm hoạt động.

| Xong | Vị trí | Nội dung cần có | Cách chuẩn bị |
| --- | --- | --- | --- |
| [x] | Hình 3.2 | Sơ đồ kết nối ESP32 với cảm biến, LCD, servo, LED, còi, công tắc và nút Exit; ghi GPIO, nguồn, GND | Đã xuất [PNG](anh-bao-cao/so-do/Hinh_3_2_so_do_ket_noi.png) và SVG, đối chiếu Config.h và main.cpp. Đây là sơ đồ theo firmware, chưa xác nhận dây nối thực tế. |
| [ ] | Hình 4.1 | Board ESP32 đúng loại nhóm sử dụng, nhìn rõ chân và nhãn GPIO | Chụp board thật rồi chú thích; hoặc dùng sơ đồ pinout đúng phiên bản board và ghi nguồn. |
| [ ] | Hình 4.2 | PIR HC-SR501: mặt thấu kính, chân VCC/OUT/GND, biến trở nếu có | Chụp linh kiện thật; thêm sơ đồ chân có chú thích. |
| [ ] | Hình 4.3 | HC-SR04: VCC/TRIG/ECHO/GND và giản đồ xung | Chụp module; giản đồ xung cần hình vẽ có nguồn. Nếu là tín hiệu đo thật, phải có ảnh máy đo tương ứng. |
| [ ] | Hình 4.4 | Buzzer đang dùng, nhìn rõ cực và dây nối | Chụp thực tế; không suy ra âm lượng đo được từ ảnh. |
| [ ] | Hình 4.5 | Servo SG90 và liên kết với chốt cửa | Ưu tiên ảnh cơ cấu thật. Chuẩn bị thêm hai trạng thái khóa/mở để minh chứng vận hành. |
| [ ] | Hình 4.6 | Module relay và sơ đồ tiếp điểm | Chỉ minh họa phương án dự phòng; ghi rõ firmware hiện không điều khiển relay. Không dựng ảnh như relay đang tham gia vận hành. |
| [ ] | Hình 4.7 | LCD 1602 mặt trước và module I2C phía sau | Chụp thật; ảnh mặt trước nên bật nguồn để đọc được chữ. |
| [ ] | Hình 4.8 | LED đỏ/xanh, điện trở và tầng transistor A1015 theo mạch nhóm lắp | Chụp cận cảnh; thêm sơ đồ đấu nối. LED xanh báo cửa mở, không mặc định là báo ARM. |
| [ ] | Hình 4.9 | Nút Exit và công tắc ARM/DISARM | Chụp vị trí trên mô hình, chú thích chức năng và dây nối. |
| [x] | Hình 4.10 | Sơ đồ cầu phân áp Echo 1 kΩ/2 kΩ từ HC-SR04 về GPIO18 | Đã xuất [PNG](anh-bao-cao/so-do/Hinh_4_10_cau_chia_ap_Echo.png) và SVG; ghi rõ điện áp tính toán, không phải số đo thực tế. |
| [ ] | Hình 4.11 | Điện trở 220 Ω và 10 kΩ | Chụp linh kiện, chú thích giá trị; có thể ghép vào một hình. |
| [ ] | Hình 4.12 | Tụ lọc nguồn và vị trí lắp | Chụp thật, nhìn được giá trị và cực nếu có; không tuyên bố đã đo hết sụt áp chỉ từ ảnh. |
| [ ] | Hình 4.13 | Breadboard và dây DuPont đang dùng | Chụp cận cảnh; có thể lấy từ ảnh toàn mạch nếu đủ rõ. |
| [ ] | Hình 4.14 | Adapter cấp nguồn, nhãn điện áp/dòng điện và đầu nối | Chụp nguồn thật; nhãn phải đọc được. |
| [ ] | Hình 5.2 | Toàn bộ sơ đồ mô phỏng Wokwi | Đã chụp lại [ảnh editor](anh-bao-cao/so-do/Hinh_5_2_so_do_Wokwi.png) sau đăng nhập, có ảnh gốc JPG và Community License hợp lệ; đã đối chiếu GPIO với Config.h. Chưa đối chiếu mạch thật và chưa chạy mô phỏng. |
| [ ] | Hình 5.3 | Toàn bộ mô hình/breadboard đã lắp, nhìn rõ nguồn, cảm biến và cơ cấu cửa | **Cần ảnh sản phẩm thật**, chụp từ trên xuống và góc nghiêng nếu một ảnh chưa đủ rõ. |

**Đã có, không cần chụp lại chỉ để điền khung:** Hình 3.1 (kiến trúc), Hình 3.3 (FreeRTOS), Hình 5.1 (luồng cảm biến/báo động). Đây là sơ đồ dựng từ mã nguồn, không phải ảnh thực nghiệm.

**Bộ ảnh sơ đồ vừa chuẩn bị:** [xem tổng hợp 9 hình](anh-bao-cao/so-do/Tong_hop_so_do.png), [xem từng ảnh và tải PNG/SVG](anh-bao-cao/so-do/index.html), [ghi chú nguồn và giới hạn](anh-bao-cao/so-do/GHI_CHU_SO_DO.md).

| Vị trí | Phần sơ đồ đã có | Phần còn cần bổ sung |
| --- | --- | --- |
| Hình 4.1 | Pinout DOIT ESP32 DevKit V1 30 chân theo `platformio.ini` | Xác nhận board thật đúng phiên bản |
| Hình 4.2 | Sơ đồ chức năng VCC/OUT/GND của PIR | Ảnh cảm biến thật, chân và biến trở |
| Hình 4.3 | Minh họa chân HC-SR04 và giản đồ xung có nguồn | Ảnh module thật |
| Hình 4.6 | Tiếp điểm COM/NC/NO ở hai trạng thái | Ảnh module dự phòng nếu vẫn đưa vào báo cáo |
| Hình 4.8 | Nguyên lý PNP active-LOW tham khảo, LED xanh báo cửa mở | Đối chiếu nguồn, R base, số nhánh LED và ảnh mạch A1015 thật |
| Hình 4.9 | Sơ đồ Exit/ARM dùng INPUT_PULLUP | Ảnh vị trí nút và công tắc trên mô hình |

`diagram.json` đã đổi sang board DOIT 30 chân, LED GPIO32/33 mắc hút dòng để tương đương logic active-LOW, thêm công tắc GPIO26, cấp nguồn servo trực tiếp và bỏ relay khỏi mạch mô phỏng chính. Bản trước/sau đối chiếu được lưu trong thư mục ảnh. Wokwi dùng buzzer piezo thay cho active buzzer thực tế nên ảnh này không chứng minh âm thanh của firmware.

## 2. Minh chứng Web Dashboard nên bổ sung

Đã chụp tiếp ảnh phần mềm ngày 11/12/2026: [xem ảnh PNG đã cắt vùng chức năng và che email/IP](anh-bao-cao/phan-mem/index.html), [ghi chú bằng chứng và giới hạn](anh-bao-cao/phan-mem/GHI_CHU_PHAN_MEM.md). Theo phạm vi người dùng xác nhận: chỉ lấy phần có sẵn trong project/web; email nhận được, Telegram và thiết bị thật do người khác cung cấp. Không tạo lệnh điều khiển hay alarm mới chỉ để chụp.

Chụp tại dashboard nhóm đang dùng: https://iot-hethong-trongtrom.web.app/ . Các ảnh này chưa có khung đánh số riêng trong báo cáo; khi chèn cần đặt số hình theo chương và thứ tự thực tế.

| Xong | Mã ảnh gợi ý | Nội dung phải nhìn thấy | Vị trí chèn phù hợp |
| --- | --- | --- | --- |
| [x] | WEB-01 | Hộp đăng nhập; không hiện mật khẩu | Đã chụp [PNG](anh-bao-cao/phan-mem/WEB-01_hop_dang_nhap.png) ở cửa sổ riêng, không nhập thông tin. Mục 4.3 hoặc 4.4. |
| [x] | WEB-02 | Tổng quan dashboard khi ESP32 Online: chế độ, chốt, còi, PIR, cự ly, RSSI, biểu đồ | Đã chụp [PNG](anh-bao-cao/phan-mem/WEB-02_tong_quan_online.png), Online/DISARM, chốt khóa, 14,9 cm, ngưỡng 50 cm. Chỉ xác nhận trạng thái phần mềm quan sát được; không khẳng định T03/T08 đã được kiểm thử. |
| [ ] | WEB-03 | Trạng thái sau DISARM và phản hồi chốt; ghi rõ đây là biến phần mềm | Mục 5.4; T08 |
| [ ] | WEB-04 | Một sự kiện alarm với telemetry mới, popup cảnh báo và thời gian | Mục 4.4 hoặc 5.7; T03 |
| [ ] | WEB-05 | Hộp cấu hình ngưỡng và giá trị ngưỡng sau khi được thiết bị áp dụng | Đã có [ảnh hộp cấu hình](anh-bao-cao/phan-mem/WEB-05_06_cau_hinh_nguong_va_lich.png) và ngưỡng 50 cm ở WEB-02; chưa đổi/lưu và xác nhận thiết bị áp dụng nên chưa đánh dấu hoàn tất T10. |
| [x] | WEB-06 | Cấu hình lịch ARM/DISARM | Đã chụp [PNG chung WEB-05/06](anh-bao-cao/phan-mem/WEB-05_06_cau_hinh_nguong_va_lich.png): lịch đang bật, ARM 20:48, DISARM 20:49. Lịch thực thi ở trình duyệt; chỉ xem cấu hình, chưa xác nhận T13. |
| [x] | WEB-07 | Nhật ký sự cố: thời gian, cảm biến, khoảng cách, bộ lọc | Đã chụp [PNG](anh-bao-cao/phan-mem/WEB-07_nhat_ky_su_co.png), 100 sự cố đã lưu, histogram và bộ lọc. Đây là dữ liệu lịch sử. |
| [ ] | WEB-08 | Báo cáo theo ngày: khoảng ngày, tổng lượt, biểu đồ/heatmap | Trang dừng ở “Đang tải báo cáo tổng hợp theo ngày”; đã lưu [ảnh tình trạng chờ](anh-bao-cao/phan-mem/WEB-08_bao_cao_dang_tai.png). Không dùng số 0 trong trạng thái chờ làm kết quả báo cáo. |
| [ ] | WEB-09 | Nhật ký thao tác với một yêu cầu ARM/DISARM/khóa/mở vừa thực hiện | Đã chụp [audit lịch sử](anh-bao-cao/phan-mem/WEB-09_nhat_ky_thao_tac_lich_su.png), chưa tạo yêu cầu mới. Audit chỉ chứng minh yêu cầu đã ghi, không chứng minh chốt đã chạy. |

Nếu ESP32 Offline, vẫn có thể chụp đăng nhập, cấu hình, nhật ký và báo cáo từ dữ liệu đã lưu. Ảnh tổng quan Offline phải ghi rõ dữ liệu cũ; không dùng để chứng minh điều khiển hoặc cảm biến vừa chạy.

## 3. Minh chứng Azure, Telegram và Serial nên bổ sung

| Xong | Mã ảnh gợi ý | Nội dung phải nhìn thấy | Vị trí chèn phù hợp |
| --- | --- | --- | --- |
| [x] | AZ-01 | Logic App **logic-chongtrom-alert**: tên workflow, HTTP trigger và hành động gửi email | Đã chụp [Designer](anh-bao-cao/phan-mem/AZ-01_logic_app_designer.png): HTTP request → Gmail Send email (V2), không mở URL trigger hay sửa workflow. |
| [x] | AZ-02 | Run history của một lượt chạy: thời gian, HTTP trigger và bước gửi email thành công | Đã chụp [sơ đồ lượt chạy](anh-bao-cao/phan-mem/AZ-02_run_history_so_do_thanh_cong.png) lúc 16:38:22 ngày 11/12/2026 (UTC+7), HTTP trigger và Gmail action đều Succeeded. Không thay thế ảnh hộp thư AZ-03 hoặc xác nhận một sự kiện T17 do nhóm chủ động thử. |
| [ ] | AZ-03 | Email đã nhận: tiêu đề, thời gian, thiết bị/cảm biến hoặc khoảng cách khớp sự kiện | Người khác sẽ cung cấp ảnh theo xác nhận của người dùng ngày 11/12/2026; bỏ qua chụp từ hộp thư trên máy này. Mục 5.8; T17. |
| [x] | AZ-04 | GitHub Actions: workflow backup chạy thành công, thời gian và bước upload | Đã chụp [job backup-alerts #25](anh-bao-cao/phan-mem/AZ-04_backup_upload_thanh_cong.png), commit 401d3a2, log xác nhận backup_20261211_090001.json đã upload lên Azure Blob. Lần chạy có sẵn, không chạy lại workflow. |
| [ ] | AZ-05 | Azure Blob: file backup có tên/thời gian, dung lượng; JSON mở đọc được | Đã kiểm tra Storage center của subscription đang truy cập, chưa xác định được kho backup chống trộm; không lấy storage của project tưới cây làm minh chứng. Còn thiếu danh sách blob và JSON. |
| [ ] | TG-01 | Tin bot cảnh báo TOO_CLOSE và PASSBY, có cảm biến/cự ly/chế độ/chốt/thời gian | Mục 4.7 / 5.8; T19. Chụp Telegram Web/Desktop hoặc điện thoại. |
| [ ] | TG-02 | Hội thoại /help hoặc /start, cùng /status và phản hồi | Mục 4.7; T20 |
| [ ] | TG-03 | Lệnh /arm, /disarm, /lock, /unlock và tin xác nhận tương ứng | Mục 5.8; T21. Có thể chia hai ảnh; kèm ảnh/video chốt thật để chứng minh chấp hành. |
| [ ] | TG-04 | Lệnh /silence và phản hồi bot; trạng thái sau lệnh qua /status | Mục 5.8; T22. Video/Serial phù hợp hơn để chứng minh còi dừng và khoảng hoãn 10 giây. |
| [ ] | LOG-01 | Serial cùng sự kiện thử: phát hiện, log gửi Telegram và mã HTTP Logic App | Mục 5.7 / 5.8; T17–T19. HTTP 2xx không thay thế email và Run history. |

## 4. Ảnh/video vận hành cần người giữ thiết bị hỗ trợ

Các ảnh dưới đây bổ trợ kiểm thử; có thể tận dụng ảnh Hình 4.5, 4.7, 4.8 và 5.3 nếu đủ nội dung.

- [ ] **Toàn bộ sản phẩm có nguồn:** chụp rõ ESP32, PIR, sonar, LCD, LED/còi và cửa; ưu tiên làm trước.
- [ ] **Chốt khóa và chốt mở:** cùng góc chụp, thấy rõ vị trí cơ khí khác nhau. Ghi lệnh hoặc thao tác tạo từng trạng thái.
- [ ] **Có khách khi DISARM:** người/tay nằm trong vùng quét, cửa mở và LCD tương ứng.
- [ ] **Báo động khi ARM:** vật thể trong vùng, LCD/LED đang cảnh báo; chụp cùng thời điểm với WEB-04, TG-01 và AZ-02/AZ-03 nếu có thể.
- [ ] **Nút Exit:** chụp vị trí nút và lúc cửa mở. Dùng video để đo khóa lại khoảng 2 giây và hoãn alarm 10 giây.
- [ ] **Mất Wi-Fi nhưng còn nguồn:** video cho thấy điều khiển/cảm biến tại chỗ vẫn chạy; kèm dashboard Offline nếu cần T11.
- [ ] **Các mốc thời gian:** dùng video hoặc Serial có mốc thời gian cho warm-up 30 giây, hai nhịp sonar, giữ gần 1,5 giây, cooldown 10/15 giây, giữ alarm 8 giây và tối đa 30 giây/đợt. Một ảnh tĩnh không chứng minh được các khoảng thời gian này.

## 5. Thứ tự ưu tiên và cách bàn giao

1. Nhờ người giữ mạch chụp toàn sản phẩm, chốt khóa/mở, LCD và cảnh báo thật; quay một video ngắn các thao tác chính.
2. Khi thiết bị Online, chụp dashboard và Telegram theo cùng một sự kiện.
3. Người quản lý Azure chụp Designer, Run history, email, backup Actions và Blob.
4. Hoàn thiện ảnh linh kiện, sơ đồ/pinout và mô phỏng cho 17 khung có sẵn.

Giữ ảnh gốc PNG/JPG, tránh gửi qua kênh nén ảnh. Với màn hình, chụp đủ rõ tên chức năng, trạng thái và thời gian; với phần cứng, đủ sáng và không che dây/chân cần minh họa. Ảnh ghép phải chú thích từng phần.

Đặt tên theo vị trí/mã, ví dụ `Hinh_5_3_toan_mo_hinh.jpg`, `TG-01_TOO_CLOSE.png`, `AZ-02_run_history.png`. Khi bàn giao, ghi ngày giờ, người chụp, thiết bị/phiên bản firmware và mã thử T01–T24 liên quan.

Trước khi chia sẻ/chèn báo cáo, che bot token, URL webhook chứa token, mật khẩu và thông tin riêng. Không cần chụp `secrets.h`, `.env` hoặc màn hình chứa toàn bộ URL bí mật. Chỉ ghi kết quả thử thành công sau khi có bằng chứng thật; nếu là ảnh mô phỏng hoặc dữ liệu lịch sử thì ghi rõ trong chú thích.
