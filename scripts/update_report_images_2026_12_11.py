"""Insert the prepared report figures into the retained report, preserving its layout.

Usage: python update_report_images_2026_12_11.py --input SOURCE --output STAGED --assets TEMP_ASSETS
The input must be the report version before this image update.
"""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILL = Path('C:/Users/ADMIN/.codex/plugins/cache/openai-primary-runtime/documents/26.1130.10127/skills/documents')
sys.path.insert(0, str(SKILL / 'scripts'))
from docx_ooxml_patch import replace_plain_text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--assets', required=True)
    args = ap.parse_args()
    assets = Path(args.assets)
    assets.mkdir(parents=True, exist_ok=True)
    doc = Document(args.input)
    blocks = list(doc.element.body)
    assert len(blocks) == 430, 'Use the retained report before the image update (430 body blocks).'
    body_pattern = deepcopy(blocks[243].find(qn('w:pPr')))
    width = (doc.sections[0].page_width - doc.sections[0].left_margin - doc.sections[0].right_margin) / 914400
    inserted = []

    def p_at(i):
        return Paragraph(blocks[i], doc._body)

    def replace(i, text):
        p = p_at(i)
        patch_paragraph(p, text)

    def patch_paragraph(p, text):
        try:
            replace_plain_text(p._p, p.text, text)
        except ValueError:
            # Word adds bookmark/proofing markers to headings and body text.
            # Preserve those markers, all run properties and paragraph properties.
            assert not p._p.xpath('.//w:drawing | .//w:fldChar | .//w:instrText | .//w:hyperlink')
            nodes = p._p.xpath('.//w:t')
            assert nodes and ''.join(n.text or '' for n in nodes) == p.text
            nodes[0].text = text
            for n in nodes[1:]:
                n.text = ''

    def new_para(anchor, text='', kind='body'):
        p = doc.add_paragraph()
        anchor.addprevious(p._p)
        if kind == 'body' and body_pattern is not None:
            p._p.insert(0, deepcopy(body_pattern))
        p.paragraph_format.keep_together = True
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.2
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(13 if kind == 'body' else 11)
        if kind in ('caption', 'note'):
            r.italic = True
            p.paragraph_format.line_spacing = 1.1
            if kind == 'caption':
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r.bold = True
                p.paragraph_format.keep_with_next = True
            else:
                r.font.color.rgb = RGBColor(75, 85, 99)
        return p

    def crop(source, name, box):
        im = Image.open(source).convert('RGB')
        target = assets / (name + '.png')
        im.crop(box).save(target)
        return target

    def figure(anchor, number, source, title, note, maxw=None, maxh=6.3):
        source = Path(source)
        im = Image.open(source)
        w = min(width, maxw or width)
        h = w * im.height / im.width
        if h > maxh:
            w = maxh * im.width / im.height
        p = new_para(anchor, kind='picture')
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        sh = p.add_run().add_picture(str(source), width=Inches(w))
        sh._inline.docPr.set('descr', title)
        new_para(anchor, f'Hình {number}: {title}', 'caption')
        new_para(anchor, note, 'note')
        inserted.append({'number': number, 'source': str(source), 'title': title})

    # Replace only the nine placeholders for which a diagram or pinout exists.
    sd = ROOT / 'anh-bao-cao' / 'so-do'
    mappings = [
        (126, '3.2', 'Hinh_3_2_so_do_ket_noi.png', 'Sơ đồ kết nối phần cứng theo cấu hình firmware',
         'Nguồn: Config.h và main.cpp, commit 401d3a2. Sơ đồ dựng từ mã nguồn, ghi GPIO và nguồn/GND; chưa xác nhận dây nối thực tế. [TL10]'),
        (153, '4.1', 'Hinh_4_1_pinout_ESP32_DOIT.png', 'Pinout DOIT ESP32 DevKit V1 30 chân theo platformio.ini',
         'Nguồn pinout: Wokwi Elements; chân dùng trong project đối chiếu Config.h. Cần kiểm tra nhãn board thật để xác nhận đúng phiên bản. [TL10, TL12]'),
        (162, '4.2', 'Hinh_4_2_so_do_chan_PIR.png', 'Sơ đồ chức năng chân và kết nối PIR HC-SR501',
         'Hình minh họa chức năng VCC/OUT/GND, không chỉ thứ tự chân vật lý và không phải ảnh cảm biến thật. Ảnh thấu kính, chân và biến trở do người giữ thiết bị bổ sung. [TL10]'),
        (170, '4.3', 'Hinh_4_3_HCSR04_gian_do_xung.png', 'HC-SR04 và giản đồ xung nguyên lý',
         'Hình vẽ theo datasheet HC-SR04 và readDistanceCm(); không phải tín hiệu đo trên oscilloscope. Cần bổ sung ảnh module thực tế. [TL10, TL12]'),
        (190, '4.6', 'Hinh_4_6_so_do_tiep_diem_relay.png', 'Nguyên lý tiếp điểm COM/NC/NO của relay dự phòng',
         'Chỉ mô tả tiếp điểm SPDT; firmware chính không điều khiển relay. Chưa có ảnh module thật để xác nhận phiên bản, cách ly và thông số tiếp điểm. [TL1, TL10]'),
        (201, '4.8', 'Hinh_4_8_nguyen_ly_LED_A1015.png', 'Nguyên lý tham khảo LED điều khiển bằng PNP A1015, mức LOW bật',
         'Firmware xác nhận logic đảo mức và LED xanh báo cửa mở. Nguồn 3,3 V trong hình chỉ minh họa; R base, nguồn LED và số nhánh phải đối chiếu mạch thật. Không coi đây là bản vẽ hoàn công. [TL1, TL10]'),
        (205, '4.9', 'Hinh_4_9_so_do_Exit_ARM.png', 'Sơ đồ Exit Button và công tắc ARM/DISARM dùng INPUT_PULLUP',
         'GPIO27 cho Exit, GPIO26 cho công tắc; tiếp điểm kéo xuống GND. Đây là sơ đồ chức năng, chưa thay thế ảnh vị trí nút/công tắc trên mô hình. [TL1, TL10]'),
        (209, '4.10', 'Hinh_4_10_cau_chia_ap_Echo.png', 'Cầu chia áp Echo 1 kΩ/2 kΩ về GPIO18',
         'Điểm giữa R1 = 1 kΩ và R2 = 2 kΩ nối GPIO18; R2 xuống GND chung. Vout ≈ 3,33 V là kết quả tính với Vin = 5 V và điện trở lý tưởng, không phải số đo thực nghiệm. [TL10]'),
        (264, '5.2', 'Hinh_5_2_so_do_Wokwi.png', 'Toàn bộ sơ đồ trong Wokwi Diagram Editor sau đối chiếu GPIO',
         'Chụp lại ngày 11/12/2026 sau khi Wokwi nhận Community License. Đây là ảnh editor, chưa chạy mô phỏng và chưa đối chiếu mạch thật. LED mắc hút dòng để tương đương LOW của tầng PNP; buzzer piezo không mô phỏng đầy đủ active buzzer. [TL10]'),
    ]
    for idx, number, filename, title, note in mappings:
        assert blocks[idx].tag == qn('w:tbl') and f'Hình {number}:' in ''.join(blocks[idx].itertext())
        source = sd / filename
        # Remove the exported title/footer bands; the Word caption retains their source and limits.
        # Keep the original source files unchanged.
        if number != '5.2':
            source = crop(source, 'figure_' + number.replace('.', '_'), (60, 380, 3140, 1780))
        else:
            source = crop(sd / 'Hinh_5_2_Wokwi_editor_goc.jpg', 'figure_5_2', (570, 170, 1645, 795))
        figure(blocks[idx], number, source, title, note)
        blocks[idx].getparent().remove(blocks[idx])

    # Scoped prose corrections required by the newly captured evidence.
    replace(146, '4.1.1 Vi điều khiển ESP32 (DOIT DevKit V1 theo cấu hình project)')
    replace(243, 'Azure Portal đã được kiểm tra ngày 11/12/2026: workflow logic-chongtrom-alert có HTTP request trigger nối tới Gmail Send email (V2), như Hình 4.21. Firmware commit 401d3a2 có sendAzureWebhookEmail và lời gọi trong networkTask; ESP32 POST JSON tới AZURE_ALERT_WEBHOOK_URL từ secrets.h, không cần web dashboard hoặc IoT Hub trung chuyển. Máy kiểm tra chưa có secrets.h nên chưa đối chiếu endpoint trong thiết bị với workflow này. [TL1, TL6, TL9, TL11]')
    replace(245, 'HTTP có Content-Type: application/json, timeout 5 giây. Code dùng nguyên URL, không thêm header token riêng. Phản hồi 2xx chỉ xác nhận request được chấp nhận. Ảnh Designer và run history xác nhận connector Gmail và trạng thái thực thi thành công của lượt chạy đã xem; người nhận, schema đầu vào và thư thực nhận còn cần đối chiếu để kết luận gửi email cùng một sự kiện. [TL1, TL9, TL11]')
    replace(382, 'Lần kiểm tra ngày 11/12/2026 đã quan sát job backup-alerts #25 tại commit 401d3a2 thành công; log ghi nhận upload backup_20261211_090001.json lên Azure Blob Storage (Hình 4.20). Chưa xác định được kho backup chống trộm trong subscription đang truy cập để kiểm tra dung lượng, mở JSON và đối chiếu số alert. Vì vậy, bằng chứng hiện xác nhận bước upload theo log; T15 chưa được nghiệm thu đầy đủ. [TL5, TL11]')
    replace(384, 'Bảng dưới đây là tiêu chí kiểm thử suy ra từ mã nguồn. Lần cập nhật ngày 11/12/2026 chỉ đọc trạng thái và dữ liệu đã lưu trên web, xem Designer/run history Azure và một job backup có sẵn; không gửi lệnh điều khiển, gây alarm, lưu cấu hình hay chạy lại workflow. Các quan sát được ghi tại Hình 4.15–4.21, Hình 5.4 và Hình 6.1; chưa coi là kiểm thử T01–T24 hoàn chỉnh. Chỉ đánh dấu Đạt sau khi có ngày, người thử, số lần thử và bằng chứng tương ứng.')
    replace(391, 'Không phát request thử tới endpoint hoặc gửi bot trong lần cập nhật này. Azure Portal đã cho thấy HTTP trigger và Gmail action đều Succeeded ở lượt chạy có sẵn lúc 16:38:22 ngày 11/12/2026; chưa ghép được payload của lượt đó với thiết bị, Serial và thư nhận. Email nhận được, Telegram và vận hành thiết bị thật do người phụ trách tương ứng bổ sung. T17–T24 chưa được kết luận Đạt. [TL11]')
    replace(394, 'Đề tài đã có mã nguồn cho cảm biến kép, báo động, cửa tự động, web Firebase, email HTTP qua Logic App, Telegram và workflow sao lưu Azure Blob. Đối chiếu firmware commit 401d3a2 ngày 11/12/2026; đã bổ sung ảnh web đang hiển thị Online, dữ liệu lịch sử, Designer/run history Logic App và log upload backup thành công. Các ảnh này xác nhận những phần quan sát được trên phần mềm/cloud, chưa xác nhận trạng thái cơ khí hoặc hoàn thành toàn bộ T01–T24. [TL1, TL5, TL10, TL11]')
    replace(409, 'Cần xác minh CA cho TLS, phân quyền chat Telegram theo người dùng khi dùng nhóm, khử trùng sự kiện và retry có giới hạn. Designer/run history đã xác nhận workflow có HTTP trigger và Gmail action; vẫn cần đối chiếu endpoint cấu hình trên thiết bị, schema, người nhận và thư thực nhận. Chưa có bằng chứng Telegram trong lần cập nhật này. IoT Hub/Functions là luồng khác chưa được firmware/web này sử dụng. [TL1, TL9, TL11]')
    replace(410, 'Đã bổ sung sơ đồ/pinout, ảnh Wokwi editor và ảnh web/cloud từ tài nguyên đang truy cập được. Còn thiếu ảnh phần cứng, vị trí chốt khóa/mở, Serial, email nhận được và Telegram; các phần này do người khác cung cấp theo phân công. Tám khung ảnh vật lý Hình 4.4, 4.5, 4.7, 4.11–4.14 và 5.3 tiếp tục được giữ để điền ảnh đúng sản phẩm. Các Hình 4.2, 4.3, 4.6, 4.8 và 4.9 hiện mới có hình nguyên lý, cần đối chiếu mạch/linh kiện thật. [TL10, TL11]')
    replace(427, '[TL9] GHI_CHU_TRIEN_KHAI_AZURE.md; SO_TAY_USE_CASE.md, UC23–UC28; include/secrets.h.example. Nguồn đối chiếu mã HTTP POST và Telegram. Minh chứng web/cloud chụp ngày 11/12/2026 được ghi riêng tại TL10–TL11; email nhận được và Telegram chưa được cung cấp.')

    web = ROOT / 'anh-bao-cao' / 'phan-mem'
    new_para(blocks[236], 'Hình 4.15 được chụp trực tiếp từ hộp đăng nhập của dashboard triển khai. Các trường chỉ hiển thị gợi ý, không nhập hoặc công bố thông tin xác thực. [TL11]')
    figure(blocks[236], '4.15', web / 'WEB-01_hop_dang_nhap.png', 'Hộp đăng nhập quản trị của Web Dashboard', 'Nguồn: iot-hethong-trongtrom.web.app, chụp 16:37:46 ngày 11/12/2026 (UTC+7). Ảnh giao diện, không phải biên bản kiểm thử đăng nhập hoặc Rules. [TL11]', maxw=4.4)

    new_para(blocks[239], 'Các Hình 4.16–4.19 là ảnh chụp trực tiếp ngày 11/12/2026, đã cắt vào vùng chức năng và che email/IP. Chỉ chuyển vùng xem; không thay đổi cấu hình hoặc gửi yêu cầu ARM/DISARM, khóa/mở hay silence. Trạng thái chốt trên dashboard là biến phần mềm, không xác nhận vị trí cơ khí. [TL11]')
    figure(blocks[239], '4.16', web / 'WEB-02_tong_quan_online.png', 'Tổng quan dashboard khi giao diện báo thiết bị Online', 'Chụp 16:35:58 (UTC+7): DISARM, chốt phần mềm khóa 0°, alarm yên tĩnh, PIR bình thường, cự ly 14,9 cm, ngưỡng 50 cm và RSSI −52 dBm. Chưa xác minh phiên bản firmware đang nạp. [TL11]', maxh=6.0)
    figure(blocks[239], '4.17', web / 'WEB-05_06_cau_hinh_nguong_va_lich.png', 'Cấu hình ngưỡng và lịch ARM/DISARM đang lưu', 'Chụp 16:36:06 (UTC+7): ngưỡng 50 cm, telemetryIntervalMs 1000 ms, lịch bật với ARM 20:48 và DISARM 20:49. Chỉ mở xem rồi hủy; chưa thử đổi giá trị hoặc xác nhận lịch thực thi. Trường chu kỳ trên web không chứng minh firmware đã áp dụng chu kỳ đó. [TL1, TL11]', maxw=4.8, maxh=5.6)
    figure(blocks[239], '4.18', web / 'WEB-07_nhat_ky_su_co.png', 'Nhật ký sự cố, bộ lọc và phân bố theo giờ', 'Chụp 16:36:20 (UTC+7): 100 sự cố đã lưu, histogram 24 giờ và các dòng PIR+SONAR. Đây là dữ liệu lịch sử; các trường chốt/deviceId hiển thị có thể là giá trị mặc định như giới hạn tại mục 4.2. [TL11]', maxh=6.1)
    figure(blocks[239], '4.19', web / 'WEB-09_nhat_ky_thao_tac_lich_su.png', 'Nhật ký thao tác đã lưu trên dashboard', 'Chụp 16:36:48 (UTC+7): các yêu cầu đăng nhập, silence, ARM, DISARM và unlock trong lịch sử. Email người dùng đã được che. Không tạo yêu cầu mới; audit không chứng minh cơ cấu đã chấp hành. [TL11]', maxw=4.3, maxh=5.4)

    backup = crop(web / 'goc' / 'AZ-04_backup_upload_thanh_cong.jpg', 'backup_upload_detail', (365, 325, 1280, 570))
    figure(blocks[242], '4.20', backup, 'Job backup-alerts thành công và log upload Azure Blob', 'Ảnh cắt vùng job backup-alerts #25, commit 401d3a2; chụp 16:39:21 ngày 11/12/2026 (UTC+7). Log: Successfully backed up backup_20261211_090001.json to Azure Blob Storage. Tên file dùng UTC; chưa mở blob để đối chiếu dung lượng và JSON. [TL5, TL11]')

    designer = crop(web / 'goc' / 'AZ-01_logic_app_designer.jpg', 'designer_flow', (1300, 430, 1530, 695))
    figure(blocks[247], '4.21', designer, 'Luồng logic-chongtrom-alert trong Azure Logic App Designer', 'Nguồn: Azure Portal, chụp 16:42:19 ngày 11/12/2026 (UTC+7). Hai bước: When an HTTP request is received → Gmail Send email (V2). Cắt vùng sơ đồ từ ảnh Designer; không mở URL trigger, sửa, lưu hay chạy workflow. [TL11]', maxw=2.6)

    # Assemble three unchanged regions from the same run-history screenshot for readable print size.
    raw = Image.open(web / 'goc' / 'AZ-02_run_history_so_do_thanh_cong.jpg').convert('RGB')
    canvas = Image.new('RGB', (600, 440), 'white')
    canvas.paste(raw.crop((325, 190, 900, 238)), (12, 10))
    canvas.paste(raw.crop((15, 429, 310, 497)), (12, 70))
    canvas.paste(raw.crop((1318, 425, 1565, 650)), (175, 175))
    runpic = assets / 'run_history_readable.png'
    canvas.save(runpic)
    new_para(blocks[392], 'Minh chứng Azure có sẵn: lượt chạy 16:38:22 ngày 11/12/2026 hoàn tất trong 897 ms; trên sơ đồ giám sát, HTTP trigger có dấu Succeeded và Gmail Send email (V2) có dấu Succeeded, thời gian khoảng 0,5 giây. Hình 5.4 không chứng minh thư đã đến hộp thư người nhận hoặc sự kiện thử T17 đã được đối chiếu đầy đủ. [TL11]')
    figure(blocks[392], '5.4', runpic, 'Run history của Logic App với trigger và bước Gmail thành công', 'Ảnh ghép ba vùng nguyên trạng từ cùng một ảnh chụp Azure Portal lúc 16:41:09 (UTC+7): tên workflow, dòng thời gian lượt chọn và sơ đồ kết quả. Không resubmit workflow; không công bố URL có token. [TL11]', maxw=4.9)

    new_para(blocks[411], 'Tại thời điểm chụp 16:37:08 ngày 11/12/2026, màn hình báo cáo theo ngày từ 05/12 đến 11/12/2026 dừng ở “Đang tải báo cáo tổng hợp theo ngày”. Các thẻ số 0 là trạng thái chờ, không phải kết quả thống kê đã xác nhận; chưa có bằng chứng CSV/PDF hoặc đối chiếu tổng/ngày/giờ để nghiệm thu T14. Hình 6.1 lưu lại giới hạn quan sát này. [TL11]')
    figure(blocks[411], '6.1', web / 'WEB-08_bao_cao_dang_tai.png', 'Màn hình báo cáo theo ngày đang chờ tải dữ liệu', 'Ảnh ghi nhận tình trạng giao diện, không dùng làm bằng chứng báo cáo hoạt động thành công. Chưa xác định nguyên nhân; không suy ra mất dữ liệu hoặc tổng sự kiện bằng 0 từ trạng thái này. [TL11]', maxw=3.5, maxh=5.2)

    # Keep all practical tests incomplete; only explain the partial web/cloud observations.
    tests = next(t for t in doc.tables if t.cell(0, 0).text == 'Mã' and any('T24' in c.text for row in t.rows for c in row.cells))
    statuses = {
        'T08': 'Chưa thử lệnh mới; chỉ quan sát trạng thái Online/DISARM (Hình 4.16).',
        'T10': 'Có ảnh cấu hình 50 cm; chưa thử đổi ngưỡng và xác nhận áp dụng (Hình 4.17).',
        'T12': 'Có ảnh hộp đăng nhập; chưa thử đầy đủ quyền/Rules (Hình 4.15).',
        'T13': 'Có ảnh lịch đang lưu; chưa thử thực thi (Hình 4.17).',
        'T14': 'Có nhật ký lịch sử; báo cáo ngày còn đang tải, chưa kiểm tra CSV/PDF (Hình 4.18, 6.1).',
        'T15': 'Job backup #25 thành công; chưa mở JSON Blob/đối chiếu nguồn (Hình 4.20).',
        'T17': 'Có run history HTTP/Gmail Succeeded; thiếu payload/Serial/email cùng sự kiện (Hình 5.4).',
    }
    for row in tests.rows[1:]:
        key = row.cells[0].text.strip()
        if key in statuses:
            p = row.cells[-1].paragraphs[0]
            patch_paragraph(p, statuses[key])
    work = next(t for t in doc.tables if t.cell(0, 0).text == 'Hạng mục')
    updates = {
        'Firebase / web': 'Đã có ảnh đăng nhập, tổng quan, cấu hình và lịch sử. Còn thiếu kết quả lệnh mới, đổi ngưỡng và báo cáo ngày hoàn chỉnh.',
        'Azure / GitHub Actions': 'Đã có log upload job backup #25. Còn thiếu snapshot Blob mở JSON, đối chiếu nguồn và hướng dẫn phục hồi.',
        'Kiểm thử / tài liệu': 'Đã chèn sơ đồ và ảnh web; T01–T24 chưa nghiệm thu đầy đủ. Cần ảnh mạch/chốt, Serial và số liệu có người thử, thời gian.',
        'Logic App / Telegram': 'Đã có Designer và run history Logic App. Người phụ trách bổ sung email thực nhận và Telegram; còn cần đối chiếu endpoint/schema/payload.',
    }
    for row in work.rows[1:]:
        if row.cells[0].text in updates:
            p = row.cells[1].paragraphs[0]
            patch_paragraph(p, updates[row.cells[0].text])

    new_para(blocks[428], '[TL10] Bộ sơ đồ ngày 11/12/2026 tại anh-bao-cao/so-do/, GHI_CHU_SO_DO.md; scripts/export_report_diagrams.cjs; diagram.json trước/sau đối chiếu. Pinout theo board esp32doit-devkit-v1 trong platformio.ini. Ảnh Wokwi là ảnh editor có Community License, chưa chạy mô phỏng.')
    new_para(blocks[428], '[TL11] Ảnh chụp trực tiếp ngày 11/12/2026 tại anh-bao-cao/phan-mem/, captures.json và GHI_CHU_PHAN_MEM.md. Dashboard: https://iot-hethong-trongtrom.web.app/. Azure Portal: logic-chongtrom-alert, lượt 16:38:22 (UTC+7). GitHub Actions backup-alerts #25: https://github.com/Lucvanlia/HeThongTrongTrom/actions/runs/48749892649. Ảnh đã cắt vùng chức năng và che email/IP; không gửi lệnh mới hoặc chạy lại dịch vụ.')
    new_para(blocks[428], '[TL12] Wokwi Elements, esp32-devkit-v1-element.ts: https://github.com/wokwi/wokwi-elements/blob/main/src/esp32-devkit-v1-element.ts. ELECFreaks, Ultrasonic Ranging Module HC-SR04, phần Timing diagram, bản PDF tại SparkFun: https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf. Tra cứu ngày 11/12/2026.')

    settings = doc.settings.element
    upd = settings.find(qn('w:updateFields'))
    if upd is None:
        upd = OxmlElement('w:updateFields')
        settings.append(upd)
    upd.set(qn('w:val'), 'true')
    doc.save(args.output)
    (assets / 'inserted_figures.json').write_text(json.dumps(inserted, ensure_ascii=False, indent=2), encoding='utf8')
    print(f'Inserted {len(inserted)} figures; preserved 3 prior images and 8 physical-photo placeholders.')


if __name__ == '__main__':
    main()
