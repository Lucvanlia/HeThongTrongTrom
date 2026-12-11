// Export technical figures from the project's GPIO configuration.
// Usage: node scripts/export_report_diagrams.cjs <path-to-@resvg/resvg-js>
const fs = require('node:fs');
const path = require('node:path');
const { Resvg } = require(process.argv[2] || '@resvg/resvg-js');
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'anh-bao-cao', 'so-do');
fs.mkdirSync(out, { recursive: true });
const config = fs.readFileSync(path.join(root, 'include', 'Config.h'), 'utf8');
const pin = name => Number(config.match(new RegExp(`PIN_${name}\\s*=\\s*(\\d+)`))[1]);
const C = { ink:'#15283b', muted:'#54697c', blue:'#1967a5', green:'#12816c', red:'#c23c43', line:'#536c80', bg:'#f3f6fa', gold:'#a57613' };
const esc = s => String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
let a=[];
const txt=(x,y,s,size=23,color=C.ink,weight=400,anchor='start')=>a.push(`<text x="${x}" y="${y}" fill="${color}" font-size="${size}" font-weight="${weight}" text-anchor="${anchor}">${esc(s)}</text>`);
const line=(x1,y1,x2,y2,color=C.line,w=3,dash='')=>a.push(`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="${w}" ${dash?`stroke-dasharray="${dash}"`:''}/>`);
const rect=(x,y,w,h,fill='white',stroke='#d1dce7',r=12)=>a.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width="2"/>`);
const circ=(x,y,r=5,fill=C.ink,stroke=fill)=>a.push(`<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="3"/>`);
const poly=(points,color=C.line,w=3)=>a.push(`<polyline points="${points.map(p=>p.join(',')).join(' ')}" fill="none" stroke="${color}" stroke-width="${w}" stroke-linejoin="round"/>`);
function arrow(x1,y1,x2,y2,color=C.blue){line(x1,y1,x2,y2,color);const t=Math.atan2(y2-y1,x2-x1);let p=[[x2,y2],[x2-12*Math.cos(t-.45),y2-12*Math.sin(t-.45)],[x2-12*Math.cos(t+.45),y2-12*Math.sin(t+.45)]];a.push(`<polygon points="${p.map(p=>p.join(',')).join(' ')}" fill="${color}"/>`);}
function ground(x,y){line(x,y,x,y+18);line(x-20,y+18,x+20,y+18);line(x-13,y+26,x+13,y+26);line(x-6,y+34,x+6,y+34);}
function rh(x,y,w,label){line(x,y,x+18,y);rect(x+18,y-13,w-36,26,'white',C.line,0);line(x+w-18,y,x+w,y);txt(x+w/2,y-28,label,22,C.ink,500,'middle');}
function rv(x,y,h,label){line(x,y,x,y+18);rect(x-13,y+18,26,h-36,'white',C.line,0);line(x,y+h-18,x,y+h);txt(x+32,y+h/2+8,label,22);}
function start(id,title,sub){a=[];rect(0,0,1600,1000,'white','white',0);rect(0,0,1600,128,C.bg,C.bg,0);txt(60,49,`HÌNH ${id}  /  HỆ THỐNG CHỐNG TRỘM ESP32`,19,C.blue,700);txt(60,94,title,34,C.ink,700);txt(60,166,sub,22,C.muted);}
const figures=[];
function end(file,caption,source){line(60,903,1540,903,'#d1dce7',2);txt(60,938,caption,20,C.muted);txt(60,971,source,17,C.muted);const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1000" viewBox="0 0 1600 1000"><g font-family="Arial, Segoe UI, sans-serif">${a.join('')}</g></svg>`;fs.writeFileSync(path.join(out,file+'.svg'),svg);fs.writeFileSync(path.join(out,file+'.png'),new Resvg(svg,{fitTo:{mode:'width',value:3200},font:{loadSystemFonts:true,defaultFontFamily:'Arial'}}).render().asPng());figures.push({file,caption,source});}

