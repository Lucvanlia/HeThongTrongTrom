# Ảnh phần mềm chụp tiếp

Chụp trực tiếp từ Chrome bằng Computer Use, ngày 11/12/2026 (UTC+7). Firmware dùng đối chiếu trong repo: `401d3a2`; dashboard không xác minh phiên bản firmware đang chạy. Chỉ đọc và chuyển vùng xem; không ARM/DISARM, mở khóa, gây alarm, lưu cấu hình hay chạy lại workflow.

Bản PNG cắt vùng chức năng và che email/IP. Ảnh gốc trong `goc/` có thông tin tài khoản và các tab trình duyệt; chỉ dùng bản PNG khi chèn báo cáo. Không sửa số liệu hay trạng thái.

- [WEB-02_tong_quan_online](WEB-02_tong_quan_online.png): Dashboard hiển thị Online, DISARM, chốt khóa, 14,9 cm, ngưỡng 50 cm; chỉ đọc trạng thái. Chụp 16:35:58 UTC+7.

- [WEB-05_06_cau_hinh_nguong_va_lich](WEB-05_06_cau_hinh_nguong_va_lich.png): Ngưỡng 50 cm; telemetry 1000 ms; lịch bật, ARM 20:48 và DISARM 20:49. Chỉ mở xem, không lưu; chưa kiểm thử áp dụng hay thực thi lịch. Chụp 16:36:06 UTC+7.

- [WEB-07_nhat_ky_su_co](WEB-07_nhat_ky_su_co.png): 100 sự cố đã lưu, bộ lọc, histogram 24 giờ, các sự kiện PIR+SONAR ngày 11/12/2026. Dữ liệu lịch sử. Chụp 16:36:20 UTC+7.

- [WEB-09_nhat_ky_thao_tac_lich_su](WEB-09_nhat_ky_thao_tac_lich_su.png): Nhật ký 50 thao tác đã lưu: đăng nhập, silence, ARM, DISARM, unlock; không gửi lệnh mới. Chỉ chứng minh yêu cầu đã ghi. Chụp 16:36:48 UTC+7.

- [WEB-08_bao_cao_dang_tai](WEB-08_bao_cao_dang_tai.png): Báo cáo theo ngày 05–11/12/2026 dừng ở Đang tải; số 0 là trạng thái chờ, không phải kết quả kiểm thử. Chụp 16:37:08 UTC+7.

- [WEB-01_hop_dang_nhap](WEB-01_hop_dang_nhap.png): Hộp đăng nhập mở ở cửa sổ riêng, chỉ có placeholder; không nhập hay gửi thông tin xác thực. Chụp 16:37:46 UTC+7.

- [AZ-04_backup_upload_thanh_cong](AZ-04_backup_upload_thanh_cong.png): Workflow backup-alerts #25 tại commit 401d3a2; job backup thành công; log Successfully backed up backup_20261211_090001.json to Azure Blob Storage. Lần chạy 15:59 ngày 11/12/2026 UTC+7, URL run 48749892649. Chụp 16:39:21 UTC+7.

- [AZ-02_run_history_so_do_thanh_cong](AZ-02_run_history_so_do_thanh_cong.png): Logic App logic-chongtrom-alert, lượt 11/12/2026 16:38:22, duration 897 ms; HTTP trigger Succeeded, Gmail Send email (V2) Succeeded (0,5 s). Chỉ xem, không resubmit. Chụp 16:41:09 UTC+7.

- [AZ-01_logic_app_designer](AZ-01_logic_app_designer.png): Designer logic-chongtrom-alert: When an HTTP request is received → Gmail Send email (V2). Chỉ xem, không sửa, lưu hay chạy workflow. Chụp 16:42:19 UTC+7.

## Các mục còn chờ

- Phạm vi người dùng xác nhận: chỉ chụp phần sẵn có trong project và web; email nhận được, Telegram và thiết bị thật do người khác cung cấp. Không tiếp tục tìm email hoặc vận hành Telegram trên máy này.
- WEB-03/WEB-04: cần lần thử điều khiển/báo động thật; trạng thái DISARM quan sát được không chứng minh vừa gửi lệnh DISARM.
- WEB-05: có ảnh hộp cấu hình và ngưỡng 50 cm ở tổng quan; chưa kiểm thử đổi giá trị rồi xác nhận thiết bị áp dụng.
- WEB-08: báo cáo theo ngày vẫn Đang tải; ảnh lưu là bằng chứng tình trạng chờ, không chứng minh xuất báo cáo thành công.
- WEB-09: đã chụp audit lịch sử; chưa tạo yêu cầu mới.
- AZ-05: Storage center của subscription hiện truy cập chỉ có storage của project tưới cây; chưa xác định được kho backup chống trộm. Không sử dụng dữ liệu của project khác làm bằng chứng.
- Ảnh phần cứng, cơ cấu cửa và Serial: cần thiết bị thật; máy hiện thiếu secrets.h và firmware build để chạy mô phỏng chính.
