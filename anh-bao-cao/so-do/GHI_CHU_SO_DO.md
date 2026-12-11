# Bộ ảnh sơ đồ cho báo cáo

Chuẩn bị ngày 11/12/2026, khoảng 16:17–16:20 (UTC+7), bằng Codex. Hình 5.2 được chụp lại khoảng 16:25 (UTC+7) sau khi người dùng đăng nhập lại Wokwi; giao diện hiển thị Community License, không còn lỗi license. Firmware dùng để đối chiếu: commit `401d3a2`, `FIRMWARE_VERSION = 2.4.0`. Không có kiểm thử thực nghiệm T01–T24 nào được xác nhận từ các hình này.

- 8 sơ đồ dựng từ mã nguồn/tài liệu và 1 hình có ảnh chụp thật từ Wokwi Diagram Editor trong VS Code.
- Mỗi hình có PNG 3200 × 2000 px và SVG. Hình 5.2 dùng ảnh màn hình JPG bên trong SVG; phóng to không làm tăng chi tiết của ảnh gốc.
- [Xem toàn bộ ảnh](index.html), [xem tổng hợp](Tong_hop_so_do.png).
- Đã chèn 9 hình sơ đồ/pinout và Wokwi editor vào báo cáo DOCX ngày 11/12/2026. Chú thích ghi rõ nguồn, phạm vi minh họa và phần chưa kiểm chứng.

| Hình | Tên PNG/SVG | Cách dùng và giới hạn |
| --- | --- | --- |
| 3.2 | `Hinh_3_2_so_do_ket_noi` | Sơ đồ theo firmware; đủ GPIO, nguồn/GND, các đầu vào/ra. Cách bố trí tầng công suất phải kiểm tra trên mạch thật. |
| 4.1 | `Hinh_4_1_pinout_ESP32_DOIT` | DOIT DevKit V1 30 chân, theo board khai báo trong PlatformIO. Chưa nhìn thấy board thực tế của nhóm để xác nhận phiên bản. |
| 4.2 | `Hinh_4_2_so_do_chan_PIR` | Chức năng chân và kết nối; không biểu diễn thứ tự chân vật lý. Cần thêm ảnh cảm biến và biến trở. |
| 4.3 | `Hinh_4_3_HCSR04_gian_do_xung` | Module vẽ minh họa, TRIG 10 µs, burst 8 chu kỳ/40 kHz, độ rộng Echo và công thức trong code. Không phải số đo oscilloscope; cần thêm ảnh module thật. |
| 4.6 | `Hinh_4_6_so_do_tiep_diem_relay` | Tiếp điểm SPDT COM/NC/NO; chỉ minh họa dự phòng. Firmware chính không điều khiển relay. |
| 4.8 | `Hinh_4_8_nguyen_ly_LED_A1015` | Sơ đồ PNP nguyên lý tham khảo ở 3,3 V, LOW = sáng. Chưa biết nguồn LED thực, R base và số nhánh; không dùng để khẳng định cách nhóm đã lắp. |
| 4.9 | `Hinh_4_9_so_do_Exit_ARM` | GPIO27 Exit, GPIO26 ARM; kéo lên nội, tiếp điểm xuống GND. Cần thêm ảnh vị trí nút/công tắc. |
| 4.10 | `Hinh_4_10_cau_chia_ap_Echo` | R1 = 1 kΩ nối từ Echo đến điểm lấy tín hiệu; R2 = 2 kΩ xuống GND; điểm giữa vào GPIO18. 3,33 V là giá trị lý tưởng tính toán. |
| 5.2 | `Hinh_5_2_so_do_Wokwi` | Ảnh chụp lại trình soạn Wokwi có Community License, đã đối chiếu GPIO theo code. Chưa chạy mô phỏng, chưa đối chiếu mạch thật. |

Ảnh màn hình gốc: [Hinh_5_2_Wokwi_editor_goc.jpg](Hinh_5_2_Wokwi_editor_goc.jpg), 2560 × 1440 px. Bản có chú thích chỉ cắt lề desktop trống, giữ toàn bộ sơ đồ và dòng Community License; không dựng LCD/LED/trạng thái đang hoạt động.

## Đối chiếu Wokwi

- `diagram_truoc_doi_chieu.json`: bản ban đầu, board DevKitC V4, LED GPIO2/4, relay cấp nguồn servo, thiếu switch ARM.
- `diagram_da_doi_chieu.json` và `../../diagram.json`: DOIT DevKit V1 30 chân; tất cả cổng board đã đổi đúng tên Dxx/VIN/TX0/RX0.
- LED đỏ GPIO32, LED xanh GPIO33. Mô phỏng mắc LED từ 3V3 qua 220 Ω về GPIO để tạo logic hút dòng, tương đương LOW = sáng. Không mô phỏng transistor A1015 hay dòng tải của mạch thật.
- Switch ARM: chân 2 → GPIO26, chân 1 → GND, chân 3 để hở; vị trí ban đầu bên phải = DISARM.
- Servo PWM GPIO19, nguồn VIN 5 V trực tiếp, GND chung; không đưa relay vào mạch chính vì firmware không điều khiển relay.
- Buzzer Wokwi là piezo thụ động; firmware thực tế sử dụng active buzzer. Không suy ra mô phỏng âm thanh đúng chỉ từ sơ đồ.
- Đã xem sơ đồ và ảnh đầu ra. Không biên dịch/nạp firmware: thiếu `include/secrets.h` và file firmware đã build. Community License đã được giao diện Wokwi nhận sau khi người dùng đăng nhập lại.

## Nguồn

- Nội bộ: `include/Config.h`, `src/main.cpp`, `platformio.ini`, `diagram.json` tại commit firmware nói trên.
- [Pinout DOIT trong mã nguồn Wokwi Elements](https://github.com/wokwi/wokwi-elements/blob/main/src/esp32-devkit-v1-element.ts). Các GPIO dùng trong project được tô xanh; đây không phải ảnh linh kiện chụp tại nhóm.
- [HC-SR04 datasheet, ELECFreaks, bản lưu tại SparkFun](https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf), phần nguyên lý và Timing diagram. Công thức dùng 0,0343 cm/µs được lấy từ `readDistanceCm()` của firmware.
- [Wokwi slide switch](https://docs.wokwi.com/parts/wokwi-slide-switch), chức năng chân và vị trí ban đầu.
- [Wokwi buzzer](https://docs.wokwi.com/parts/wokwi-buzzer), loại piezo và cực chân 1/2.

## Xuất lại

Script `scripts/export_report_diagrams.cjs` cần Node.js và `@resvg/resvg-js`; truyền đường dẫn module làm đối số nếu module nằm ngoài project. Script đọc GPIO trực tiếp từ Config.h. Script `scripts/prepare_report_wokwi.cjs` dựng lại sơ đồ từ bản trước đối chiếu; chỉ chạy lại khi muốn phục hồi đúng phiên bản sơ đồ bàn giao này.