start('3.2','Sơ đồ kết nối theo firmware','Các đường bên dưới biểu diễn tín hiệu; nguồn và GND được ghi riêng cho từng khối.');
rect(630,225,340,595,'#edf4fb','#8dafcf');txt(800,272,'ESP32',36,C.blue,700,'middle');txt(800,308,'DOIT DevKit V1',23,C.ink,500,'middle');txt(800,342,'Logic GPIO: 3,3 V',20,C.muted,400,'middle');
const left=[['PIR HC-SR501',`OUT → GPIO${pin('PIR')}`,'VCC 5 V • GND chung'],['HC-SR04',`TRIG ← GPIO${pin('US_TRIG')}` ,`ECHO → 1 kΩ / 2 kΩ → GPIO${pin('US_ECHO')}`],['Công tắc ARM',`GPIO${pin('SWITCH_ARM')} ↔ GND`,'INPUT_PULLUP • LOW = ARM'],['Nút Exit',`GPIO${pin('BUTTON_EXIT')} ↔ GND`,'INPUT_PULLUP • nhấn = LOW']];
left.forEach((r,i)=>{let y=220+i*155;rect(60,y,470,130);txt(83,y+36,r[0],26,C.ink,700);txt(83,y+72,r[1],23,C.blue,600);txt(83,y+106,r[2],20,C.muted);arrow(530,y+65,630,y+65);});
const right=[['LCD 1602 + I2C',`SDA GPIO${pin('I2C_SDA')} • SCL GPIO${pin('I2C_SCL')}`,'VCC 5 V • GND chung • địa chỉ 0x27'],['Servo SG90',`PWM GPIO${pin('SERVO')} • 50 Hz`,'VCC 5 V • GND chung'],['LED đỏ / LED xanh',`GPIO${pin('LED_ALARM')} / GPIO${pin('LED_ARMED')} → tầng A1015`,'LOW = sáng • LED xanh = cửa mở'],['Buzzer tích cực',`Điều khiển GPIO${pin('BUZZER')}`,'Cực (−) → GND • HIGH = bật']];
right.forEach((r,i)=>{let y=220+i*155;rect(1070,y,470,130);txt(1093,y+36,r[0],26,C.ink,700);txt(1093,y+72,r[1],22,C.blue,600);txt(1093,y+106,r[2],19,C.muted);arrow(970,y+65,1070,y+65);});
txt(800,414,'Nguồn 5 V',25,C.red,600,'middle');txt(800,454,'VIN / USB',22,C.ink,400,'middle');txt(800,518,'GND dùng chung',25,C.ink,600,'middle');txt(800,578,'GPIO25: dự phòng',22,C.muted,400,'middle');txt(800,615,'Relay chưa được',21,C.muted,400,'middle');txt(800,648,'firmware điều khiển',21,C.muted,400,'middle');txt(800,724,'Echo: xem Hình 4.10',20,C.blue,400,'middle');
end('Hinh_3_2_so_do_ket_noi','Sơ đồ dựng từ mã nguồn; chưa xác nhận dây nối và tầng công suất trên mạch thật.','Nguồn: include/Config.h; src/main.cpp (GPIO, INPUT_PULLUP, INVERT_LEDS, actuatorTask), firmware 401d3a2.');

