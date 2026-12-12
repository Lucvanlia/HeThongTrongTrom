# Ghi chú thuyết trình — Bản tối giản, demo web

10 slide, tỉ lệ 16:9. Ghi chú này cũng được nhúng trong Notes của từng slide.

Nguồn chính: Bao_Cao_He_Thong_Chong_Trom_ESP32_Bo_Sung_2026-12-05.docx. Điều chỉnh theo yêu cầu: thông số có thể thay đổi; không có thiết bị bên cạnh; ưu tiên demo trên web.

Thời lượng gợi ý: 5–7 phút giới thiệu và 3–4 phút demo web. Ba bước demo: tổng quan → cấu hình → dữ liệu đã lưu.

Chu kỳ cảnh báo có thể chỉnh trong firmware. Trường chu kỳ hiện có trên web là chu kỳ gửi telemetry; không đồng nhất hai khái niệm và không kết luận thiết bị đã áp dụng khi chưa có phản hồi.

## 01. Giới thiệu đề tài

Giới thiệu đề tài và ba thành viên. Tên đầy đủ trong báo cáo: Thiết kế và xây dựng hệ thống an ninh và báo động đột nhập thông minh IoT sử dụng vi điều khiển Dual-Core ESP32. Bộ slide gồm 10 trang, tối giản nội dung để thuyết trình. Thời lượng gợi ý: 5–7 phút giới thiệu, 3–4 phút demo giao diện web. Không có thiết bị bên cạnh nên phần demo tập trung vào màn hình, cấu hình và dữ liệu đã lưu.

**Nguồn:** Bìa báo cáo; THONG_TIN_NHOM.md; yêu cầu cập nhật của người dùng.

## 02. Tổng quan hệ thống IoT

Trình bày ba chức năng: phát hiện, phản hồi, quản lý. Cảm biến kép giúp xác nhận hai điều kiện trước báo động; chưa có số liệu đo tỷ lệ báo giả. Ngoài dashboard Firebase, firmware có nhánh email qua Azure Logic Apps, Telegram và sao lưu cảnh báo lên Azure Blob. Những phần này sẽ xuất hiện trong sơ đồ, không cần đọc toàn bộ dịch vụ ngay trên slide này.

**Nguồn:** Báo cáo, chương 1; §2.1–2.2; §3.1–3.2.

## 03. Thiết bị và ảnh sơ đồ đấu nối

Ảnh bên phải là ảnh chụp Wokwi Diagram Editor có sẵn trong báo cáo, ngày 11/12/2026. Chỉ cắt lề desktop trống bằng tính năng crop của PowerPoint, giữ toàn bộ sơ đồ và thanh Wokwi/Community License. Có thể khôi phục ảnh gốc trong PowerPoint. Đây là ảnh trình soạn sơ đồ, chưa phải minh chứng chạy mô phỏng hoặc mạch thật. Chỉ vị trí ESP32, cảm biến, LCD, còi, servo và nút/công tắc trên ảnh khi giới thiệu.

PIR dùng HC-SR501, cảm biến siêu âm HC-SR04, LCD 1602 giao tiếp I2C. Ngõ vào bổ sung gồm Exit và công tắc ARM/DISARM. Điện trở chia áp, trở hạn dòng, tụ lọc, dây và breadboard vẫn có trong báo cáo. Relay chỉ là phương án dự phòng, firmware chính không điều khiển. Không có RFID trong cấu hình này. Servo là động cơ điều khiển góc, không phải động cơ DC quay liên tục. Sơ đồ Wokwi dùng LED mắc hút dòng để biểu diễn logic LOW bật và buzzer mô phỏng là piezo; cần đối chiếu tầng công suất và active buzzer khi lắp mạch thật.

**Nguồn:** Báo cáo, §3.1.1; §4.1; Hình 5.2; anh-bao-cao/so-do/Hinh_5_2_Wokwi_editor_goc.jpg; GHI_CHU_SO_DO.md.

## 04. Giải thích kiến trúc

Dòng trên thể hiện luồng chính cảm biến → ESP32 ⇄ Firebase ⇄ web. ESP32 và Firebase trao đổi hai chiều: gửi telemetry/alerts và đọc control/config; web cũng đọc dữ liệu và ghi lệnh/cấu hình. ESP32 xử lý an ninh trên Core 1, mạng trên Core 0 bằng FreeRTOS. Cơ cấu tại chỗ do ESP32 điều khiển. Email và Telegram đi trực tiếp từ ESP32, không đi qua file backup. Backup là Firebase alerts → GitHub Actions → Azure Blob. IoT Hub/Functions không phải tuyến firmware hiện hành. Mất Wi-Fi vẫn xử lý tại chỗ khi còn nguồn; hiện chưa có UPS.

