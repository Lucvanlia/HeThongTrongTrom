// Crop genuine screenshots to the requested function; redact account emails/IP.
const fs=require('node:fs'),path=require('node:path');
const {Resvg}=require(process.argv[2]||'@resvg/resvg-js');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'anh-bao-cao','phan-mem');
const shots=JSON.parse(fs.readFileSync(path.join(dir,'captures.json'),'utf8'));
const regions={
 'WEB-02_tong_quan_online':{box:[590,140,1380,1030],masks:[[1180,229,158,28],[958,497,182,29]]},
 'WEB-05_06_cau_hinh_nguong_va_lich':{box:[1000,455,555,605]},
 'WEB-07_nhat_ky_su_co':{box:[1505,438,465,860]},
 'WEB-09_nhat_ky_thao_tac_lich_su':{box:[1505,735,465,560],masks:[922,998,1073,1148,1223].map(y=>[1710,y,220,23])},
 'WEB-08_bao_cao_dang_tai':{box:[1505,735,465,650]},
 'WEB-01_hop_dang_nhap':{box:[1050,495,460,525]},
 'AZ-04_backup_upload_thanh_cong':{box:[16,125,2520,450]},
 'AZ-02_run_history_so_do_thanh_cong':{box:[12,166,2530,1210]},
 'AZ-01_logic_app_designer':{box:[12,166,2530,1210]},
};
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
for(const s of shots){
 const r=regions[s.name];if(!r)continue;
 const [x,y,w,h]=r.box;
 const masks=(r.masks||[]).map(([mx,my,mw,mh])=>`<rect x="${mx}" y="${my}" width="${mw}" height="${mh}" fill="#111827"/><text x="${mx+6}" y="${my+mh-7}" font-family="Arial" font-size="12" fill="#b8c8dd">ĐÃ CHE</text>`).join('');
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="${x} ${y} ${w} ${h}"><image width="${s.width}" height="${s.height}" href="data:image/jpeg;base64,${fs.readFileSync(path.join(dir,'goc',s.name+'.jpg')).toString('base64')}"/>${masks}</svg>`;
 fs.writeFileSync(path.join(dir,s.name+'.png'),new Resvg(svg,{font:{loadSystemFonts:true}}).render().asPng());
}
fs.writeFileSync(path.join(dir,'index.html'),`<!doctype html><html lang="vi"><meta charset="utf-8"><title>Ảnh phần mềm báo cáo</title><style>body{font:17px Arial;max-width:1200px;margin:32px auto;background:#edf2f7;color:#15283b}article{background:white;border-radius:12px;padding:24px;margin:26px 0}img{max-width:100%;display:block;margin:24px auto}p{line-height:1.6}a{color:#1967a5}</style><h1>Ảnh phần mềm cho báo cáo ESP32</h1><p>Chụp trực tiếp ngày 11/12/2026. Bản PNG cắt vùng chức năng và che email/IP; không sửa số liệu hay trạng thái. Thư mục goc giữ ảnh gốc có thông tin tài khoản. Đã chèn 9 ảnh web/cloud vào DOCX ngày 11/12/2026; ảnh báo cáo đang tải được ghi nhận tại phần giới hạn.</p>${shots.map(s=>`<article><h2>${s.name}</h2><p>${esc(s.note)}</p><p>Chụp: ${new Intl.DateTimeFormat('vi-VN',{dateStyle:'short',timeStyle:'medium',timeZone:'Asia/Bangkok'}).format(new Date(s.captured))} (UTC+7)</p><a href="${s.name}.png">Mở PNG</a><img src="${s.name}.png"></article>`).join('')}</html>`);
let md='# Ảnh phần mềm chụp tiếp\n\nChụp trực tiếp từ Chrome bằng Computer Use, ngày 11/12/2026 (UTC+7). Firmware dùng đối chiếu trong repo: `401d3a2`; dashboard không xác minh phiên bản firmware đang chạy. Chỉ đọc và chuyển vùng xem; không ARM/DISARM, mở khóa, gây alarm, lưu cấu hình hay chạy lại workflow.\n\nBản PNG cắt vùng chức năng và che email/IP. Ảnh gốc trong `goc/` có thông tin tài khoản và các tab trình duyệt; chỉ dùng bản PNG khi chèn báo cáo. Không sửa số liệu hay trạng thái.\n\n';
for(const s of shots)md+=`- [${s.name}](${s.name}.png): ${s.note} Chụp ${new Intl.DateTimeFormat('vi-VN',{timeStyle:'medium',timeZone:'Asia/Bangkok'}).format(new Date(s.captured))} UTC+7.\n\n`;
md+='## Các mục còn chờ\n\n- Phạm vi người dùng xác nhận: chỉ chụp phần sẵn có trong project và web; email nhận được, Telegram và thiết bị thật do người khác cung cấp. Không tiếp tục tìm email hoặc vận hành Telegram trên máy này.\n- WEB-03/WEB-04: cần lần thử điều khiển/báo động thật; trạng thái DISARM quan sát được không chứng minh vừa gửi lệnh DISARM.\n- WEB-05: có ảnh hộp cấu hình và ngưỡng 50 cm ở tổng quan; chưa kiểm thử đổi giá trị rồi xác nhận thiết bị áp dụng.\n- WEB-08: báo cáo theo ngày vẫn Đang tải; ảnh lưu là bằng chứng tình trạng chờ, không chứng minh xuất báo cáo thành công.\n- WEB-09: đã chụp audit lịch sử; chưa tạo yêu cầu mới.\n- AZ-05: Storage center của subscription hiện truy cập chỉ có storage của project tưới cây; chưa xác định được kho backup chống trộm. Không sử dụng dữ liệu của project khác làm bằng chứng.\n- Ảnh phần cứng, cơ cấu cửa và Serial: cần thiết bị thật; máy hiện thiếu secrets.h và firmware build để chạy mô phỏng chính.\n';
fs.writeFileSync(path.join(dir,'GHI_CHU_PHAN_MEM.md'),md);
console.log(`Exported ${shots.length} screenshot crops and gallery.`);