start('4.1','Pinout DOIT ESP32 DevKit V1 — 30 chân','Nhìn từ mặt linh kiện; ăng-ten ở trên, cổng USB ở dưới. Board theo platformio.ini.');
rect(650,220,300,600,'#243b4e','#243b4e',20);rect(685,240,230,105,'#263b32','#6c9271',4);poly([[704,315],[704,260],[733,260],[733,300],[765,300],[765,260],[799,260],[799,300],[835,300],[835,260],[890,260]],'#d4b263',6);rect(687,380,226,225,'#d9e1e6','#acb8c3',3);txt(800,461,'ESP-WROOM-32',22,C.ink,600,'middle');txt(800,514,'Wi-Fi / Bluetooth',19,C.muted,400,'middle');rect(748,755,104,80,'#a9b4bf','#8393a3',4);txt(800,801,'USB',24,C.ink,700,'middle');
const lp=['EN','VP / GPIO36','VN / GPIO39','GPIO34','GPIO35','GPIO32','GPIO33','GPIO25','GPIO26','GPIO27','GPIO14','GPIO12','GPIO13','GND','VIN (5 V)'];
const rp=['GPIO23','GPIO22','TX0 / GPIO1','RX0 / GPIO3','GPIO21','GPIO19','GPIO18','GPIO5','TX2 / GPIO17','RX2 / GPIO16','GPIO4','GPIO2','GPIO15','GND','3V3'];
const uses={GPIO32:'LED đỏ',GPIO33:'LED xanh / cửa mở',GPIO26:'Công tắc ARM',GPIO27:'Nút Exit',GPIO13:'PIR OUT',GPIO23:'Buzzer',GPIO22:'I2C SCL',GPIO21:'I2C SDA',GPIO19:'Servo PWM',GPIO18:'Echo qua chia áp',GPIO5:'Sonar TRIG',GPIO25:'Dự phòng relay'};
lp.forEach((s,i)=>{let y=244+i*38;let u=uses[s];let color=u?(s==='GPIO25'?C.muted:C.blue):C.muted;circ(650,y,6,'#d4b263');line(520,y,644,y,color,2);txt(507,y+7,s,22,color,u?700:400,'end');if(u)txt(65,y+7,u,22,color,500);});
rp.forEach((s,i)=>{let y=244+i*38;let u=uses[s];let color=u?C.blue:C.muted;circ(950,y,6,'#d4b263');line(956,y,1080,y,color,2);txt(1093,y+7,s,22,color,u?700:400);if(u)txt(1350,y+7,u,21,color,500);});
txt(800,871,'Sơ đồ chân minh họa; kiểm tra nhãn in trên board thật trước khi lắp.',22,C.muted,400,'middle');
end('Hinh_4_1_pinout_ESP32_DOIT','Chân dùng trong project tô xanh; GPIO25 là cấu hình dự phòng. Không phải ảnh board thật.','Nguồn pinout: Wokwi esp32-devkit-v1-element.ts (github.com/wokwi/wokwi-elements); GPIO sử dụng: include/Config.h.');

start('4.2','PIR HC-SR501 — sơ đồ tín hiệu','Minh họa kết nối chức năng; không suy ra thứ tự chân vật lý từ hình này.');
rect(150,260,470,470,'#e8f2f1','#a9cfca');circ(385,445,130,'#fff','#b8c8cc');circ(385,445,95,'#f1f4f5','#d3dce0');txt(385,665,'HC-SR501',30,C.ink,700,'middle');
[['VCC','5 V',C.red],['OUT',`GPIO${pin('PIR')} • mức logic 3,3 V`,C.blue],['GND','GND chung',C.ink]].forEach((r,i)=>{let y=335+i*135;txt(675,y-18,r[0],24,r[2],700);arrow(620,y,945,y,r[2]);rect(980,y-45,460,85);txt(1005,y+9,r[1],26,r[2],600);});
txt(800,824,'Firmware bỏ qua PIR trong 30 giây đầu sau khi khởi động.',25,C.muted,500,'middle');
end('Hinh_4_2_so_do_chan_PIR','Phần sơ đồ bổ sung cho Hình 4.2; vẫn cần ảnh cảm biến thật, chân và biến trở.','Nguồn: include/Config.h (PIN_PIR, PIR_WARMUP_MS); diagram.json (nguồn cảm biến).');