**Nguồn:** Báo cáo, §3.1–3.2; §4.5–4.7.

## 05. Nguyên lý vận hành

Giải thích ba chế độ bằng lời, không đọc hàng loạt mốc thời gian. ARM cần qua warm-up, hết Exit Delay, PIR HIGH và sonar trong khoảng hợp lệ qua hai mẫu liên tiếp. DISARM cho phép tự mở khi cả hai cảm biến xác nhận khách; lịch khóa lại được gia hạn khi còn khách. Exit mở, tắt alarm và tạo khoảng hoãn. Trạng thái bảo vệ và trạng thái chốt được theo dõi riêng. Các giá trị như nhịp còi, thời gian giữ còi, auto-silence, tự khóa và Exit Delay là tham số cấu hình; có thể thay đổi theo nhu cầu, không phải đặc tính bất biến của hệ thống. Buổi này chỉ diễn giải nguyên lý phần cứng, không yêu cầu tạo xâm nhập hay bấm nút trên thiết bị.

**Nguồn:** Báo cáo, §2.1–2.2; §3.3; §5.4; cập nhật theo yêu cầu người dùng.

## 06. Cảnh báo và lưu trữ sự kiện

Giải thích ba phần sau khi hệ thống phát hiện một sự kiện: phản hồi tại chỗ, thông báo cho người dùng từ xa và lưu dấu vết để tra cứu. Còi và LED do ESP32 điều khiển. Khi có mạng, networkTask xử lý hàng đợi: ghi Firebase nếu sự kiện yêu cầu, gửi Telegram và POST trực tiếp tới Azure Logic Apps để gửi email. Mỗi kênh có thể thành công hoặc thất bại riêng. Firebase lưu nhật ký để dashboard tra cứu; GitHub Actions lấy snapshot cảnh báo định kỳ rồi tải lên Azure Blob, không dùng file backup để kích hoạt email.

Nhánh thông báo đứng gần/đi ngang có thể hoạt động cả khi DISARM hoặc Exit Delay; không đồng nhất mọi email/Telegram với một lần còi hú. Khi mất mạng, xử lý tại chỗ vẫn chạy nếu còn nguồn; các kênh từ xa phụ thuộc kết nối. Báo cáo có ảnh Designer/run history Logic App và log upload backup; chưa xác nhận đầy đủ email thực nhận, Telegram hoặc khôi phục snapshot. Không trình bày các chức năng này như đã được demo đầu-cuối trong buổi không có thiết bị.

**Nguồn:** Báo cáo, §2.2; §3.2; §4.5–4.7; §5.6; §5.8; .github/workflows/backup-alerts.yml.

## 07. Hướng dẫn cài đặt

1) Đấu nối theo Hình 3.2: PIR 13; sonar TRIG 5, ECHO 18 qua chia áp 1kΩ/2kΩ; servo 19; LCD SDA21/SCL22; buzzer23; LED32/33; Exit27; công tắc26. Nguồn DC 5V/2A, GND chung. Copy include/secrets.h.example thành secrets.h, điền Wi-Fi, Firebase, DEVICE_ID, webhook Logic App và bot/chat Telegram. Chọn lại cổng USB thay COM3. Chạy từ root: pio run -e esp32doit-devkit-v1; pio run -e esp32doit-devkit-v1 -t upload; pio device monitor -b 115200.

2) Bật Firebase RTDB, Auth email/password, tạo tài khoản được phép và áp dụng Rules. Logic App nhận POST rồi gửi email; Telegram dùng polling getUpdates. Backup dùng GitHub Actions với FIREBASE_HOST, FIREBASE_AUTH, AZURE_BLOB_URL, AZURE_SAS.

3) Copy web/.env.example thành web/.env.local, điền Firebase public config. Trong web chạy npm ci và npm run build. Từ root, đăng nhập Firebase CLI, xác nhận project rồi chạy npx firebase-tools deploy --only database,hosting. Không trình chiếu khóa bí mật. Phần này là cách triển khai tổng thể; buổi demo không yêu cầu nạp lại mạch.

**Nguồn:** Báo cáo, §5.5–5.6; §5.8; platformio.ini; các file cấu hình mẫu.

