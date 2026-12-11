# Ghi chú triển khai Azure

Cập nhật ngày 11/12/2026 theo firmware commit `401d3a2` và thông tin nhóm cung cấp. Đã đối chiếu mã nguồn, chưa thử dịch vụ/thiết bị thật.

## Gửi email cảnh báo

- Nền tảng quản lý: Azure Portal (`portal.azure.com`).
- Logic App: **`logic-chongtrom-alert`**.
- Luồng được người dùng xác nhận: **ESP32 → HTTP endpoint của Logic App kèm token xác thực → workflow gửi email → hộp thư người nhận**.
- ESP32 gọi trực tiếp endpoint; không cần web dashboard hoặc IoT Hub làm chặng trung gian trong luồng đã xác nhận này.
- Firmware đã có `sendAzureWebhookEmail`, được `networkTask` gọi từ hàng đợi sự kiện. Phương thức **HTTPS POST**, header `Content-Type: application/json`, URL lấy nguyên từ `AZURE_ALERT_WEBHOOK_URL` trong `include/secrets.h`.
- JSON gồm `eventType`, `title`, `message`, `deviceId`, `timestamp`, `alertSource`, `distanceCm`, `armed`, `doorLocked`, `deviceIp`, `rssi`. Thời gian là chuỗi giờ Việt Nam hoặc uptime; `armed` boolean, `doorLocked` là chuỗi `DA KHOA`/`DANG MO`.
- Không thêm header token riêng. Nếu endpoint dùng token query thì phải giữ URL đầy đủ; nếu yêu cầu header token thì cần bổ sung code. Chưa có `secrets.h` trên máy kiểm tra nên chưa xác nhận URL thuộc Logic App nào.
- Sự kiện đột nhập khi ARM, qua warm-up 30 giây, hết Exit Delay, PIR và sonar xác nhận hai nhịp liên tiếp (2 cm tới ngưỡng): ghi Firebase, gửi Telegram và email.
- Thông báo bổ sung `TOO_CLOSE`: PIR và vật thể gần liên tục ≥ 1,5 giây, cooldown 10 giây; `PASSBY`: PIR có chuyển động nhưng không có vật thể gần, cooldown 15 giây. Hai nhánh này chạy cả DISARM/Exit Delay và không ghi Firebase alerts. Nhánh đột nhập mới không áp dụng kiểm tra cooldown bổ sung này.
- Timeout 5 giây; không retry sau lỗi; queue 8 phần tử không lưu bền, chưa kiểm tra kết quả enqueue. TLS dùng `setInsecure()`, chưa xác minh chứng chỉ máy chủ.
- Chưa đối chiếu workflow export/Run history để xác nhận schema trigger, connector, người nhận và giới hạn gửi phía Azure.
- Không lưu token thật hoặc URL có token vào repository, báo cáo hoặc ảnh minh chứng.
- Log HTTP 2xx hiện ghi “đã gửi email”; bằng chứng này chỉ xác nhận endpoint chấp nhận, chưa chứng minh thư đã tới hộp thư.

## Telegram mới trong commit `401d3a2`

ESP32 gọi trực tiếp Telegram Bot API qua HTTPS; cấu hình `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` trong `include/secrets.h` (có mẫu trong `include/secrets.h.example`). Luồng này không cần web dashboard/Firebase làm chặng trung gian.

| Chức năng / lệnh | Xử lý | Thiết bị / nền tảng |
| --- | --- | --- |
| Nhận cảnh báo | POST `sendMessage`: cảm biến, khoảng cách, chế độ, chốt, thời gian; cùng nguồn sự kiện email | ESP32, Wi-Fi, Telegram Bot API, ứng dụng Telegram |
| `/start`, `/help` | Trả danh sách lệnh | Telegram, ESP32 |
| `/status` | Trả chế độ, chốt, alarm, PIR, khoảng cách/ngưỡng, IP/RSSI, giờ | ESP32, Telegram |
| `/arm` | Bật bảo vệ và yêu cầu khóa chốt | ESP32, servo SG90 |
| `/disarm` | Tắt bảo vệ/còi, xóa đón khách; vẫn yêu cầu khóa chốt ban đầu, không trực tiếp mở cửa | ESP32, buzzer, servo |
| `/lock`, `/unlock` | Yêu cầu servo 0° / 160°; không đổi armed hoặc đặt Exit Delay | ESP32, servo |
| `/silence` | Xóa alarm, hoãn nhánh báo động 10 giây; không đổi armed/chốt và không dừng mail/Telegram bổ sung | ESP32, buzzer |

Polling `getUpdates` khoảng mỗi 3 giây (`limit=1`, `timeout=0`). Lần đầu lấy update cuối rồi bỏ qua để tránh chạy lệnh cũ; offset chỉ lưu RAM. Chỉ kiểm tra chat ID, chưa kiểm tra user ID từng thành viên nhóm; người có quyền gửi trong chat cấu hình có thể gửi lệnh. Không dùng Firebase Authentication cho nhánh này; lệnh được nhận diện bằng tiền tố `startsWith`.

Timeout gửi tin 4 giây, polling 3,5 giây; không retry gửi tin, TLS dùng `setInsecure()`. Các kênh dùng chung task mạng nên chu kỳ 3 giây không bảo đảm độ trễ phản hồi. Tin xác nhận servo chỉ xác nhận yêu cầu phần mềm, không có cảm biến xác nhận chốt cơ khí.

Use case chi tiết: [SO_TAY_USE_CASE.md](SO_TAY_USE_CASE.md), UC23–UC28.

## Phân biệt với sao lưu

Luồng sao lưu hiện có trong `.github/workflows/backup-alerts.yml` là **Firebase `/security/alerts` → GitHub Actions → Azure Blob Storage**. Đây là luồng riêng với gửi email; không suy ra rằng blob backup kích hoạt gửi email.

## Minh chứng demo

Đối chiếu một sự kiện thử trên ESP32/Serial với lượt chạy Logic App và email nhận được. Phản hồi HTTP thành công chưa đủ chứng minh thư đã đến hộp thư.
