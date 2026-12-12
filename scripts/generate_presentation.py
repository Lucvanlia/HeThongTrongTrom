"""Generate a minimal 10-slide Vietnamese deck with a web-first demo.

Requirements: python-pptx, Pillow. Run from any directory.
"""
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'thuyet-trinh'
OUT.mkdir(exist_ok=True)
PPTX = OUT / 'He_Thong_Chong_Trom_ESP32_Nhom_4_10_Slide.pptx'
INK, MUTED, ACCENT = '152D3B', '566874', '007F80'
WHITE, RULE, PALE = 'FFFFFF', 'DFE7EA', 'F0F7F7'
WEB = 'https://iot-hethong-trongtrom.web.app/'
IMAGES = ROOT / 'anh-bao-cao/phan-mem'
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333333), Inches(7.5)
prs.core_properties.title = 'Hệ thống chống trộm thông minh IoT sử dụng ESP32'
prs.core_properties.subject = 'Nhóm 4 • 10 slide tối giản • Demo trên web'
prs.core_properties.author = 'Đoàn Thị Mỹ Thiện; Nguyễn Duy Thuận; Phạm Văn Bình'
notes = []


def color(v):
    return RGBColor.from_string(v)


def txt(sl, x, y, w, h, content, size=23, bold=False, col=INK, align=PP_ALIGN.LEFT):
    sh = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, value in enumerate(content.split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = value
        p.font.name, p.font.size = 'Arial', Pt(size)
        p.font.bold, p.font.color.rgb = bold, color(col)
        p.line_spacing, p.space_after = 1.12, Pt(5)
        p.alignment = align
    return sh


def box(sl, x, y, w, h, fill=WHITE, stroke=RULE):
    sh = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color(fill)
    sh.line.color.rgb = color(stroke)
    sh.line.width = Pt(1)
    sh._element.spPr.append(OxmlElement('a:effectLst'))
    return sh


def line(sl, x1, y1, x2, y2, col=RULE, arrow=False):
    sh = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    sh.line.color.rgb, sh.line.width = color(col), Pt(1.6)
    sh._element.spPr.append(OxmlElement('a:effectLst'))
    if arrow:
        end = OxmlElement('a:tailEnd')
        end.set('type', 'triangle')
        sh.line._get_or_add_ln().append(end)
    return sh


def slide(n, title=None, subtitle=None):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    sl.background.fill.solid()
    sl.background.fill.fore_color.rgb = color(WHITE)
    if title:
        txt(sl, .75, .61, 11.8, .70, title, 34, True)
        box(sl, .76, 1.52, .65, .045, ACCENT, ACCENT)
    if subtitle:
        txt(sl, .76, 1.82, 11.8, .58, subtitle, 20, col=MUTED)
    txt(sl, .76, 7.04, 10.8, .21, 'Nhóm 4  ·  Hệ thống chống trộm IoT', 10.5, col=MUTED)
    txt(sl, 11.67, 7.01, .90, .26, f'{n:02d} / 10', 11.5, col=MUTED, align=PP_ALIGN.RIGHT)
    return sl


def note(sl, title, body, source):
    sl.notes_slide.notes_text_frame.text = f'{title}\n\n{body}\n\nNguồn: {source}'
    notes.append((title, body, source))


def step(sl, y, number, title, description, width=10.0):
    txt(sl, .78, y, .60, .45, number, 24, True, ACCENT)
    txt(sl, 1.64, y-.01, width, .47, title, 26, True)
    txt(sl, 1.64, y+.60, width, .80, description, 21, col=MUTED)


def picture(sl, name, x, y, w=None, h=None):
    return sl.shapes.add_picture(str(IMAGES/name), Inches(x), Inches(y),
                                width=Inches(w) if w else None, height=Inches(h) if h else None)


# 1. Topic and students; no decorative illustration.
s = slide(1)
txt(s, .78, .65, 11.7, .40, 'TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT TP.HCM', 17, col=MUTED)
txt(s, .75, 1.62, 11.75, 1.65, 'Hệ thống chống trộm\nthông minh IoT với ESP32', 42, True)
txt(s, .79, 3.51, 11.5, .47, 'Nhóm 4   ·   GVHD: Võ Lê Phúc Hậu', 23, col=ACCENT)
line(s, .79, 4.30, 12.52, 4.30)
for i, (name, sid) in enumerate([
    ('Đoàn Thị Mỹ Thiện', '25TX810023'),
    ('Nguyễn Duy Thuận', '25TX810025'),
    ('Phạm Văn Bình — Nhóm trưởng', '25TX610001'),
]):
    txt(s, .79, 4.69+i*.55, 8.1, .44, name, 23)
    txt(s, 9.37, 4.69+i*.55, 3.15, .44, sid, 22, col=MUTED, align=PP_ALIGN.RIGHT)
note(s, '01. Giới thiệu đề tài',
     'Giới thiệu đề tài và ba thành viên. Tên đầy đủ trong báo cáo: Thiết kế và xây dựng hệ thống an ninh và báo động đột nhập thông minh IoT sử dụng vi điều khiển Dual-Core ESP32. Bộ slide gồm 10 trang, tối giản nội dung để thuyết trình. Thời lượng gợi ý: 5–7 phút giới thiệu, 3–4 phút demo giao diện web. Không có thiết bị bên cạnh nên phần demo tập trung vào màn hình, cấu hình và dữ liệu đã lưu.',
     'Bìa báo cáo; THONG_TIN_NHOM.md; yêu cầu cập nhật của người dùng.')

# 2. Three concise goals, no cards.
s = slide(2, 'Hệ thống giải quyết điều gì?')
step(s, 2.20, '01', 'Phát hiện xâm nhập', 'Kết hợp chuyển động PIR và khoảng cách siêu âm.')
step(s, 3.65, '02', 'Phản hồi tại cửa', 'Điều khiển còi, đèn, màn hình và chốt khóa.')
step(s, 5.10, '03', 'Quản lý từ xa', 'Theo dõi, cấu hình và xem nhật ký trên web.')
note(s, '02. Tổng quan hệ thống IoT',
     'Trình bày ba chức năng: phát hiện, phản hồi, quản lý. Cảm biến kép giúp xác nhận hai điều kiện trước báo động; chưa có số liệu đo tỷ lệ báo giả. Ngoài dashboard Firebase, firmware có nhánh email qua Azure Logic Apps, Telegram và sao lưu cảnh báo lên Azure Blob. Những phần này sẽ xuất hiện trong sơ đồ, không cần đọc toàn bộ dịch vụ ngay trên slide này.',
     'Báo cáo, chương 1; §2.1–2.2; §3.1–3.2.')

# 3. Hardware list beside the existing Wokwi screenshot.
s = slide(3, 'Thiết bị và sơ đồ đấu nối')
devices = [
    'ESP32 DevKit V1 ×1',
    'PIR ×1 + HC-SR04 ×1',
    'Servo SG90 ×1',
    'LCD ×1 · Còi ×1 · LED ×2',
    'Nguồn DC 5V/2A',
    'Nút Exit + công tắc ARM',
]
for i, device in enumerate(devices):
    txt(s, .79, 2.18+i*.68, 3.72, .46, device, 20, i==0)

# Non-destructive PowerPoint crop removes only the empty desktop margins.
# Keep the editor header, license text, and the complete circuit from the report.
wokwi = s.shapes.add_picture(
    str(ROOT/'anh-bao-cao/so-do/Hinh_5_2_Wokwi_editor_goc.jpg'),
    Inches(4.73), Inches(2.16), Inches(7.80), Inches(7.80*760/1576),
)
wokwi.crop_left = 492/2560
wokwi.crop_right = (2560-2068)/2560
wokwi.crop_top = 67/1440
wokwi.crop_bottom = (1440-827)/1440
wokwi.name = 'Anh chup so do Wokwi - Hinh 5.2 bao cao'
txt(s, 4.73, 6.18, 7.80, .40,
    'Sơ đồ trong Wokwi Diagram Editor · Chưa chạy mô phỏng', 15, col=MUTED)
note(s, '03. Thiết bị và ảnh sơ đồ đấu nối',
     'Ảnh bên phải là ảnh chụp Wokwi Diagram Editor có sẵn trong báo cáo, ngày 11/12/2026. Chỉ cắt lề desktop trống bằng tính năng crop của PowerPoint, giữ toàn bộ sơ đồ và thanh Wokwi/Community License. Có thể khôi phục ảnh gốc trong PowerPoint. Đây là ảnh trình soạn sơ đồ, chưa phải minh chứng chạy mô phỏng hoặc mạch thật. Chỉ vị trí ESP32, cảm biến, LCD, còi, servo và nút/công tắc trên ảnh khi giới thiệu.\n\nPIR dùng HC-SR501, cảm biến siêu âm HC-SR04, LCD 1602 giao tiếp I2C. Ngõ vào bổ sung gồm Exit và công tắc ARM/DISARM. Điện trở chia áp, trở hạn dòng, tụ lọc, dây và breadboard vẫn có trong báo cáo. Relay chỉ là phương án dự phòng, firmware chính không điều khiển. Không có RFID trong cấu hình này. Servo là động cơ điều khiển góc, không phải động cơ DC quay liên tục. Sơ đồ Wokwi dùng LED mắc hút dòng để biểu diễn logic LOW bật và buzzer mô phỏng là piezo; cần đối chiếu tầng công suất và active buzzer khi lắp mạch thật.',
     'Báo cáo, §3.1.1; §4.1; Hình 5.2; anh-bao-cao/so-do/Hinh_5_2_Wokwi_editor_goc.jpg; GHI_CHU_SO_DO.md.')

# 4. Main path plus two direct ESP32 branches.
s = slide(4, 'Sơ đồ tổng quan hệ thống')
nodes = [(.78, 'Cảm biến', 'PIR + siêu âm'), (3.79, 'ESP32', 'Xử lý tại chỗ'),
         (6.80, 'Firebase', 'Dữ liệu + lệnh'), (9.81, 'Web', 'Giám sát + cấu hình')]
for x, title, sub in nodes:
    box(s, x, 2.58, 2.72, 1.22, PALE if title=='ESP32' else WHITE)
    txt(s, x+.10, 2.79, 2.52, .43, title, 26, True, ACCENT if title=='ESP32' else INK, PP_ALIGN.CENTER)
    txt(s, x+.08, 3.33, 2.56, .29, sub, 14.5, col=MUTED, align=PP_ALIGN.CENTER)
for start, end in [(3.50,3.79),(6.51,6.80),(9.52,9.81)]:
    connector = line(s, start, 3.18, end, 3.18, ACCENT, True)
    if start > 6:
        reverse = OxmlElement('a:headEnd')
        reverse.set('type', 'triangle')
        connector.line._get_or_add_ln().append(reverse)
line(s, 5.15, 3.80, 5.15, 4.49, ACCENT, True)
txt(s, 2.40, 4.72, 5.50, .44, 'Còi · LED · LCD · Servo', 24, True, align=PP_ALIGN.CENTER)
txt(s, .80, 5.72, 11.8, .39, 'ESP32 → Azure Logic Apps / Telegram → Thông báo', 21, col=MUTED)
txt(s, .80, 6.25, 11.8, .39, 'Firebase → GitHub Actions → Azure Blob → Sao lưu', 21, col=MUTED)
note(s, '04. Giải thích kiến trúc',
     'Dòng trên thể hiện luồng chính cảm biến → ESP32 ⇄ Firebase ⇄ web. ESP32 và Firebase trao đổi hai chiều: gửi telemetry/alerts và đọc control/config; web cũng đọc dữ liệu và ghi lệnh/cấu hình. ESP32 xử lý an ninh trên Core 1, mạng trên Core 0 bằng FreeRTOS. Cơ cấu tại chỗ do ESP32 điều khiển. Email và Telegram đi trực tiếp từ ESP32, không đi qua file backup. Backup là Firebase alerts → GitHub Actions → Azure Blob. IoT Hub/Functions không phải tuyến firmware hiện hành. Mất Wi-Fi vẫn xử lý tại chỗ khi còn nguồn; hiện chưa có UPS.',
     'Báo cáo, §3.1–3.2; §4.5–4.7.')

# 5. Modes without hard-coded timing numbers.
s = slide(5, 'Nguyên lý hoạt động')
step(s, 2.20, '01', 'Bật bảo vệ — ARM', 'PIR và siêu âm cùng xác nhận trong ngưỡng → báo động.')
step(s, 3.65, '02', 'Tắt bảo vệ — DISARM', 'Phát hiện khách trong vùng → tự động mở chốt.')
step(s, 5.10, '03', 'Nút Exit', 'Mở chốt từ bên trong và tạm hoãn báo động.')
note(s, '05. Nguyên lý vận hành',
     'Giải thích ba chế độ bằng lời, không đọc hàng loạt mốc thời gian. ARM cần qua warm-up, hết Exit Delay, PIR HIGH và sonar trong khoảng hợp lệ qua hai mẫu liên tiếp. DISARM cho phép tự mở khi cả hai cảm biến xác nhận khách; lịch khóa lại được gia hạn khi còn khách. Exit mở, tắt alarm và tạo khoảng hoãn. Trạng thái bảo vệ và trạng thái chốt được theo dõi riêng. Các giá trị như nhịp còi, thời gian giữ còi, auto-silence, tự khóa và Exit Delay là tham số cấu hình; có thể thay đổi theo nhu cầu, không phải đặc tính bất biến của hệ thống. Buổi này chỉ diễn giải nguyên lý phần cứng, không yêu cầu tạo xâm nhập hay bấm nút trên thiết bị.',
     'Báo cáo, §2.1–2.2; §3.3; §5.4; cập nhật theo yêu cầu người dùng.')

# 6. Alert channels and event retention; configuration appears in the web demo.
s = slide(6, 'Cảnh báo và lưu trữ sự kiện')
step(s, 2.20, '01', 'Tại chỗ', 'Còi và LED cảnh báo khi phát hiện xâm nhập.')
step(s, 3.65, '02', 'Từ xa', 'Gửi thông báo qua email và Telegram.')
step(s, 5.10, '03', 'Lưu trữ', 'Ghi nhật ký trên Firebase, sao lưu định kỳ lên Azure Blob.')
note(s, '06. Cảnh báo và lưu trữ sự kiện',
     'Giải thích ba phần sau khi hệ thống phát hiện một sự kiện: phản hồi tại chỗ, thông báo cho người dùng từ xa và lưu dấu vết để tra cứu. Còi và LED do ESP32 điều khiển. Khi có mạng, networkTask xử lý hàng đợi: ghi Firebase nếu sự kiện yêu cầu, gửi Telegram và POST trực tiếp tới Azure Logic Apps để gửi email. Mỗi kênh có thể thành công hoặc thất bại riêng. Firebase lưu nhật ký để dashboard tra cứu; GitHub Actions lấy snapshot cảnh báo định kỳ rồi tải lên Azure Blob, không dùng file backup để kích hoạt email.\n\nNhánh thông báo đứng gần/đi ngang có thể hoạt động cả khi DISARM hoặc Exit Delay; không đồng nhất mọi email/Telegram với một lần còi hú. Khi mất mạng, xử lý tại chỗ vẫn chạy nếu còn nguồn; các kênh từ xa phụ thuộc kết nối. Báo cáo có ảnh Designer/run history Logic App và log upload backup; chưa xác nhận đầy đủ email thực nhận, Telegram hoặc khôi phục snapshot. Không trình bày các chức năng này như đã được demo đầu-cuối trong buổi không có thiết bị.',
     'Báo cáo, §2.2; §3.2; §4.5–4.7; §5.6; §5.8; .github/workflows/backup-alerts.yml.')

# 7. One installation slide; commands belong in speaker notes.
s = slide(7, 'Cài đặt hệ thống')
step(s, 2.20, '01', 'Đấu nối và nạp ESP32', 'Kết nối phần cứng, cấu hình Wi-Fi và nạp bằng PlatformIO.')
step(s, 3.65, '02', 'Thiết lập dịch vụ', 'Firebase cho dữ liệu / đăng nhập; Azure và Telegram cho thông báo.')
step(s, 5.10, '03', 'Triển khai Web Dashboard', 'Cấu hình kết nối Firebase, build và đưa lên Hosting.')
note(s, '07. Hướng dẫn cài đặt',
     '1) Đấu nối theo Hình 3.2: PIR 13; sonar TRIG 5, ECHO 18 qua chia áp 1kΩ/2kΩ; servo 19; LCD SDA21/SCL22; buzzer23; LED32/33; Exit27; công tắc26. Nguồn DC 5V/2A, GND chung. Copy include/secrets.h.example thành secrets.h, điền Wi-Fi, Firebase, DEVICE_ID, webhook Logic App và bot/chat Telegram. Chọn lại cổng USB thay COM3. Chạy từ root: pio run -e esp32doit-devkit-v1; pio run -e esp32doit-devkit-v1 -t upload; pio device monitor -b 115200.\n\n2) Bật Firebase RTDB, Auth email/password, tạo tài khoản được phép và áp dụng Rules. Logic App nhận POST rồi gửi email; Telegram dùng polling getUpdates. Backup dùng GitHub Actions với FIREBASE_HOST, FIREBASE_AUTH, AZURE_BLOB_URL, AZURE_SAS.\n\n3) Copy web/.env.example thành web/.env.local, điền Firebase public config. Trong web chạy npm ci và npm run build. Từ root, đăng nhập Firebase CLI, xác nhận project rồi chạy npx firebase-tools deploy --only database,hosting. Không trình chiếu khóa bí mật. Phần này là cách triển khai tổng thể; buổi demo không yêu cầu nạp lại mạch.',
     'Báo cáo, §5.5–5.6; §5.8; platformio.ini; các file cấu hình mẫu.')

# 8. Web-first demo overview.
s = slide(8, 'Demo web: tổng quan', 'Trình diễn giao diện và dữ liệu trên trình duyệt.')
picture(s, 'WEB-02_tong_quan_online.png', .80, 2.47, w=5.80)
for y, title, body in [
    (2.70, 'Đăng nhập', 'Sử dụng tài khoản nhóm.'),
    (3.94, 'Xem trạng thái', 'Kết nối, cảm biến và chốt cửa.'),
    (5.18, 'Xem dữ liệu', 'Biểu đồ khoảng cách và ngưỡng.'),
]:
    txt(s, 7.82, y, 4.72, .43, title, 26, True)
    txt(s, 7.82, y+.57, 4.72, .80, body, 21, col=MUTED)
link = txt(s, 7.82, 6.57, 4.72, .31, 'iot-hethong-trongtrom.web.app', 15, col=ACCENT)
link.text_frame.paragraphs[0].runs[0].hyperlink.address = WEB
note(s, '08. Demo web — tổng quan',
     'Chuẩn bị trình duyệt và tài khoản nhóm trước buổi báo cáo. Mở liên kết trên slide, đăng nhập, giới thiệu các vùng trạng thái, bảng điều khiển và biểu đồ. Ảnh trong slide là minh chứng đã lưu trong báo cáo ngày 11/12/2026; trạng thái Online trong ảnh không có nghĩa thiết bị đang Online ở buổi demo.\n\nKhông có thiết bị bên cạnh nên không tạo xâm nhập, quay servo hoặc ngắt Wi-Fi để chứng minh phần cứng. Nếu ESP32 ở nơi khác và đang Online, có thể quan sát telemetry hiện có. Nếu Offline, giới thiệu trạng thái Offline và chuyển sang cấu hình/nhật ký; không chờ dữ liệu cảm biến mới. Không gửi lệnh ARM/mở cửa/tắt còi chỉ để minh họa khi không biết thiết bị từ xa đang ở đâu. Giới thiệu vị trí/chức năng các nút là đủ cho demo giao diện. Nếu mất mạng hoặc không đăng nhập được, dùng các ảnh trong slide và ghi rõ đây là ảnh đã lưu.',
     'Báo cáo, §4.4; TL11; WEB-02_tong_quan_online.png; yêu cầu demo web của người dùng.')

# 9. Configuration demo with its own readable image.
s = slide(9, 'Demo web: cấu hình')
for y, title, body in [
    (2.12, 'Ngưỡng khoảng cách', 'Nhập giá trị phù hợp vùng bảo vệ.'),
    (3.50, 'Chu kỳ gửi dữ liệu', 'Điều chỉnh trường telemetry trên web.'),
    (4.88, 'Lịch ARM / DISARM', 'Chọn giờ bật và tắt bảo vệ.'),
]:
    txt(s, .80, y, 6.20, .48, title, 27, True)
    txt(s, .80, y+.62, 6.20, .83, body, 22, col=MUTED)
picture(s, 'WEB-05_06_cau_hinh_nguong_va_lich.png', 7.75, 1.92, h=4.91)
note(s, '09. Demo web — cấu hình',
     'Trình tự: từ Bảng Điều Khiển chọn Cấu Hình; chỉ vào ngưỡng khoảng cách, trường Chu Kỳ Gửi Telemetry và phần hẹn giờ ARM/DISARM. Có thể sửa giá trị để minh họa rồi bấm Hủy, tránh tác động cấu hình thiết bị từ xa trong buổi trình bày. Nếu có môi trường thử riêng, có thể lưu và mở lại để xác nhận web đã lưu dữ liệu. Khi không có ESP32 phản hồi, chỉ kết luận cấu hình được lưu trên web/Firebase, chưa kết luận phần cứng đã áp dụng.\n\nGiải thích: các con số trên ảnh chỉ là giá trị tại lúc chụp. Ngưỡng và chu kỳ đều có thể điều chỉnh theo vị trí lắp đặt/nhu cầu. Trường chu kỳ trên ảnh là telemetry, không phải nhịp còi. Nhịp còi, thời gian giữ alarm và khoảng lặp gửi thông báo hiện chỉnh trong firmware. Firmware trong báo cáo chưa áp dụng telemetryIntervalMs; lịch ARM/DISARM còn phụ thuộc trình duyệt mở. Nêu chi tiết này nếu được hỏi, không làm rối phần thao tác chính. Không cần và không mô tả kết quả mở chốt/còi thực tế trong demo này.',
     'Yêu cầu người dùng; Báo cáo, §4.4; §6.3; AdminConfigModal.tsx; App.tsx; ảnh WEB-05_06.')

# 10. Historical data demo, usable when the ESP32 is offline.
s = slide(10, 'Demo web: tra cứu nhật ký', 'Dùng dữ liệu đã lưu, phù hợp khi không có thiết bị bên cạnh.')
for y, title, body in [
    (2.58, 'Sự cố đã ghi nhận', 'Lọc theo cảm biến và khoảng thời gian.'),
    (3.96, 'Chi tiết sự kiện', 'Xem thời điểm, khoảng cách và cảm biến.'),
    (5.34, 'Nhật ký thao tác', 'Xem lịch sử điều khiển và thay đổi cấu hình.'),
]:
    txt(s, .80, y, 6.35, .48, title, 27, True)
    txt(s, .80, y+.62, 6.35, .83, body, 22, col=MUTED)
picture(s, 'WEB-09_nhat_ky_thao_tac_lich_su.png', 8.0, 2.42, h=4.37)
note(s, '10. Demo web — dữ liệu đã lưu',
     'Trong 1–2 phút: mở Sự Cố Đột Nhập, dùng bộ lọc nguồn cảm biến và khoảng ngày có dữ liệu, đọc một sự kiện mẫu gồm timestamp, khoảng cách và nguồn PIR+SONAR. Sau đó chuyển Nhật Ký Thao Tác để xem các yêu cầu ARM/DISARM, khóa/mở, tắt còi và đổi cấu hình đã ghi từ trước. Có thể xuất CSV danh sách đang xem nếu chức năng hoạt động, nhưng không dùng xuất báo cáo theo ngày làm bước demo bắt buộc vì báo cáo ghi nhận phần đó còn đang tải.\n\nNhật ký lịch sử vẫn có thể đọc khi ESP32 Offline nếu Firebase còn truy cập được và người dùng đã đăng nhập. Audit xác nhận thao tác/yêu cầu đã lưu, không tự chứng minh chốt đã chuyển động. Không tạo sự kiện giả hoặc sửa dữ liệu sản xuất để làm demo. Kết thúc sau khi đã trình diễn tổng quan → cấu hình → tra cứu; không còn kịch bản PIR, Exit hoặc ngắt mạng cần thiết bị. Ảnh trên slide là dữ liệu lịch sử trong báo cáo. Các phần chưa thử trên thiết bị không được tự đánh dấu đạt.',
     'Báo cáo, §4.4; §5.7; §6.3; TL11; WEB-07/WEB-09; yêu cầu demo web của người dùng.')

assert len(prs.slides) == 10
prs.save(PPTX)
md = [
    '# Ghi chú thuyết trình — Bản tối giản, demo web', '',
    '10 slide, tỉ lệ 16:9. Ghi chú này cũng được nhúng trong Notes của từng slide.', '',
    'Nguồn chính: Bao_Cao_He_Thong_Chong_Trom_ESP32_Bo_Sung_2026-12-05.docx. '
    'Điều chỉnh theo yêu cầu: thông số có thể thay đổi; không có thiết bị bên cạnh; ưu tiên demo trên web.', '',
    'Thời lượng gợi ý: 5–7 phút giới thiệu và 3–4 phút demo web. '
    'Ba bước demo: tổng quan → cấu hình → dữ liệu đã lưu.', '',
    'Chu kỳ cảnh báo có thể chỉnh trong firmware. Trường chu kỳ hiện có trên web là chu kỳ gửi telemetry; '
    'không đồng nhất hai khái niệm và không kết luận thiết bị đã áp dụng khi chưa có phản hồi.',
]
for title, body, source in notes:
    md += ['', '## '+title, '', body, '', '**Nguồn:** '+source]
(OUT/'Ghi_Chu_Thuyet_Trinh.md').write_text('\n'.join(md)+'\n', encoding='utf-8')
print(PPTX)
print('10 slides • Minimal layout • Web-first demo • Configurable parameters')