## 08. Demo web — tổng quan

Chuẩn bị trình duyệt và tài khoản nhóm trước buổi báo cáo. Mở liên kết trên slide, đăng nhập, giới thiệu các vùng trạng thái, bảng điều khiển và biểu đồ. Ảnh trong slide là minh chứng đã lưu trong báo cáo ngày 11/12/2026; trạng thái Online trong ảnh không có nghĩa thiết bị đang Online ở buổi demo.

Không có thiết bị bên cạnh nên không tạo xâm nhập, quay servo hoặc ngắt Wi-Fi để chứng minh phần cứng. Nếu ESP32 ở nơi khác và đang Online, có thể quan sát telemetry hiện có. Nếu Offline, giới thiệu trạng thái Offline và chuyển sang cấu hình/nhật ký; không chờ dữ liệu cảm biến mới. Không gửi lệnh ARM/mở cửa/tắt còi chỉ để minh họa khi không biết thiết bị từ xa đang ở đâu. Giới thiệu vị trí/chức năng các nút là đủ cho demo giao diện. Nếu mất mạng hoặc không đăng nhập được, dùng các ảnh trong slide và ghi rõ đây là ảnh đã lưu.

**Nguồn:** Báo cáo, §4.4; TL11; WEB-02_tong_quan_online.png; yêu cầu demo web của người dùng.

## 09. Demo web — cấu hình

Trình tự: từ Bảng Điều Khiển chọn Cấu Hình; chỉ vào ngưỡng khoảng cách, trường Chu Kỳ Gửi Telemetry và phần hẹn giờ ARM/DISARM. Có thể sửa giá trị để minh họa rồi bấm Hủy, tránh tác động cấu hình thiết bị từ xa trong buổi trình bày. Nếu có môi trường thử riêng, có thể lưu và mở lại để xác nhận web đã lưu dữ liệu. Khi không có ESP32 phản hồi, chỉ kết luận cấu hình được lưu trên web/Firebase, chưa kết luận phần cứng đã áp dụng.

Giải thích: các con số trên ảnh chỉ là giá trị tại lúc chụp. Ngưỡng và chu kỳ đều có thể điều chỉnh theo vị trí lắp đặt/nhu cầu. Trường chu kỳ trên ảnh là telemetry, không phải nhịp còi. Nhịp còi, thời gian giữ alarm và khoảng lặp gửi thông báo hiện chỉnh trong firmware. Firmware trong báo cáo chưa áp dụng telemetryIntervalMs; lịch ARM/DISARM còn phụ thuộc trình duyệt mở. Nêu chi tiết này nếu được hỏi, không làm rối phần thao tác chính. Không cần và không mô tả kết quả mở chốt/còi thực tế trong demo này.

**Nguồn:** Yêu cầu người dùng; Báo cáo, §4.4; §6.3; AdminConfigModal.tsx; App.tsx; ảnh WEB-05_06.

## 10. Demo web — dữ liệu đã lưu

Trong 1–2 phút: mở Sự Cố Đột Nhập, dùng bộ lọc nguồn cảm biến và khoảng ngày có dữ liệu, đọc một sự kiện mẫu gồm timestamp, khoảng cách và nguồn PIR+SONAR. Sau đó chuyển Nhật Ký Thao Tác để xem các yêu cầu ARM/DISARM, khóa/mở, tắt còi và đổi cấu hình đã ghi từ trước. Có thể xuất CSV danh sách đang xem nếu chức năng hoạt động, nhưng không dùng xuất báo cáo theo ngày làm bước demo bắt buộc vì báo cáo ghi nhận phần đó còn đang tải.

Nhật ký lịch sử vẫn có thể đọc khi ESP32 Offline nếu Firebase còn truy cập được và người dùng đã đăng nhập. Audit xác nhận thao tác/yêu cầu đã lưu, không tự chứng minh chốt đã chuyển động. Không tạo sự kiện giả hoặc sửa dữ liệu sản xuất để làm demo. Kết thúc sau khi đã trình diễn tổng quan → cấu hình → tra cứu; không còn kịch bản PIR, Exit hoặc ngắt mạng cần thiết bị. Ảnh trên slide là dữ liệu lịch sử trong báo cáo. Các phần chưa thử trên thiết bị không được tự đánh dấu đạt.

**Nguồn:** Báo cáo, §4.4; §5.7; §6.3; TL11; WEB-07/WEB-09; yêu cầu demo web của người dùng.