start('4.3','HC-SR04 — sơ đồ chân và giản đồ xung','Giản đồ nguyên lý, không phải tín hiệu đo bằng máy hiện sóng; các đoạn không cùng tỷ lệ thời gian.');
rect(70,225,410,315,'#e9f3fb','#adc9df');circ(178,330,64,'#d8e0e5','#97aab8');circ(370,330,64,'#d8e0e5','#97aab8');txt(275,438,'HC-SR04',28,C.blue,700,'middle');['VCC','TRIG','ECHO','GND'].forEach((s,i)=>{let x=111+i*100;line(x,475,x,510);txt(x,465,s,19,C.ink,600,'middle');});
txt(80,600,'VCC → 5 V; GND → GND chung',22);txt(80,646,`TRIG ← GPIO${pin('US_TRIG')} (xung 10 µs)`,22,C.blue);txt(80,692,`ECHO → chia áp → GPIO${pin('US_ECHO')}`,22,C.blue);txt(80,770,'Chu kỳ đọc trong firmware: 200 ms',21,C.muted);txt(80,810,'Chờ Echo tối đa: 25 ms',21,C.muted);
const x0=760,x1=1500;txt(570,305,'TRIG',24,C.ink,700);poly([[x0,320],[820,320],[820,265],[885,265],[885,320],[x1,320]],C.blue,4);txt(852,238,'10 µs',22,C.blue,600,'middle');
txt(565,465,'Siêu âm',24,C.ink,700);let burst=[[x0,480],[930,480]];for(let i=0;i<8;i++){let x=930+i*20;burst.push([x,440],[x+10,440],[x+10,480],[x+20,480]);}burst.push([x1,480]);poly(burst,C.gold,3);txt(1005,405,'8 chu kỳ / 40 kHz',22,C.gold,600,'middle');
txt(570,628,'ECHO',24,C.ink,700);poly([[x0,650],[930,650],[930,590],[1360,590],[1360,650],[x1,650]],C.green,4);arrow(930,700,1360,700,C.green);arrow(1360,700,930,700,C.green);txt(1145,748,'Δt = độ rộng mức HIGH',24,C.green,600,'middle');
rect(650,790,850,75,C.bg,C.bg);txt(1075,838,'d (cm) = Δt (µs) × 0,0343 / 2',29,C.blue,700,'middle');
end('Hinh_4_3_HCSR04_gian_do_xung','Hình vẽ minh họa module và nguyên lý thời gian; vẫn cần ảnh module thực tế.','Nguồn: ELECFreaks, HC-SR04 datasheet (SparkFun HCSR04.pdf), tr. 1–3; src/main.cpp: readDistanceCm().');

start('4.6','Relay một kênh — nguyên lý tiếp điểm','PHƯƠNG ÁN DỰ PHÒNG • Firmware chính hiện không khởi tạo hay điều khiển GPIO25 / relay.');
function contact(x,y,on){rect(x,y,610,400);txt(x+305,y+48,on?'Cuộn hút được kích':'Cuộn hút nghỉ',27,C.ink,700,'middle');let cx=x+130,cy=y+230;line(x+55,cy,cx,cy);circ(cx,cy,7,'white',C.line);txt(x+54,cy-26,'COM',22,C.ink,700);let ex=x+425,ny=cy-65,oy=cy+70;circ(ex,ny,7,'white',C.line);circ(ex,oy,7,'white',C.line);line(ex+7,ny,x+540,ny);line(ex+7,oy,x+540,oy);txt(x+485,ny-22,'NC',23,C.ink,700);txt(x+485,oy+38,'NO',23,C.ink,700);line(cx+6,cy,ex-8,on?oy:ny,on?C.blue:C.line,5);txt(x+305,y+350,on?'COM nối NO; COM hở NC':'COM nối NC; COM hở NO',24,on?C.blue:C.muted,600,'middle');}
contact(140,290,false);contact(850,290,true);txt(800,795,'Sơ đồ tiếp điểm SPDT; không biểu diễn relay đang tham gia vận hành.',26,C.muted,500,'middle');
end('Hinh_4_6_so_do_tiep_diem_relay','Phần sơ đồ cho Hình 4.6; cần bổ sung ảnh module nếu báo cáo vẫn mô tả linh kiện dự phòng.','Nguồn: nguyên lý tiếp điểm SPDT; đối chiếu include/Config.h và src/main.cpp (không có điều khiển relay trong firmware chính).');

start('4.8','LED / A1015 — nguyên lý điều khiển mức LOW','SƠ ĐỒ THAM KHẢO • Cần đối chiếu nguồn, điện trở base và số nhánh LED với mạch thật.');
function ledStage(x,label,gpio,color){rect(x,225,690,530);txt(x+345,270,label,28,color,700,'middle');txt(x+380,316,'3,3 V (minh họa)',22,C.red,600,'middle');line(x+380,330,x+380,380,C.red);circ(x+380,430,56,'none',C.line);line(x+350,398,x+350,460,C.ink,4);line(x+350,410,x+380,380,C.ink);line(x+350,447,x+380,480,C.ink);arrow(x+374,387,x+359,402,C.ink);txt(x+445,435,'A1015',23,C.ink,600);txt(x+409,385,'E',19);txt(x+409,486,'C',19);txt(x+316,388,'B',19);line(x+380,480,x+380,520);rv(x+380,520,90,'220 Ω / nhánh');line(x+380,610,x+380,635);a.push(`<polygon points="${x+362},635 ${x+398},635 ${x+380},663" fill="none" stroke="${color}" stroke-width="3"/>`);line(x+362,667,x+398,667,color);line(x+380,667,x+380,690);ground(x+380,690);arrow(x+410,636,x+435,611,color);arrow(x+419,654,x+444,629,color);txt(x+45,390,`GPIO${gpio}`,24,C.blue,700);line(x+45,430,x+92,430,C.blue);rh(x+92,430,150,'R_B *');line(x+242,430,x+350,430,C.blue);txt(x+40,586,'* R_B: theo mạch thực tế',20,C.muted);txt(x+40,627,'GPIO LOW → transistor dẫn',20,C.muted);txt(x+40,666,'GPIO HIGH → transistor tắt',20,C.muted);}
ledStage(60,'LED đỏ — cảnh báo',pin('LED_ALARM'),C.red);ledStage(850,'LED xanh — cửa mở',pin('LED_ARMED'),C.green);txt(800,820,'Ký hiệu E / B / C là chức năng điện; không chỉ thứ tự chân vỏ TO-92.',23,C.muted,500,'middle');txt(800,863,'Phần chắc chắn từ firmware: INVERT_LEDS = true; LED xanh sáng khi !doorLocked.',22,C.blue,600,'middle');
end('Hinh_4_8_nguyen_ly_LED_A1015','Minh họa nguyên lý PNP ở nguồn 3,3 V; không khẳng định đây là sơ đồ mạch nhóm đã lắp.','Nguồn logic: src/main.cpp, INVERT_LEDS, setLedAlarmPin(), setLedArmedPin(), actuatorTask(); giá trị 220 Ω: báo cáo.');

start('4.9','Nút Exit và công tắc ARM/DISARM','Hai đầu vào dùng điện trở kéo lên bên trong ESP32 (INPUT_PULLUP).');
function pullup(x,gpio,label,isSwitch){rect(x,230,690,570);txt(x+345,278,label,28,C.ink,700,'middle');txt(x+345,329,'3,3 V',23,C.red,600,'middle');rv(x+345,350,120,'R kéo lên nội');line(x+345,470,x+345,559);circ(x+345,520);line(x+80,520,x+345,520,C.blue);txt(x+70,491,`GPIO${gpio}`,25,C.blue,700);circ(x+345,565,6,'white',C.line);circ(x+345,660,6,'white',C.line);line(x+345,571,x+390,632,C.ink,4);line(x+345,666,x+345,710);ground(x+345,710);txt(x+425,610,isSwitch?'SW ARM':'Nút Exit',22);if(!isSwitch){line(x+405,585,x+405,635);line(x+405,610,x+389,610);}txt(x+45,757,isSwitch?'Đóng xuống GND = ARM; hở = DISARM':'Nhấn xuống GND = yêu cầu mở cửa',21,C.muted);}
pullup(60,pin('BUTTON_EXIT'),'Exit Button',false);pullup(850,pin('SWITCH_ARM'),'Công tắc ARM/DISARM',true);txt(800,859,'Với công tắc 3 chân: chân giữa → GPIO26; một chân ngoài → GND; chân còn lại để hở.',22,C.muted,400,'middle');
end('Hinh_4_9_so_do_Exit_ARM','Sơ đồ kết nối chức năng; không thay thế ảnh vị trí nút và công tắc trên mô hình thật.','Nguồn: include/Config.h; src/main.cpp (pinMode INPUT_PULLUP, sensorTask và trạng thái switch LOW = ARM).');

start('4.10','Cầu chia áp Echo: 1 kΩ / 2 kΩ','Hạ mức Echo của HC-SR04 trước khi đưa vào đầu vào GPIO18 của ESP32.');
rect(80,270,335,250,'#e9f3fb','#adc9df');txt(247,330,'HC-SR04',32,C.blue,700,'middle');txt(247,385,'ECHO',27,C.ink,600,'middle');txt(247,438,'HIGH ≈ 5 V',25,C.red,600,'middle');line(415,410,525,410,C.green,4);rh(525,410,260,'R1 = 1 kΩ');line(785,410,925,410,C.green,4);circ(925,410,7,C.green);arrow(925,410,1220,410,C.green);rv(925,480,175,'R2 = 2 kΩ');line(925,410,925,480,C.green,4);line(925,655,925,700);ground(925,700);rect(1220,270,300,250,'#edf4fb','#adc9df');txt(1370,330,'ESP32',32,C.blue,700,'middle');txt(1370,385,`GPIO${pin('US_ECHO')}`,29,C.ink,600,'middle');txt(1370,438,'HIGH ≈ 3,33 V',24,C.green,600,'middle');
txt(1150,590,'Điểm lấy tín hiệu',24,C.green,600);txt(1150,631,'nằm giữa R1 và R2',24,C.green,600);txt(800,775,'Vout = Vin × R2 / (R1 + R2) = 5 × 2 / (1 + 2) ≈ 3,33 V',29,C.blue,600,'middle');txt(800,840,'GND của HC-SR04 và ESP32 phải nối chung.',25,C.muted,500,'middle');
end('Hinh_4_10_cau_chia_ap_Echo','Điện áp tính với điện trở lý tưởng và Vin = 5 V; đây là sơ đồ nguyên lý, không phải số đo thực tế.','Nguồn: include/Config.h (PIN_US_ECHO = 18); diagram.json (r_div1 = 1000 Ω, r_div2 = 2000 Ω); công thức chia áp.');

const rawScreenshot = path.join(out,'Hinh_5_2_Wokwi_editor_goc.jpg');
if (fs.existsSync(rawScreenshot)) {
  start('5.2','Toàn bộ sơ đồ trong Wokwi Diagram Editor','Ảnh chụp trình soạn sơ đồ • Community License đã nhận • Chưa chạy mô phỏng.');
  // Keep the Wokwi header, its license status, and the entire circuit. Remove only empty desktop margins.
  a.push(`<svg x="60" y="182" width="1480" height="714" viewBox="492 67 1576 760"><image width="2560" height="1440" href="data:image/jpeg;base64,${fs.readFileSync(rawScreenshot).toString('base64')}"/></svg>`);
  end('Hinh_5_2_so_do_Wokwi','Mô phỏng dùng LED mắc hút dòng để tương đương logic LOW của tầng PNP; chưa xác nhận mạch thật.','Nguồn: chụp Wokwi trong VS Code ngày 11/12/2026 (UTC+7); diagram.json đã đối chiếu GPIO với firmware 401d3a2.');
}

fs.writeFileSync(path.join(out,'danh-muc.json'),JSON.stringify(figures,null,2)+'\n');
fs.writeFileSync(path.join(out,'index.html'),`<!doctype html><html lang="vi"><meta charset="utf-8"><title>Ảnh sơ đồ báo cáo ESP32</title><style>body{font:17px Arial;margin:32px auto;max-width:1200px;color:#15283b;background:#f3f6fa}article{background:white;padding:22px;margin:28px 0;border-radius:12px}img{width:100%;height:auto}p{line-height:1.5}a{color:#1967a5}</style><h1>Ảnh sơ đồ báo cáo ESP32</h1><p>Xuất ngày 11/12/2026 • Firmware 401d3a2 • PNG 3200 × 2000 và SVG. Sơ đồ minh họa không thay thế ảnh phần cứng hay kết quả đo thực nghiệm.</p>${figures.map(f=>`<article><h2>${f.file.replaceAll('_',' ')}</h2><a href="${f.file}.png">PNG</a> · <a href="${f.file}.svg">SVG</a><img src="${f.file}.png" loading="lazy"><p>${esc(f.caption)}</p><p>${esc(f.source)}</p></article>`).join('')}</html>`);
console.log(`Exported ${figures.length} figures to ${out}`);
let thumbs=figures.map((f,i)=>{let x=(i%3)*800,y=Math.floor(i/3)*535;return `<image x="${x}" y="${y}" width="800" height="500" href="data:image/png;base64,${fs.readFileSync(path.join(out,f.file+'.png')).toString('base64')}"/><text x="${x+20}" y="${y+525}" font-family="Arial" font-size="18" fill="#15283b">${f.file}</text>`;}).join('');
fs.writeFileSync(path.join(out,'Tong_hop_so_do.png'),new Resvg(`<svg xmlns="http://www.w3.org/2000/svg" width="2400" height="1605"><rect width="2400" height="1605" fill="white"/>${thumbs}</svg>`,{font:{loadSystemFonts:true}}).render().asPng());
