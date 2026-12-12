# Sổ tay use case hệ thống chống trộm ESP32

Cập nhật 11/12/2026 theo commit `401d3a2`. 28 use case. Kiểm tra mã nguồn; chưa thử thiết bị/dịch vụ thật.

S1: src/main.cpp. S2: include/Config.h. S3–S9: tài liệu/nguồn web, Firebase và backup được ghi trong bản Word. S10: thông tin triển khai Logic App do nhóm cung cấp. S11: commit 401d3a2 và include/secrets.h.example.


## Hướng dẫn demo bằng code (bổ sung 12/12/2026)

Các đoạn dưới đây là **trích nguyên văn từ mã nguồn local tại commit `fc96844`**, không cần ảnh chụp. Mỗi use case ghi file, hàm/khối và khoảng dòng để mở đúng text scope trong VS Code. Số dòng là mốc tại lần bổ sung; nếu mã thay đổi, tìm theo tên hàm. Các đoạn trích một phần nhánh/hàm không dùng như chương trình độc lập.

**Cách trình bày:** mở file → tìm tên hàm → chọn khoảng dòng được ghi → giải thích đầu vào, điều kiện và kết quả mong đợi. Các con số trong code là giá trị cấu hình hiện tại, không phải giới hạn bất biến hoặc số đo thực nghiệm.

**Ưu tiên khi không có thiết bị:** UC02 (đăng nhập) → UC04 (tổng quan) → UC13–UC14 (cấu hình/lịch) → UC16 và UC19 (nhật ký). Có thể mở code song song với web local tại `http://127.0.0.1:5173/` sau khi chạy `cd web` và `npm run dev`. Nếu ESP32 Offline, dùng dữ liệu đã lưu và giải thích code; không khẳng định chốt/còi đã phản hồi. Nếu thiếu tài khoản/key, chỉ đọc code và dùng ảnh đã có trong slide.

**Phần chỉ đọc code khi thiếu thiết bị/dịch vụ:** firmware UC01, UC07–UC11; backup UC21; email/Telegram UC23–UC28. Không cần gửi lệnh từ xa, chạy workflow hay xóa nhật ký để chứng minh đoạn code. Đặc biệt UC20 là thao tác xóa dữ liệu, không nằm trong kịch bản demo web thông thường.

## UC01 — Khởi động và khôi phục cấu hình

**Mục đích:** Đưa thiết bị vào trạng thái sẵn sàng sau khi cấp nguồn hoặc khởi động lại.

**Tác nhân:** Người vận hành; hệ thống ESP32 tự xử lý.

**Điều kiện trước:** Có mạch, nguồn và firmware; cấu hình Wi-Fi/Firebase đã được nạp.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Cấp nguồn; khởi tạo chân cảm biến, còi, LED, LCD và servo. | ESP32; LCD 1602; servo SG90 |
| 2 | Đọc ngưỡng đã lưu trong NVS; nếu giá trị không hợp lệ, dùng 12 cm. Đọc vị trí công tắc để xác định ARM/DISARM ban đầu. | ESP32; bộ nhớ NVS; công tắc GPIO26 |
| 3 | Chớp LED và bíp còi ngắn để kiểm tra đầu ra; khởi tạo các tác vụ riêng cho cảm biến, đầu ra, servo và mạng. | LED; buzzer; FreeRTOS |
| 4 | Kết nối Wi-Fi, đồng bộ thời gian NTP và bắt đầu trao đổi với Firebase. Chờ quá 30 giây warm-up trước khi cho phép báo động xâm nhập. | Wi-Fi; NTP; Firebase RTDB; PIR |

**Kết quả:** Thiết bị có ngưỡng hoạt động và chế độ ban đầu; tác vụ tại chỗ và tác vụ mạng được tách riêng.

**Ngoại lệ và lưu ý:** g.doorLocked được đặt true khi boot, nhưng setup không phát lệnh xoay servo về khóa. Không dùng biến này để khẳng định chốt cơ khí đã khóa. Mất mạng không ngăn task cảm biến chạy.

**Điều kiện demo:** Cần ESP32; có thể nhờ thành viên ở xa cấp nguồn và quay video.

**Câu trình bày:** Khởi động lại vẫn nhớ ngưỡng, nhưng chế độ bảo vệ ban đầu lấy từ công tắc vật lý.

**Code demo — text scope:**

**File:** [src/main.cpp](src/main.cpp#L1007)

**Phạm vi:** `setup() — đọc NVS và công tắc lúc boot`, dòng **1007–1018**.

```cpp
// Đọc trạng thái từ Flash NVS
prefs.begin("chongtrom", false);
g.thresholdCm = prefs.getUShort("thr", 12);
if (g.thresholdCm < Config::MIN_THRESHOLD_CM || g.thresholdCm > Config::MAX_THRESHOLD_CM) {
    g.thresholdCm = 12;
    prefs.putUShort("thr", 12);
}

// ĐỌC VỊ TRÍ CÔNG TẮC GẠT D26 LÚC BOOT:
const bool switchBoot = (digitalRead(Config::PIN_SWITCH_ARM) == LOW);
g.armed = switchBoot;
g.doorLocked = true; // Luôn đóng chốt ban đầu
```

**Ý cần trình bày:** Ngưỡng được khôi phục từ NVS; doorLocked là biến phần mềm, chưa chứng minh servo đã xoay.

**Nguồn đối chiếu:** S1, S2

## UC02 — Đăng nhập quản trị

**Mục đích:** Xác thực người sử dụng trước khi đọc dữ liệu và gửi lệnh.

**Tác nhân:** Người quản trị/người thuyết trình có tài khoản được cấp.

**Điều kiện trước:** Có Internet và tài khoản email/mật khẩu Firebase Authentication hợp lệ.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Mở dashboard và chọn Đăng nhập. | Trình duyệt; Firebase Hosting |
| 2 | Nhập email, mật khẩu và gửi biểu mẫu. Không dùng địa chỉ gợi ý như một tài khoản đã có sẵn. | LoginModal; trình duyệt |
| 3 | Gửi thông tin cho Firebase Authentication; nhận phiên người dùng khi xác thực thành công. | Firebase Authentication |
| 4 | Đăng ký các luồng dữ liệu telemetry, cảnh báo, cấu hình, lịch và audit; đóng hộp đăng nhập. | React App; Firebase RTDB |

**Kết quả:** Dashboard bắt đầu hiển thị dữ liệu theo quyền của tài khoản; thao tác đăng nhập được thử ghi vào audit.

**Ngoại lệ và lưu ý:** Sai thông tin hoặc mất mạng: hiển thị lỗi và không xác lập phiên mới. Rules hiện kiểm tra auth != null, chưa phân vai trò admin/operator/viewer theo từng UID.

**Điều kiện demo:** Có thể demo trên web dù ESP32 đang Offline.

**Câu trình bày:** Tài khoản dùng để xác thực; Firebase config không phải tài khoản đăng nhập.

**Code demo — text scope:**

**File:** [web/src/lib/firebaseClient.ts](web/src/lib/firebaseClient.ts#L59)

**Phạm vi:** `FirebaseClient.login()`, dòng **59–64**.

```typescript
public static async login(email: string, pass: string): Promise<User> {
  const res = await signInWithEmailAndPassword(auth, email, pass);
  await this.logAudit(email, "UPDATE_CONFIG", "Quản trị viên đăng nhập hệ thống");
  return res.user;
}

```

**Ý cần trình bày:** signInWithEmailAndPassword xác thực trước khi ghi audit; cấu hình Firebase không phải tài khoản đăng nhập.

**Nguồn đối chiếu:** S3, S4, S7

## UC03 — Đăng xuất khỏi dashboard

**Mục đích:** Kết thúc phiên xác thực và dừng các listener đang theo dõi dữ liệu.

**Tác nhân:** Người dùng đã đăng nhập.

**Điều kiện trước:** Đang có phiên Firebase Authentication.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Chọn Đăng xuất ở thanh đầu trang. | Trình duyệt; Header |
| 2 | Thử ghi một dòng audit rồi gọi signOut để kết thúc phiên. | Firebase RTDB; Firebase Authentication |
| 3 | Hủy các listener; xóa telemetry, danh sách sự cố và audit đang hiển thị theo nhánh xử lý đăng xuất. | React App |
| 4 | Hiển thị lại yêu cầu đăng nhập. Thiết bị vẫn giữ chế độ vận hành của nó. | Web dashboard; ESP32 |

**Kết quả:** Phiên bị kết thúc; người dùng cần đăng nhập lại để nhận dữ liệu mới.

**Ngoại lệ và lưu ý:** Đăng xuất không gửi DISARM và không tắt bảo vệ tại chỗ. Mã hiện chưa xóa toàn bộ state báo cáo/biểu đồ khỏi bộ nhớ giao diện; không mô tả là xóa sạch mọi dữ liệu đã tải.

**Điều kiện demo:** Demo trực tiếp được trên web; không cần thiết bị bên cạnh.

**Câu trình bày:** Thoát tài khoản web khác với tắt hệ thống chống trộm.

**Code demo — text scope:**

**File:** [web/src/lib/firebaseClient.ts](web/src/lib/firebaseClient.ts#L68)

**Phạm vi:** `FirebaseClient.logout()`, dòng **68–72**.

```typescript
public static async logout(): Promise<void> {
  const currentUser = auth.currentUser?.email || "Admin";
  await this.logAudit(currentUser, "UPDATE_CONFIG", "Quản trị viên đăng xuất hệ thống");
  await signOut(auth);
}
```

**Ý cần trình bày:** Đăng xuất phiên web không gửi DISARM tới thiết bị.

**Nguồn đối chiếu:** S3, S4

## UC04 — Giám sát trực tiếp và biểu đồ khoảng cách

**Mục đích:** Quan sát trạng thái bảo vệ, chốt, còi, cảm biến và chất lượng Wi-Fi.

**Tác nhân:** Người dùng đã đăng nhập; ESP32 là bên phát dữ liệu.

**Điều kiện trước:** ESP32 còn nguồn và có kết nối để dữ liệu trực tiếp được cập nhật.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | PIR và HC-SR04 được đọc theo nhịp 200 ms; LCD được cập nhật theo nhịp riêng 500 ms. | ESP32; PIR; HC-SR04; LCD |
| 2 | Kiểm tra biến động mỗi 1 giây; gửi telemetry khi trạng thái đổi hoặc khoảng cách lệch ít nhất 1 cm. Khi yên, gửi heartbeat 5 giây. | ESP32; Wi-Fi; HTTPS REST |
| 3 | Firebase lưu bản tin mới nhất; web nhận cập nhật qua SDK. | Firebase RTDB; React |
| 4 | Cập nhật 6 thẻ: ARM, chốt cửa, còi, PIR, khoảng cách và RSSI; cập nhật số giây từ bản tin mới nhất. | KpiCards; Header |
| 5 | Thêm điểm vào biểu đồ, giữ tối đa 100 điểm trong phiên; xem tooltip và so với đường ngưỡng. | DistanceChart; SVG trong trình duyệt |

**Kết quả:** Người dùng thấy trạng thái mới nhất trên web; người tại hiện trường xem được LCD và LED.

**Ngoại lệ và lưu ý:** Biểu đồ là dữ liệu phiên, không phải kho telemetry lịch sử. Nút Làm Mới hiện chỉ đặt lại mốc đếm tại web, không yêu cầu ESP32 gửi ngay; không dùng nút này chứng minh thiết bị đã Online.

**Điều kiện demo:** Nếu ESP32 ở xa vẫn Online thì demo trực tiếp được; nếu không, chỉ trình bày dữ liệu đã lưu.

**Câu trình bày:** Firebase là cầu nối realtime; số đo đến từ thiết bị, không phải từ giao diện tự sinh.

**Code demo — text scope:**

**File:** [web/src/lib/firebaseClient.ts](web/src/lib/firebaseClient.ts#L77)

**Phạm vi:** `FirebaseClient.subscribeTelemetry() — listener telemetry`, dòng **77–96**.

```typescript
public static subscribeTelemetry(callback: (data: TelemetryData) => void): () => void {
  const telemetryRef = ref(db, "security/telemetry");
  return onValue(telemetryRef, (snapshot) => {
    if (snapshot.exists()) {
      const val = snapshot.val();
      callback({
        deviceId: val.deviceId || "esp32-chongtrom-01",
        timestamp: val.ts ? new Date(val.ts).toISOString() : (val.timestamp || new Date().toISOString()),
        distanceCm: typeof val.distanceCm === "number" ? val.distanceCm : -1,
        pirDetected: Boolean(val.pirDetected ?? val.pir),
        armed: Boolean(val.armed),
        alarm: Boolean(val.alarm),
        doorLocked: Boolean(val.doorLocked),
        ip: val.ip,
        rssi: val.rssi,
        status: "ONLINE"
      });
    }
  });
}
```

**Ý cần trình bày:** onValue cập nhật giao diện khi dữ liệu thay đổi; đổi tên trường từ dữ liệu Firebase sang kiểu dùng trong React.

**Nguồn đối chiếu:** S1–S5

## UC05 — Bật bảo vệ ARM

**Mục đích:** Chuyển hệ thống sang chế độ phát hiện xâm nhập.

**Tác nhân:** Chủ nhà/người quản trị; có thể thao tác tại chỗ hoặc trên web.

**Điều kiện trước:** ESP32 có nguồn; thao tác web cần đăng nhập và kết nối thiết bị.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Gạt công tắc sang ARM tại chỗ, hoặc chọn Kích hoạt bảo vệ trên web. | Công tắc GPIO26 hoặc ControlPanel |
| 2 | Nếu dùng web: ghi armed=true, doorLocked=true và cmdId mới; đồng thời thử ghi audit. | Firebase RTDB; FirebaseClient |
| 3 | ESP32 đọc lệnh web mỗi 500 ms; công tắc được đọc trong task cảm biến. setArmed(true) đưa yêu cầu khóa vào queue. | ESP32; sensorTask; doorQueue |
| 4 | Servo xoay về 0° rồi ngắt PWM; telemetry phản ánh armed và doorLocked. | Servo SG90; ESP32; Firebase |
| 5 | Web kết thúc trạng thái chờ khi telemetry phù hợp; nếu quá 8 giây chưa phù hợp, báo chưa phản hồi. | ControlPanel; trình duyệt |

**Kết quả:** Logic bảo vệ được bật; báo động còn phụ thuộc warm-up, Exit Delay và hai cảm biến.

**Ngoại lệ và lưu ý:** LED xanh hiện báo cửa mở, không phải đèn báo ARM. Khi thiết bị Offline, ghi lệnh lên Firebase chưa chứng minh lệnh đã được chấp hành. Lệnh cmdId cũ ở lần đọc đầu sau boot bị bỏ qua.

**Điều kiện demo:** Cần ESP32 Online để xác nhận; thành viên ở xa có thể thao tác mạch.

**Câu trình bày:** ARM là bật cơ chế phát hiện, không đồng nghĩa còi luôn kêu.

**Code demo — text scope:**

**File:** [web/src/lib/firebaseClient.ts](web/src/lib/firebaseClient.ts#L240)

**Phạm vi:** `FirebaseClient.setArmed() — gọi với true`, dòng **240–251**.

```typescript
public static async setArmed(armed: boolean, userEmail?: string): Promise<void> {
  const controlRef = ref(db, "security/control");
  await update(controlRef, {
    armed,
    doorLocked: armed,
    cmdId: Date.now(),
    lastUpdated: Date.now()
  });
  if (userEmail) {
    await this.logAudit(userEmail, armed ? "ARM" : "DISARM", armed ? "Kích hoạt bảo vệ an ninh (ARM)" : "Giải trừ an ninh (DISARM)");
  }
}
```

**Ý cần trình bày:** Web ghi armed=true và doorLocked=true cùng cmdId. Ghi lệnh thành công chưa xác nhận thiết bị thực thi.

**Nguồn đối chiếu:** S1, S2, S3, S4

## UC06 — Tắt bảo vệ DISARM

**Mục đích:** Ngừng báo động xâm nhập và chuyển sang chế độ cửa tự đón khách.

**Tác nhân:** Chủ nhà/người quản trị.

**Điều kiện trước:** Thiết bị có nguồn; dùng web cần phiên đăng nhập và đường truyền.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Chọn Hủy bảo vệ trên web hoặc đổi công tắc vật lý sang DISARM. | ControlPanel hoặc công tắc GPIO26 |
| 2 | Web gửi armed=false và doorLocked=false kèm cmdId; công tắc gọi trực tiếp setArmed(false). | Firebase RTDB hoặc ESP32 |
| 3 | setArmed(false) xóa alarm và cờ đón khách, yêu cầu đưa chốt về khóa ban đầu. | ESP32; SharedState; doorQueue |
| 4 | Riêng lệnh từ web: trường doorLocked=false được xử lý sau setArmed nên có thêm yêu cầu mở chốt. | ESP32; servo SG90 |
| 5 | Đồng bộ trạng thái mới về web; từ đây PIR + sonar trong ngưỡng có thể kích hoạt cửa đón khách. | Firebase RTDB; dashboard; cảm biến |

**Kết quả:** armed=false và báo động được xóa; hành vi chốt ban đầu khác nhau giữa công tắc và web.

**Ngoại lệ và lưu ý:** DISARM bằng công tắc không có nghĩa giữ cửa mở. Web DISARM gửi kèm mở chốt. Không hứa tự khóa sau 2 giây cho mọi lệnh DISARM từ xa; timer khóa lại chỉ được đặt bởi các nhánh tương ứng.

**Điều kiện demo:** Cần ESP32 Online để quan sát trạng thái và cơ cấu chấp hành.

**Câu trình bày:** Tắt bảo vệ vẫn đo cảm biến và có thể tự mở cửa đón khách.

**Code demo — text scope:**

**File:** [src/main.cpp](src/main.cpp#L130)

**Phạm vi:** `setArmed() — nhánh DISARM và yêu cầu chốt`, dòng **130–142**.

```cpp
static void setArmed(bool armed) {
    portENTER_CRITICAL(&gMux);
    g.armed = armed;
    if (!armed) {
        g.alarm = false;            // DISARM lập tức ngắt còi hú và tắt báo động
        g.autoDoorGuestActive = false;
    }
    portEXIT_CRITICAL(&gMux);

    // Khi chuyển chế độ: luôn đưa chốt về trạng thái đóng an toàn ban đầu
    requestLockState(true);
    Serial.printf("[SYSTEM] Che do he thong: %s\n", armed ? "ARMED (BAT BAO VE)" : "DISARMED (CUA TU DONG THONG MINH)");
}
```

**Ý cần trình bày:** Hàm firmware đưa chốt về khóa ở cả hai chế độ; lệnh web còn gửi doorLocked=false sau đó nên có thể mở chốt.

**Nguồn đối chiếu:** S1, S4

## UC07 — Phát hiện và báo động xâm nhập

**Mục đích:** Phát hiện tiếp cận trong vùng bảo vệ, cảnh báo tại chỗ và tạo nhật ký.

**Tác nhân:** Người/vật thể trong vùng quét kích hoạt; ESP32 tự xử lý.

**Điều kiện trước:** ARM; quá 30 giây warm-up PIR; không trong Exit Delay; thiết bị có nguồn.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Đọc PIR và sonar; vật thể hợp lệ khi 2 cm ≤ khoảng cách ≤ ngưỡng hiện hành. Sonar cần xác nhận hai lần liên tiếp. | PIR HC-SR501; HC-SR04; ESP32 |
| 2 | Khi cả PIR và sonar cùng xác nhận, đặt alarm=true và nguồn sự cố PIR+SONAR. | sensorTask; SharedState |
| 3 | Bật còi và nhấp nháy LED đỏ 200 ms bật / 200 ms tắt; LCD chuyển sang cảnh báo. | Buzzer GPIO23; LED đỏ GPIO32; LCD |
| 4 | Đưa sự kiện vào hàng đợi; networkTask ghi Firebase, gửi Telegram và POST tới Logic App để gửi email khi có mạng. | FreeRTOS; Wi-Fi; Firebase; Telegram; Azure Logic Apps |
| 5 | Web nhận trạng thái/bản ghi mới, hiển thị cảnh báo và popup khi dữ liệu còn mới. | Dashboard; MotionAlertPopup |

**Kết quả:** Báo động tại chỗ hoạt động; nếu truyền được dữ liệu thì web có trạng thái và nhật ký tương ứng.

**Ngoại lệ và lưu ý:** Alarm được duy trì khi vật thể còn gần; xóa sau 8 giây ra khỏi vùng gần hoặc tối đa 30 giây/đợt. Mục tiêu còn đó có thể kích lại. PIR đơn lẻ không kích còi nhưng có thể tạo thông báo PASSBY. Đối chiếu UC23–UC24 cho các kênh thông báo.

**Điều kiện demo:** Cần cảm biến thật và thiết bị Online để demo xuyên suốt lên web.

**Câu trình bày:** Cảm biến kép phải cùng xác nhận mới hú còi; PIR đơn lẻ chỉ cảnh báo nhẹ tại chỗ.

**Code demo — text scope:**

**File:** [src/main.cpp](src/main.cpp#L283)

**Phạm vi:** `sensorTask() — xác nhận hai mẫu sonar`, dòng **283–293**.

```cpp
const bool objectDetected = (distVal >= 2.0f && distVal <= (float)g.thresholdCm);

// BỘ LỌC XÁC NHẬN 2 LẦN LIÊN TIẾP (~400ms):
// Triệt tiêu 100% các xung nhiễu mép nón sóng âm (như 4.3cm, 9.2cm khi tay lướt qua ở 14.9cm).
// Chỉ kích hoạt khi vật cản duy trì thực sự trong ngưỡng >= 400ms!
if (objectDetected) {
    if (sonarHitCount < 2) sonarHitCount++;
} else {
    sonarHitCount = 0;
}
const bool objectConfirmed = (sonarHitCount >= 2);
```

**Ý cần trình bày:** Chỉ tăng bộ đếm khi khoảng cách trong ngưỡng; chú thích khử nhiễu tuyệt đối là lời trong mã, chưa có đo lường chứng minh.

**File:** [src/main.cpp](src/main.cpp#L317)

**Phạm vi:** `sensorTask() — nhánh ARM kích alarm`, dòng **317–326**.

```cpp
else {
    const bool exitDelayActive = (now < g.exitDelayUntilMs);
    const bool intruderDetected = (pirVal && objectConfirmed); // BẮT BUỘC ĐỦ CẢ 2 ĐIỀU KIỆN & XÁC NHẬN 2 LẦN!

    if (!g.alarm && warmupDone && !exitDelayActive && intruderDetected) {
        alertSource = "PIR+SONAR";
        g.alarm = true;
        g.alarmSinceMs = now;
        lastIntruderSeenMs = now;
    }
```

**Ý cần trình bày:** Cần PIR và sonar xác nhận, qua warm-up và hết Exit Delay. Các thời gian/ngưỡng là cấu hình có thể thay đổi.

**Nguồn đối chiếu:** S1, S2, S5

## UC08 — Cửa tự động đón khách

**Mục đích:** Tự mở chốt khi khách tiếp cận trong chế độ không bảo vệ.

**Tác nhân:** Khách là tác nhân kích hoạt; ESP32 vận hành tự động.

**Điều kiện trước:** DISARM; cảm biến và servo hoạt động; thiết bị có nguồn.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Khách tiếp cận để PIR phát hiện và sonar đo được vật thể trong ngưỡng. | PIR; HC-SR04 |
| 2 | Nếu chốt đang khóa, gửi yêu cầu mở qua queue; đặt cờ cửa đang đón khách. | ESP32; doorQueue |
| 3 | Servo xoay đến 160°; LED xanh sáng khi phần mềm ghi nhận cửa mở; LCD hiển thị lời chào. | Servo SG90; LED xanh GPIO33; LCD |
| 4 | Mỗi lần vẫn phát hiện khách, gia hạn thời điểm khóa lại thêm 2 giây. | sensorTask; bộ đếm millis() |
| 5 | Sau lần phát hiện cuối khoảng 2 giây, yêu cầu khóa chốt về 0° và xóa cờ đón khách. | ESP32; servo; telemetry nếu có mạng |

**Kết quả:** Cửa mở khi có khách và tự đóng lại theo timer kể từ lần phát hiện cuối.

**Ngoại lệ và lưu ý:** Chỉ một cảm biến phát hiện thì không tự mở theo nhánh này. Khi vẫn có người trong vùng quét, timer liên tục gia hạn. Đây là cơ cấu mô hình, chưa có cảm biến chống kẹp/xác nhận chốt.

**Điều kiện demo:** Demo thực cần mạch; có thể trình bày qua video từ thành viên giữ thiết bị.

**Câu trình bày:** Trong DISARM, cùng bộ cảm biến được dùng để đón khách thay vì báo động.

**Code demo — text scope:**

**File:** [src/main.cpp](src/main.cpp#L305)

**Phạm vi:** `sensorTask() — nhánh DISARM đón khách`, dòng **305–313**.

```cpp
if (!g.armed) {
    if (objectConfirmed && pirVal) {
        if (g.doorLocked) {
            triggerGuestOpen = true;
        }
        g.autoRelockAtMs = now + Config::AUTO_RELOCK_DELAY_MS;
        g.autoDoorGuestActive = true;
    }
}
```

**Ý cần trình bày:** Khi cả hai cảm biến xác nhận thì đặt cờ mở khách và gia hạn mốc khóa lại, không chỉ dựa vào PIR.

**Nguồn đối chiếu:** S1, S2

## UC09 — Mở cửa bằng nút Exit và tự khóa lại

**Mục đích:** Cho người trong nhà ra ngoài và tạm tránh báo động do chính thao tác đi ra.

**Tác nhân:** Người trong nhà.

**Điều kiện trước:** Nút Exit GPIO27 và servo đã đấu; ESP32 có nguồn.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Bấm nút Exit; chương trình nhận mức LOW và xử lý chống dội phím 50 ms. | Exit Button; ESP32 |
| 2 | Xóa báo động hiện tại và yêu cầu mở chốt đến 160°. | sensorTask; doorQueue; servo |
| 3 | Đặt thời điểm tự khóa lại sau 2 giây. Nếu đang ARM, đặt Exit Delay 10 giây. | ESP32; bộ đếm thời gian |
| 4 | LCD hiển thị trạng thái/đếm ngược phù hợp; cửa khóa lại khi timer hết. | LCD; servo SG90 |
| 5 | Sau 10 giây hoãn, nếu còn ARM thì cảm biến tiếp tục được phép kích hoạt alarm. | PIR; sonar; ESP32 |

**Kết quả:** Người dùng có cửa mở tạm thời; hệ thống tự yêu cầu khóa và kết thúc thời gian hoãn.

**Ngoại lệ và lưu ý:** Exit không chuyển sang DISARM. Hai khoảng 2 giây khóa lại và 10 giây hoãn báo động bắt đầu từ lúc xử lý nút, không phải hai khoảng cộng dồn. Không cần Internet cho thao tác này.

**Điều kiện demo:** Cần thiết bị/nút thật; web chỉ quan sát phản hồi khi thiết bị Online.

**Câu trình bày:** Exit mở cửa tạm thời nhưng vẫn giữ chế độ bảo vệ sau thời gian hoãn.

**Code demo — text scope:**

**File:** [src/main.cpp](src/main.cpp#L234)

**Phạm vi:** `sensorTask() — xử lý nút Exit`, dòng **234–249**.

```cpp
const bool curBtn = digitalRead(Config::PIN_BUTTON_EXIT);
if (curBtn != lastBtnState && (now - lastBtnDebounceMs > Config::BUTTON_DEBOUNCE_MS)) {
    lastBtnDebounceMs = now;
    lastBtnState = curBtn;
    if (curBtn == LOW) {
        Serial.println("[BUTTON D27] Nguoi nha an nut Exit -> Mo chot cua & Tat bao dong!");
        silenceAlarm();          // Tắt còi ngay lập tức nếu đang hú
        requestLockState(false); // Mở toang chốt cửa 160 độ (Non-blocking)

        portENTER_CRITICAL(&gMux);
        g.autoRelockAtMs = now + Config::AUTO_RELOCK_DELAY_MS; // Tự động khóa lại sau 2s
        if (g.armed) {
            g.exitDelayUntilMs = now + Config::EXIT_DELAY_MS; // Hoãn báo động 10s để bước ra
        }
        portEXIT_CRITICAL(&gMux);
    }
```

**Ý cần trình bày:** Nhấn LOW: silenceAlarm, yêu cầu mở chốt và đặt lịch tự khóa; minh họa bằng code khi không có nút thật.

**Nguồn đối chiếu:** S1, S2

## UC10 — Khóa hoặc mở chốt từ xa

**Mục đích:** Điều khiển chốt cửa qua dashboard.

**Tác nhân:** Người dùng đã đăng nhập.

**Điều kiện trước:** Firebase kết nối; ESP32 Online để nhận và thi hành lệnh.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Chọn Mở khóa cửa hoặc Khóa chốt cửa; giao diện chuyển sang chờ phản hồi. | ControlPanel; trình duyệt |
| 2 | Ghi doorLocked theo lựa chọn, cmdId mới và thời điểm cập nhật; thử ghi audit. | Firebase RTDB; FirebaseClient |
| 3 | ESP32 phát hiện cmdId thay đổi, xử lý các trường control và gửi yêu cầu chốt vào queue. | ESP32; HTTP GET; doorQueue |
| 4 | Servo nhận góc 160° hoặc 0°, chờ 550 ms rồi detach PWM; trạng thái phần mềm được gửi về. | Servo SG90; ESP32; Firebase |
| 5 | Web thấy doorLocked phù hợp thì kết thúc chờ; quá 8 giây thì cảnh báo chưa phản hồi. | ControlPanel |

**Kết quả:** Có yêu cầu khóa/mở và phản hồi trạng thái phần mềm, nếu đường truyền hoạt động.

**Ngoại lệ và lưu ý:** Control được cập nhật từng phần; trường armed cũ vẫn có thể còn trong node và được xử lý lại khi cmdId đổi. Mở chốt từ web không tự tạo timer 2 giây cho mọi trường hợp. Phản hồi không đo được chốt cơ khí.

**Điều kiện demo:** Cần ESP32 Online; chụp thêm ảnh/video chốt nếu muốn chứng minh phần cứng.

**Câu trình bày:** Web gửi yêu cầu, ESP32 mới là bên điều khiển servo; ghi Firebase thành công chưa đủ để kết luận cửa đã mở.

**Code demo — text scope:**

**File:** [web/src/lib/firebaseClient.ts](web/src/lib/firebaseClient.ts#L256)

**Phạm vi:** `FirebaseClient.setLock()`, dòng **256–266**.

```typescript
public static async setLock(locked: boolean, userEmail?: string): Promise<void> {
  const controlRef = ref(db, "security/control");
  await update(controlRef, {
    doorLocked: locked,
    cmdId: Date.now(),
    lastUpdated: Date.now()
  });
  if (userEmail) {
    await this.logAudit(userEmail, locked ? "LOCK_DOOR" : "UNLOCK_DOOR", locked ? "Khóa chốt cửa an toàn (0°)" : "Mở chốt cửa thoát hiểm (160°)");
  }
}
```

**Ý cần trình bày:** Lệnh chốt độc lập armed. Không gửi thử lên thiết bị từ xa chỉ để đọc code.

**File:** [src/main.cpp](src/main.cpp#L105)

**Phạm vi:** `doorTask() — nhận queue, xoay và detach`, dòng **105–117**.

```cpp
for (;;) {
    if (xQueueReceive(doorQueue, &targetLocked, portMAX_DELAY) == pdTRUE) {
        // ĐIỀU KHIỂN SERVO TRỰC TIẾP TỪ NGUỒN HẠ ÁP 5V:
        // 1. Gắn chân PWM và phát xung điều khiển góc quay (600µs - 2400µs an toàn)
        servoLock.attach(Config::PIN_SERVO, Config::SERVO_MIN_US, Config::SERVO_MAX_US);
        servoLock.write(targetLocked ? Config::SERVO_LOCK_ANGLE : Config::SERVO_UNLOCK_ANGLE);
        vTaskDelay(pdMS_TO_TICKS(Config::SERVO_MOVE_TIME_MS));

        // 2. NGẮT XUNG PWM (DETACH) VÀ KÉO CHÂN TÍN HIỆU VỀ 0V
        // Tự động ngủ: triệt tiêu 100% rung giật, không nóng motor, không cần Rơ-le!
        servoLock.detach();
        pinMode(Config::PIN_SERVO, OUTPUT);
        digitalWrite(Config::PIN_SERVO, LOW);
```

**Ý cần trình bày:** detach ngắt PWM, không cắt nguồn VCC; comment tuyệt đối về rung/nóng chưa phải kết quả đo.

**Nguồn đối chiếu:** S1, S4, S5

## UC11 — Tắt báo động đang hoạt động

**Mục đích:** Dừng trạng thái alarm theo yêu cầu người dùng mà không bắt buộc tắt ARM.

**Tác nhân:** Người quản trị từ web hoặc người trong nhà dùng Exit.

**Điều kiện trước:** Có alarm để tắt; dùng web cần đăng nhập và ESP32 nhận được lệnh.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Trên web chọn Tắt còi báo động; nút chỉ xuất hiện khi telemetry báo alarm. Hoặc dùng nút Exit tại chỗ. | ControlPanel hoặc Exit Button |
| 2 | Web ghi silenceAlarm=true; Exit gọi silenceAlarm trực tiếp. | Firebase RTDB hoặc ESP32 |
| 3 | ESP32 xóa g.alarm và đặt exitDelayUntilMs thêm 10 giây; task đầu ra dừng còi. | ESP32; buzzer; LED đỏ |
| 4 | Nếu xử lý lệnh web, ESP32 PATCH cờ silenceAlarm về false để không giữ yêu cầu cũ. | ESP32; Firebase RTDB |
| 5 | Telemetry phản hồi alarm=false để web kết thúc chờ. Exit còn thực hiện mở cửa theo UC09. | Firebase; dashboard; servo nếu dùng Exit |

**Kết quả:** Đợt alarm đang chạy được xóa; armed không bị thay đổi bởi silenceAlarm.

**Ngoại lệ và lưu ý:** Sau 10 giây tạm hoãn, alarm có thể kích lại nếu còn điều kiện xâm nhập. Không dừng nhánh email/Telegram đứng gần hoặc đi ngang. Mute trên Header chỉ tắt âm thanh trình duyệt. Lệnh /silence có ở UC28.

**Điều kiện demo:** Cần thiết bị Online để chứng minh còi thật dừng; Mute web có thể trình bày riêng.

**Câu trình bày:** Tắt còi thiết bị, tắt tiếng web và DISARM là ba thao tác khác nhau.

**Code demo — text scope:**

**File:** [web/src/lib/firebaseClient.ts](web/src/lib/firebaseClient.ts#L271)

**Phạm vi:** `FirebaseClient.silenceAlarm()`, dòng **271–280**.

```typescript
public static async silenceAlarm(userEmail?: string): Promise<void> {
  const controlRef = ref(db, "security/control");
  await update(controlRef, {
    silenceAlarm: true,
    lastUpdated: Date.now()
  });
  if (userEmail) {
    await this.logAudit(userEmail, "SILENCE_ALARM", "Tắt còi báo động khẩn cấp");
  }
}
```

**Ý cần trình bày:** Web ghi yêu cầu tắt còi; khác thao tác tắt âm thanh trình duyệt.

**File:** [src/main.cpp](src/main.cpp#L144)

**Phạm vi:** `silenceAlarm() trên ESP32`, dòng **144–151**.

```cpp
static void silenceAlarm() {
    portENTER_CRITICAL(&gMux);
    g.alarm = false;
    // Tạm hoãn 10s sau khi tắt còi để không bị cảm biến kích hoạt hú lại ngay sau 200ms
    g.exitDelayUntilMs = millis() + Config::EXIT_DELAY_MS;
    portEXIT_CRITICAL(&gMux);
    Serial.println("[SYSTEM] Da tat coi bao dong (tam hoan bao dong 10s)");
}
```

**Ý cần trình bày:** Xóa alarm và tạo khoảng hoãn theo EXIT_DELAY_MS, không đổi armed.

**Nguồn đối chiếu:** S1, S4, S5

## UC12 — Popup chuyển động và bật/tắt âm thanh web

**Mục đích:** Thông báo chuyển động hoặc alarm ngay tại trình duyệt.

**Tác nhân:** Người quan sát dashboard; dữ liệu telemetry kích hoạt popup.

**Điều kiện trước:** Đã đăng nhập, telemetry mới; trình duyệt hỗ trợ Web Audio API.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Nhận telemetry; đóng popup nếu Offline và bỏ qua bản tin có tuổi lớn hơn 12 giây. | React App; MotionAlertPopup |
| 2 | Nếu alarm=true và đủ khoảng cách thông báo 4 giây, hiện popup xâm nhập và phát tiếng cảnh báo nếu không Mute. | Trình duyệt; Web Audio API |
| 3 | Nếu không alarm và PIR mới lên HIGH hoặc vẫn HIGH sau hơn 7 giây từ thông báo gần nhất, hiện popup người đi ngang và tiếng Ding-Dong. | PIR qua telemetry; trình duyệt |
| 4 | Thử tăng thống kê ngày; popup tự đóng sau 6 giây với alarm hoặc 4,5 giây với đi ngang. Có nút đóng thủ công. | Firebase RTDB; MotionAlertPopup |
| 5 | Bật/tắt âm thanh từ Header; thao tác chỉ thay đổi trạng thái Mute tại web. | Header; state React |

**Kết quả:** Người dùng thấy thông báo và nghe âm nếu trình duyệt cho phép.

**Ngoại lệ và lưu ý:** Không alarm thì PIR vẫn có thể tạo popup đi ngang dù đang ARM; không giới hạn riêng DISARM. Trình duyệt có thể chặn tự phát âm thanh trước khi có tương tác. Popup không phải thông báo đẩy khi đóng trang.

**Điều kiện demo:** Cần telemetry mới để popup tự xuất hiện; nút Mute không tạo ra sự kiện cảm biến.

**Câu trình bày:** Âm thanh này phát ở máy mở dashboard, độc lập với buzzer trên mạch.

**Code demo — text scope:**

**File:** [web/src/components/MotionAlertPopup.tsx](web/src/components/MotionAlertPopup.tsx#L98)

**Phạm vi:** `MotionAlertPopup — nhánh alarm trong useEffect`, dòng **98–111**.

```typescript
const now = Date.now();
const hasAlarm = telemetry.alarm === true;
const pirActive = telemetry.pirDetected === true;
const isPassing = (pirActive && !prevPirRef.current) || (pirActive && now - lastPopupTimeRef.current > 7000);
prevPirRef.current = pirActive;

// 1. TRƯỜNG HỢP ĐỘT NHẬP NGUY HIỂM (ALARM)
if (hasAlarm) {
  if (now - lastPopupTimeRef.current > 4000) {
    lastPopupTimeRef.current = now;
    if (!isMuted) playTone(true);

    const sensorType = telemetry.distanceCm > 0 && telemetry.distanceCm <= 15 ? "BOTH" : "PIR";
    FirebaseClient.recordDailyEvent("alert", sensorType, now);
```

**Ý cần trình bày:** isMuted chỉ chặn âm thanh web; recordDailyEvent vẫn được gọi trong nhánh này. Giá trị 15 trong phân loại sensor là logic đang có, không phải ngưỡng cấu hình thiết bị.

**Nguồn đối chiếu:** S3, S5

## UC13 — Chỉnh ngưỡng khoảng cách và lưu cấu hình

**Mục đích:** Điều chỉnh vùng tiếp cận kích hoạt báo động/cửa tự động.

**Tác nhân:** Người dùng đã đăng nhập.

**Điều kiện trước:** Có quyền ghi config; ESP32 kết nối để áp dụng ngưỡng mới.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Mở Cấu Hình và nhập ngưỡng trong khoảng 5–100 cm; có trường chu kỳ telemetry. | AdminConfigModal |
| 2 | Lưu cấu hình; web ghi thresholdCm, telemetryIntervalMs và thời điểm cập nhật. Sau đó lưu lịch trình trong cùng thao tác. | Firebase RTDB |
| 3 | Rules kiểm tra kiểu và giới hạn; giá trị không hợp lệ bị từ chối. | Firebase Database Rules |
| 4 | ESP32 đọc config theo nhịp 5 giây; áp dụng thresholdCm và ghi NVS khi ngưỡng thay đổi. | ESP32; NVS |
| 5 | Theo dõi threshold trong telemetry/đường ngưỡng và thử lại khoảng cách phù hợp. | Dashboard; HC-SR04; ESP32 |

**Kết quả:** Ngưỡng mới ảnh hưởng điều kiện phát hiện và còn sau khởi động lại khi NVS đã lưu.

**Ngoại lệ và lưu ý:** Firmware hiện chỉ đọc thresholdCm; đổi telemetryIntervalMs trên web chưa làm đổi nhịp gửi thực tế. Ghi config và schedule là hai lần ghi riêng: có thể thành công một phần. Lưu trên cloud chưa có nghĩa thiết bị đã áp dụng.

**Điều kiện demo:** Có thể lưu config trên web khi Offline nhưng cần ESP32 Online để chứng minh đã áp dụng.

**Câu trình bày:** Ngưỡng đang chạy mặc định là 12 cm; giá trị cấu hình cần được thiết bị đồng bộ mới có tác dụng.

**Code demo — text scope:**

**File:** [web/src/lib/firebaseClient.ts](web/src/lib/firebaseClient.ts#L285)

**Phạm vi:** `FirebaseClient.updateConfig()`, dòng **285–295**.

```typescript
public static async updateConfig(thresholdCm: number, telemetryIntervalMs: number, userEmail?: string): Promise<void> {
  const configRef = ref(db, "security/config");
  await update(configRef, {
    thresholdCm,
    telemetryIntervalMs,
    lastUpdated: Date.now()
  });
  if (userEmail) {
    await this.logAudit(userEmail, "UPDATE_CONFIG", `Cập nhật ngưỡng cự ly an ninh: ${thresholdCm} cm`);
  }
}
```

**Ý cần trình bày:** Web lưu cả ngưỡng và chu kỳ telemetry.

**File:** [src/main.cpp](src/main.cpp#L630)

**Phạm vi:** `pollFirebaseConfig() — áp dụng ngưỡng`, dòng **630–636**.

```cpp
    if (!err && doc["thresholdCm"].is<uint16_t>()) {
        const uint16_t newThr = doc["thresholdCm"].as<uint16_t>();
        if (newThr != g.thresholdCm) {
            setThreshold(newThr);
        }
    }
}
```

**Ý cần trình bày:** Firmware hiện chỉ đọc thresholdCm; chưa áp dụng telemetryIntervalMs. Chu kỳ còi/cooldown chỉnh trong cấu hình firmware, không đồng nhất với trường telemetry trên web.

**Nguồn đối chiếu:** S1–S4, S7

## UC14 — Hẹn giờ bật/tắt bảo vệ

**Mục đích:** Tự gửi lệnh ARM/DISARM vào giờ người dùng đặt.

**Tác nhân:** Người dùng cấu hình; trình duyệt là bên kiểm tra giờ.

**Điều kiện trước:** Đã đăng nhập, bật lịch; trang còn mở, có telemetry; thiết bị Online để thi hành.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Mở Cấu Hình, bật hẹn giờ và chọn giờ ARM/DISARM, ví dụ 22:00 và 06:00. | AdminConfigModal |
| 2 | Lưu lịch vào security/schedule và thử ghi audit. | Firebase RTDB |
| 3 | Trình duyệt kiểm tra giờ địa phương mỗi 10 giây; chỉ gửi lệnh khi đúng phút và trạng thái cần thay đổi. | React App; đồng hồ máy mở web |
| 4 | Gọi cùng luồng setArmed như thao tác tay, ghi người thao tác là Lịch trình tự động. | FirebaseClient; control; auditLogs |
| 5 | ESP32 nhận lệnh; web quan sát telemetry xác nhận như UC05/UC06. | ESP32; Firebase; dashboard |

**Kết quả:** Trong điều kiện trang chạy bình thường, hệ thống có thể đổi chế độ theo giờ.

**Ngoại lệ và lưu ý:** Đóng web/đăng xuất, sai giờ máy, tab bị ngủ hoặc mạng gián đoạn có thể làm bỏ lỡ lịch. Đây chưa phải lịch chạy trên ESP32 hoặc cron trên server. Không coi là lịch độc lập 24/7.

**Điều kiện demo:** Demo được nếu web mở và ESP32 ở xa Online; nên kiểm tra trước vì tab nền có thể bị trì hoãn.

**Câu trình bày:** Lịch được lưu trên Firebase nhưng hiện do trình duyệt thực thi.

**Code demo — text scope:**

**File:** [web/src/App.tsx](web/src/App.tsx#L160)

**Phạm vi:** `App — useEffect kiểm tra lịch ARM/DISARM`, dòng **160–179**.

```typescript
useEffect(() => {
  if (!schedule.enabled || !userEmail) return;

  const scheduleInterval = setInterval(() => {
    const now = new Date();
    const currentHHMM = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;

    if (currentHHMM === lastScheduledMinuteRef.current) return;

    if (currentHHMM === schedule.armTime && telemetry && !telemetry.armed) {
      lastScheduledMinuteRef.current = currentHHMM;
      FirebaseClient.setArmed(true, "Lịch trình tự động");
    } else if (currentHHMM === schedule.disarmTime && telemetry && telemetry.armed) {
      lastScheduledMinuteRef.current = currentHHMM;
      FirebaseClient.setArmed(false, "Lịch trình tự động");
    }
  }, 10000);

  return () => clearInterval(scheduleInterval);
}, [schedule, telemetry, userEmail]);
```

**Ý cần trình bày:** Lịch chạy ở trình duyệt đang mở, không phải bộ hẹn giờ tự trị trên ESP32.

**Nguồn đối chiếu:** S3, S4

## UC15 — Mất kết nối và tự phục hồi

**Mục đích:** Duy trì xử lý tại chỗ và giúp web nhận biết dữ liệu không còn mới.

**Tác nhân:** ESP32 và web tự xử lý khi mất mạng/nguồn.

**Điều kiện trước:** Hệ thống từng có dữ liệu; web vẫn mở để quan sát Offline.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Khi mất Wi-Fi, task mạng thử kết nối lại; tác vụ cảm biến, cửa và đầu ra ở nhân còn lại vẫn hoạt động nếu còn nguồn. | ESP32; Wi-Fi; FreeRTOS |
| 2 | Web tính tuổi timestamp telemetry; sau hơn 15 giây không có dữ liệu mới thì đánh dấu Offline. | React App; đồng hồ trình duyệt |
| 3 | Xóa trạng thái PIR/alarm hiển thị bị đóng băng; thẻ cảm biến biểu diễn ngoại tuyến và popup dừng kích hoạt. | KpiCards; MotionAlertPopup |
| 4 | Wi-Fi phục hồi: task mạng tiếp tục gửi heartbeat/biến động; web dùng telemetry mới để cập nhật lại. | ESP32; Firebase RTDB |
| 5 | Nếu bị mất nguồn, phải cấp nguồn lại và thực hiện UC01; không có UPS trong cấu hình hiện hành. | Nguồn 5V; ESP32 |

**Kết quả:** Người dùng phân biệt dữ liệu cũ với thiết bị đang gửi mới; an ninh tại chỗ không phụ thuộc web khi còn nguồn.

**Ngoại lệ và lưu ý:** Offline không chỉ rõ nguyên nhân là mất điện hay mất Wi-Fi. Nhánh status có listener nhưng firmware hiện chưa ghi nhánh đó. Không bảo đảm gửi bù đủ alert khi mất mạng vì chưa có hàng đợi lưu bền vững.

**Điều kiện demo:** Cần phối hợp người giữ thiết bị; dữ liệu Offline trên web không chứng minh được nguyên nhân.

**Câu trình bày:** Mất Internet vẫn có thể báo động tại chỗ; mất điện thì cần nguồn dự phòng mới tiếp tục chạy được.

**Code demo — text scope:**

**File:** [web/src/App.tsx](web/src/App.tsx#L141)

**Phạm vi:** `App — bộ kiểm tra heartbeat`, dòng **141–154**.

```typescript
const interval = setInterval(() => {
  const elapsed = Math.floor((Date.now() - lastArrivalRef.current) / 1000);
  setSecondsAgo(elapsed);

  // Nếu quá 15 giây không có tin mới từ ESP32 -> đánh dấu OFFLINE và xóa trạng thái đóng băng
  if (elapsed > OFFLINE_TIMEOUT_S) {
    setTelemetry((prev) => prev ? {
      ...prev,
      status: "OFFLINE",
      pirDetected: false,
      alarm: false
    } : null);
  }
}, 1000);
```

**Ý cần trình bày:** Web đổi Offline khi dữ liệu quá hạn; không suy ra ESP32 mất điện hay đã tắt bảo vệ chỉ từ nhãn Offline.

**Nguồn đối chiếu:** S1–S5

## UC16 — Xem, lọc và xuất nhật ký sự cố

**Mục đích:** Tra cứu các cảnh báo đã ghi nhận và tải danh sách đang lọc.

**Tác nhân:** Người dùng đã đăng nhập.

**Điều kiện trước:** Có dữ liệu security/alerts và quyền đọc Firebase.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Mở tab Sự Cố Đột Nhập; tải 100 bản ghi mới nhất theo timestamp rồi hiển thị mới trước. | AlertsList; Firebase RTDB |
| 2 | Chọn cảm biến và khoảng ngày. Nếu đầu/cuối bị đảo, giao diện chuẩn hóa khoảng lọc. | Trình duyệt; bộ lọc AlertsList |
| 3 | Xem thời gian, nguồn PIR/sonar/kết hợp, khoảng cách và các trường khác của bản ghi. | AlertsList |
| 4 | Xem phân bố 24 giờ và nguồn cảm biến để tìm thời điểm thường xảy ra sự cố. | Biểu đồ SVG; tập alerts đã tải |
| 5 | Chọn xuất CSV để tải đúng danh sách đã lọc. | Trình duyệt; tệp CSV UTF-8 |

**Kết quả:** Có danh sách sự cố phục vụ tra cứu và tệp để xem ngoài dashboard.

**Ngoại lệ và lưu ý:** Chỉ lọc trong 100 bản ghi đã tải, không phải mọi lịch sử trên Firebase. Thống kê phân bố của tab dùng tập alerts đã tải, không nhất thiết chỉ phần đang lọc. Firmware chưa gửi deviceId/doorLocked trong alert nên giá trị mặc định không chứng minh được chốt lúc xảy ra sự cố.

**Điều kiện demo:** Demo được bằng dữ liệu lịch sử; không cần ESP32 Online.

**Câu trình bày:** Tab sự cố là nhật ký chi tiết có giới hạn tải; không đánh đồng với báo cáo tổng hợp cả kỳ.

**Code demo — text scope:**

**File:** [web/src/components/AlertsList.tsx](web/src/components/AlertsList.tsx#L100)

**Phạm vi:** `AlertsList — filteredAlerts`, dòng **100–123**.

```typescript
const filteredAlerts = useMemo(() => {
  return alerts.filter((item) => {
    if (filterSensor !== "ALL") {
      const source = (item.alertSource || "").toUpperCase();
      if (filterSensor === "PIR+SONAR" && !source.includes("+")) return false;
      if (filterSensor === "PIR" && source !== "PIR") return false;
      if (filterSensor === "SONAR" && source !== "SONAR") return false;
    }

    const itemDate = new Date(item.timestamp);
    if (effectiveFilterStart) {
      const start = new Date(effectiveFilterStart);
      start.setHours(0, 0, 0, 0);
      if (itemDate < start) return false;
    }
    if (effectiveFilterEnd) {
      const end = new Date(effectiveFilterEnd);
      end.setHours(23, 59, 59, 999);
      if (itemDate > end) return false;
    }

    return true;
  });
}, [alerts, filterSensor, effectiveFilterStart, effectiveFilterEnd]);
```

**Ý cần trình bày:** Lọc nguồn cảm biến và thời gian trên tập cảnh báo đã tải.

**File:** [web/src/components/AlertsList.tsx](web/src/components/AlertsList.tsx#L170)

**Phạm vi:** `handleExportCSV() — tạo và tải file`, dòng **170–180**.

```typescript
const csvContent = "\uFEFF" + [headers.join(","), ...rows.map((r) => r.join(","))].join("\r\n");
const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
const url = URL.createObjectURL(blob);
const link = document.createElement("a");
const dateStr = new Date().toISOString().slice(0, 10).replace(/-/g, "");
link.href = url;
link.setAttribute("download", `nhat_ky_dot_nhap_${dateStr}.csv`);
document.body.appendChild(link);
link.click();
document.body.removeChild(link);
URL.revokeObjectURL(url);
```

**Ý cần trình bày:** Xuất dữ liệu đã lọc bằng Blob; không phải gọi API tạo báo cáo phía server.

**Nguồn đối chiếu:** S4, S6

## UC17 — Thống kê lưu lượng và báo cáo theo ngày

**Mục đích:** Theo dõi lượt đi ngang, cảnh báo và xu hướng theo ngày/giờ.

**Tác nhân:** Người dùng xem báo cáo; web tạo bộ đếm khi xử lý popup.

**Điều kiện trước:** Đã đăng nhập; có dữ liệu stats/daily trong khoảng chọn.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Khi xử lý thông báo đi ngang/alarm, web gọi transaction tăng tổng ngày và ô giờ tương ứng. | MotionAlertPopup; Firebase RTDB |
| 2 | Mở Báo Cáo Theo Ngày, chọn Hôm nay, 7 ngày, 30 ngày hoặc khoảng tùy chọn. | AlertsList |
| 3 | Tải các node ngày trong khoảng và kỳ trước để tính tổng, trung bình, tỷ lệ thay đổi, ngày/giờ cao điểm. | Firebase RTDB; React |
| 4 | Xem biểu đồ cột chồng, đường xu hướng và heatmap Ngày × 24 giờ; rê chuột xem số liệu. | SVG; trình duyệt |
| 5 | Sắp xếp bảng theo ngày, tổng lượt, đi ngang hoặc cảnh báo để so sánh. | Bảng báo cáo trong AlertsList |

**Kết quả:** Có góc nhìn tổng hợp từ các bộ đếm đã lưu, tách biệt với danh sách 100 alert chi tiết.

**Ngoại lệ và lưu ý:** Không mở web có thể bỏ sót; nhiều phiên có thể đếm trùng; alarm kéo dài có thể tăng nhiều lần theo popup. Transaction tránh mất cập nhật, không đảm bảo mỗi người/sự cố chỉ tính một lần. Nhãn nguồn của thống kê alarm còn dựa mốc 15 cm, khác ngưỡng cấu hình.

**Điều kiện demo:** Demo được bằng thống kê đã có; tạo số mới cần telemetry và phiên web hoạt động.

**Câu trình bày:** Đây là số lượt thông báo mà web ghi nhận, chưa phải bộ đếm người độc lập ở phần cứng.

**Code demo — text scope:**

**File:** [web/src/lib/firebaseClient.ts](web/src/lib/firebaseClient.ts#L355)

**Phạm vi:** `FirebaseClient.subscribeDailyStatsRange()`, dòng **355–373**.

```typescript
public static subscribeDailyStatsRange(
  startKey: string,
  endKey: string,
  callback: (data: DailyStatsMap) => void
): () => void {
  const statsQuery = query(
    ref(db, "stats/daily"),
    orderByKey(),
    startAt(startKey),
    endAt(endKey)
  );
  return onValue(statsQuery, (snapshot) => {
    if (snapshot.exists()) {
      callback(snapshot.val() as DailyStatsMap);
    } else {
      callback({});
    }
  });
}
```

**Ý cần trình bày:** Lấy node ngày theo khoảng khóa YYYY-MM-DD; có code không đồng nghĩa báo cáo hiện đã tải thành công.

**Nguồn đối chiếu:** S4–S6

## UC18 — Xuất báo cáo CSV và in/lưu PDF

**Mục đích:** Mang kết quả thống kê ra ngoài dashboard để trình bày hoặc lưu hồ sơ.

**Tác nhân:** Người dùng xem báo cáo.

**Điều kiện trước:** Đã tải dữ liệu trong khoảng cần báo cáo; trình duyệt cho phép tải/in.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Chọn khoảng ngày và kiểm tra số liệu ở tab Báo Cáo Theo Ngày. | AlertsList; Firebase RTDB |
| 2 | Chọn xuất CSV báo cáo để tạo tệp theo ngày gồm tổng, đi ngang, cảnh báo và thông tin cao điểm. | Trình duyệt; CSV |
| 3 | Mở tệp bằng phần mềm bảng tính để kiểm tra nội dung. | Excel hoặc ứng dụng đọc CSV |
| 4 | Chọn In / PDF; web gọi window.print và mở hộp in của trình duyệt. | Trình duyệt; hệ thống in |
| 5 | Chọn máy in hoặc Lưu dưới dạng PDF; xem bản xem trước trước khi lưu. | Hộp in; tệp PDF |

**Kết quả:** Có tệp dữ liệu hoặc bản in/PDF theo nội dung giao diện và cấu hình in.

**Ngoại lệ và lưu ý:** PDF là đầu ra hộp in, không phải dịch vụ tạo PDF riêng trên Azure. Kiểm tra vùng in, trang và các tab đang hiển thị; không mặc định toàn bộ màn hình được bố trí hoàn hảo cho mọi trình duyệt.

**Điều kiện demo:** Demo trực tiếp trên web với dữ liệu lịch sử; không cần thiết bị Online.

**Câu trình bày:** CSV dùng để xử lý tiếp số liệu; PDF dùng để giữ bản trình bày dễ đọc.

**Code demo — text scope:**

**File:** [web/src/components/AlertsList.tsx](web/src/components/AlertsList.tsx#L383)

**Phạm vi:** `handleExportDailyReportCSV() — điều kiện và header`, dòng **383–397**.

```typescript
const handleExportDailyReportCSV = () => {
  if (dailyReportMetrics.dayRows.length === 0) return;

  const headers = [
    "Ngày (YYYY-MM-DD)",
    "Tổng lượt phát hiện",
    "Người đi ngang (Passby)",
    "Cảnh báo đột nhập (Alert)",
    "Tỷ lệ cảnh báo (%)",
    "Cảm biến PIR",
    "Cảm biến Sonar",
    "Cả hai (PIR+Sonar)",
    "Khung giờ cao điểm",
    "Lượt giờ cao điểm"
  ];
```

**Ý cần trình bày:** Đây là đầu hàm; phần tạo rows và Blob nằm tiếp bên dưới, không phải toàn bộ luồng xuất CSV.

**File:** [web/src/components/AlertsList.tsx](web/src/components/AlertsList.tsx#L425)

**Phạm vi:** `handlePrintPDF()`, dòng **425–427**.

```typescript
const handlePrintPDF = () => {
  window.print();
};
```

**Ý cần trình bày:** window.print mở hộp thoại in; người dùng chọn Save as PDF, không có server tự tạo file PDF.

**Nguồn đối chiếu:** S6

## UC19 — Theo dõi nhật ký thao tác người dùng

**Mục đích:** Biết ai đã yêu cầu thay đổi cấu hình hoặc điều khiển hệ thống.

**Tác nhân:** Người dùng đã đăng nhập; web tự ghi theo thao tác.

**Điều kiện trước:** Có quyền đọc/ghi security/auditLogs.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Người dùng đăng nhập/đăng xuất, ARM/DISARM, khóa/mở, tắt còi hoặc lưu cài đặt. | Dashboard; FirebaseClient |
| 2 | Web thử ghi timestamp, userEmail, action và detail vào auditLogs. | Firebase RTDB |
| 3 | Mở tab Nhật Ký Thao Tác; lấy 50 bản ghi mới nhất và sắp xếp mới trước. | AlertsList; Firebase RTDB |
| 4 | Đọc người thực hiện, thời gian và mô tả; lịch tự động được ghi bằng tên tác nhân hệ thống. | Dashboard |

**Kết quả:** Có dấu vết các yêu cầu được web ghi nhận.

**Ngoại lệ và lưu ý:** Audit không phải bằng chứng servo thật đã chạy: nó được ghi khi gửi yêu cầu. Lỗi ghi audit được bắt và cảnh báo, không luôn làm thao tác chính thất bại. Không có nhật ký người dùng đầy đủ cho mọi thao tác công tắc/Exit tại chỗ.

**Điều kiện demo:** Demo được trên web với lịch sử; thao tác thật sẽ làm thay đổi dữ liệu audit.

**Câu trình bày:** Nhật ký sự cố ghi phát hiện; audit ghi thao tác người dùng. Hai loại phục vụ hai câu hỏi khác nhau.

**Code demo — text scope:**

**File:** [web/src/lib/firebaseClient.ts](web/src/lib/firebaseClient.ts#L196)

**Phạm vi:** `FirebaseClient.logAudit()`, dòng **196–208**.

```typescript
public static async logAudit(userEmail: string, action: AuditLogItem["action"], detail: string): Promise<void> {
  try {
    const auditRef = ref(db, "security/auditLogs");
    await push(auditRef, {
      timestamp: Date.now(),
      userEmail,
      action,
      detail
    });
  } catch (e) {
    console.warn("Ghi nhật ký audit thất bại:", e);
  }
}
```

**Ý cần trình bày:** Audit lưu người dùng, hành động, chi tiết và timestamp; lỗi ghi audit được catch, không tự chứng minh cơ cấu đã thực thi.

**Nguồn đối chiếu:** S4, S6

## UC20 — Dọn nhật ký sự cố cũ

**Mục đích:** Xóa chi tiết alert quá 30 ngày và giữ dữ liệu tổng hợp.

**Tác nhân:** Người dùng quản lý dữ liệu.

**Điều kiện trước:** Đăng nhập; có alert cũ; quyền xóa alerts phải được cấp phù hợp.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Chọn dọn log cũ trên dashboard và đọc hộp xác nhận. | AlertsList; trình duyệt |
| 2 | Đồng ý thì tải danh sách alerts và so timestamp với mốc quá 30 ngày. | FirebaseClient; Firebase RTDB |
| 3 | Chuẩn bị cập nhật các đường dẫn alert cần xóa thành null; không xóa stats/daily hay auditLogs. | Firebase RTDB |
| 4 | Nếu được Rules cho phép thì xóa và thông báo số lượng; nếu bị từ chối thì hiển thị lỗi. | Database Rules; dashboard |

**Kết quả:** Luồng dọn dẹp đã có trong mã, nhưng khả năng xóa phụ thuộc quyền thực tế.

**Ngoại lệ và lưu ý:** database.rules.json hiện không cấp quyền ghi/xóa security/alerts cho client đã đăng nhập, nên có alert cần xóa thì thao tác dự kiến bị Permission Denied nếu dùng đúng bộ rules này. Không coi là tính năng đã demo thành công; không thực hiện trên dữ liệu thật chỉ để minh họa.

**Điều kiện demo:** Chỉ giải thích khi chưa có quyền/môi trường thử phù hợp; đây là thao tác xóa dữ liệu.

**Câu trình bày:** Giao diện có nút dọn dữ liệu, nhưng bộ quyền hiện tại còn chặn thao tác xóa.

**Code demo — text scope:**

**File:** [web/src/lib/firebaseClient.ts](web/src/lib/firebaseClient.ts#L379)

**Phạm vi:** `FirebaseClient.purgeOldAlerts()`, dòng **379–400**.

```typescript
public static async purgeOldAlerts(daysOlderThan: number = 30, userEmail?: string): Promise<number> {
  const cutoffTime = Date.now() - daysOlderThan * 24 * 60 * 60 * 1000;
  const alertsQuery = query(ref(db, "security/alerts"), orderByChild("timestamp"));
  const snapshot = await get(alertsQuery);
  if (!snapshot.exists()) return 0;

  const val = snapshot.val();
  let deletedCount = 0;
  const updates: Record<string, null> = {};
  for (const key of Object.keys(val)) {
    if (val[key].timestamp && val[key].timestamp < cutoffTime) {
      updates[`security/alerts/${key}`] = null;
      deletedCount++;
    }
  }
  if (deletedCount > 0) {
    await update(ref(db), updates);
    if (userEmail) {
      await this.logAudit(userEmail, "UPDATE_CONFIG", `Dọn dẹp ${deletedCount} nhật ký chi tiết cũ hơn ${daysOlderThan} ngày`);
    }
  }
  return deletedCount;
```

**Ý cần trình bày:** Giá trị null trong update xóa node. Chỉ đọc code khi demo; không chạy thao tác xóa trên dữ liệu thật.

**Nguồn đối chiếu:** S4, S6, S7

## UC21 — Sao lưu cảnh báo sang Azure Blob

**Mục đích:** Giữ snapshot cảnh báo ngoài Firebase để dự phòng.

**Tác nhân:** GitHub Actions theo lịch; người có quyền repository có thể chạy thủ công.

**Điều kiện trước:** Workflow ở nhánh mặc định, Actions hoạt động; đủ GitHub Secrets và container/SAS hợp lệ.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Đến lịch 18:00 UTC (01:00 UTC+7 ngày kế tiếp), hoặc người quản lý chọn Run workflow. | GitHub Actions; schedule/workflow_dispatch |
| 2 | Runner tải security/alerts.json từ Firebase bằng thông tin trong Secrets. | GitHub runner; Firebase RTDB |
| 3 | Đặt tên backup_YYYYMMDD_HHmmss.json theo giờ UTC. | GitHub runner |
| 4 | PUT JSON vào container với x-ms-blob-type: BlockBlob. | Azure Blob Storage; SAS |
| 5 | Người quản lý kiểm tra log job và blob JSON: thời gian, dung lượng, số bản ghi và khả năng đọc. | GitHub Actions; Azure Portal hoặc công cụ Storage |

**Kết quả:** Nếu tải và upload thành công thì có bản snapshot alerts tại thời điểm chạy.

**Ngoại lệ và lưu ý:** Chưa sao lưu config, schedule, auditLogs hay stats/daily; chưa có luồng khôi phục tự động. Cron có thể trễ. Huy hiệu backup trên web không thay thế log job/blob. Thiếu Secret, SAS hết hạn hoặc lỗi mạng làm job thất bại.

**Điều kiện demo:** Không chạy từ nút dashboard. Cần người có quyền GitHub/Azure để demo hoặc cung cấp bằng chứng đã chạy.

**Câu trình bày:** Firebase xử lý realtime; Azure giữ bản sao, và GitHub Actions là bên chuyển dữ liệu.

**Code demo — text scope:**

**File:** [.github/workflows/backup-alerts.yml](.github/workflows/backup-alerts.yml#L3)

**Phạm vi:** `on — lịch và chạy thủ công`, dòng **3–6**.

```yaml
on:
  schedule:
    - cron: "0 18 * * *" # Chay tu dong luc 01:00 sang gio Viet Nam (UTC+7) moi dem
  workflow_dispatch:     # Cho phep bam chay thu cong tren giao dien GitHub Actions
```

**Ý cần trình bày:** Cron dùng UTC; workflow_dispatch cho phép chạy thủ công, không cần kích hoạt thật khi trình bày.

**File:** [.github/workflows/backup-alerts.yml](.github/workflows/backup-alerts.yml#L13)

**Phạm vi:** `jobs.backup.steps[0].run — fetch và upload`, dòng **13–21**.

```yaml
run: |
  curl -sf "https://${{ secrets.FIREBASE_HOST }}/security/alerts.json?auth=${{ secrets.FIREBASE_AUTH }}" -o alerts.json
  F="backup_$(date -u +%Y%m%d_%H%M%S).json"
  curl -sf -X PUT \
    -H "x-ms-blob-type: BlockBlob" \
    -H "Content-Type: application/json" \
    --data-binary @alerts.json \
    "${{ secrets.AZURE_BLOB_URL }}/$F?${{ secrets.AZURE_SAS }}"
  echo "Successfully backed up $F to Azure Blob Storage"
```

**Ý cần trình bày:** Các biểu thức secrets chỉ là tên biến, không chứa key thật. Log upload thành công chưa thay thế việc mở JSON đối chiếu.

**Nguồn đối chiếu:** S8

## UC22 — Kiểm tra quyền và dữ liệu hợp lệ

**Mục đích:** Chặn truy cập chưa xác thực và giá trị điều khiển/cấu hình không đúng kiểu.

**Tác nhân:** Firebase Rules là bên kiểm soát; người dùng/ESP32 gửi yêu cầu.

**Điều kiện trước:** Rules tương ứng đã được triển khai đúng dự án Firebase.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Người dùng chưa đăng nhập gửi yêu cầu đọc security hoặc stats/daily. | Trình duyệt; Firebase RTDB |
| 2 | Rules kiểm tra auth; nếu chưa xác thực thì từ chối các vùng được bảo vệ. | Firebase Database Rules |
| 3 | Khi ghi control, kiểm tra boolean/number; khi ghi config, kiểm tra ngưỡng 5–100 cm và chu kỳ 500–60000 ms. | Firebase Database Rules |
| 4 | Tài khoản đã đăng nhập được ghi các nhánh đã cấp quyền như control/config/schedule/auditLogs; client không được ghi telemetry/alerts theo rules hiện tại. | Firebase Authentication; RTDB |
| 5 | Giao diện hiển thị lỗi nếu thao tác bị từ chối; người quản lý kiểm tra đúng tài khoản, dữ liệu và bộ rules. | Dashboard; Firebase Console |

**Kết quả:** Có lớp kiểm tra quyền và hình dạng dữ liệu ở phía Firebase, ngoài kiểm tra trên giao diện.

**Ngoại lệ và lưu ý:** auth != null chưa giới hạn một UID admin duy nhất; quyền thiết bị dùng Database Secret phải được quản lý riêng. Firmware đang setInsecure nên chưa xác minh chứng chỉ máy chủ. Không gọi hệ thống là bảo mật tuyệt đối.

**Điều kiện demo:** Có thể giải thích bằng rules; thử trên môi trường phù hợp, không cần mạch để kiểm tra quyền người dùng.

**Câu trình bày:** Ẩn nút trên giao diện chưa đủ; quyền thật được quyết định ở Firebase Rules.

**Code demo — text scope:**

**File:** [database.rules.json](database.rules.json#L3)

**Phạm vi:** `rules.security — quyền control/config`, dòng **3–21**.

```json
"security": {
  ".read": "auth != null",
  "control": {
    ".write": "auth != null",
    "armed": { ".validate": "newData.isBoolean()" },
    "doorLocked": { ".validate": "newData.isBoolean()" },
    "silenceAlarm": { ".validate": "newData.isBoolean()" },
    "cmdId": { ".validate": "newData.isNumber()" },
    "lastUpdated": { ".validate": "newData.isNumber()" }
  },
  "config": {
    ".write": "auth != null",
    "thresholdCm": {
      ".validate": "newData.isNumber() && newData.val() >= 5 && newData.val() <= 100"
    },
    "telemetryIntervalMs": {
      ".validate": "newData.isNumber() && newData.val() >= 500 && newData.val() <= 60000"
    },
    "lastUpdated": { ".validate": "newData.isNumber()" }
```

**Ý cần trình bày:** Đây là trích đoạn JSON lồng trong rules, không phải file JSON độc lập. auth != null chưa phân vai trò theo UID; ngưỡng/telemetry có kiểm tra kiểu và giới hạn.

**Nguồn đối chiếu:** S1, S3, S7

## UC23 — Gửi email cảnh báo qua Logic App

**Mục đích:** Gửi email về sự kiện xâm nhập, đứng gần hoặc đi ngang bằng ESP32 gọi trực tiếp Azure Logic Apps.

**Tác nhân:** ESP32 phát cảnh báo; Azure Logic App logic-chongtrom-alert xử lý; người dùng nhận email.

**Điều kiện trước:** ESP32 có Wi-Fi/Internet; include/secrets.h có AZURE_ALERT_WEBHOOK_URL đầy đủ. Endpoint phải thuộc logic-chongtrom-alert và workflow có kết nối email hợp lệ.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Sau warm-up 30 giây, PIR và sonar phát hiện đột nhập khi ARM; hoặc phát hiện đứng gần ≥ 1,5 giây / đi ngang kể cả DISARM. Đưa sự kiện vào alertQueue. | PIR; HC-SR04; ESP32 sensorTask; FreeRTOS |
| 2 | networkTask ghi Firebase nếu pushFirebase=true, gửi Telegram rồi gọi sendAzureWebhookEmail. ESP32 POST JSON trực tiếp tới AZURE_ALERT_WEBHOOK_URL. | ESP32; Wi-Fi; HTTPS; Azure HTTP trigger |
| 3 | Gửi eventType, title, message, deviceId, timestamp, alertSource, distanceCm, armed, doorLocked, deviceIp và rssi. Code dùng nguyên URL; không thêm header token riêng. | HTTPClient; Content-Type: application/json; secrets.h |
| 4 | HTTP trigger chạy workflow logic-chongtrom-alert và hành động gửi email theo cấu hình trên Azure Portal. | Azure Logic Apps; connector email |
| 5 | Đối chiếu mã HTTP trên Serial, Run history và thư thực nhận; che URL chứa token trong minh chứng. | Serial; Azure Portal; hộp thư |

**Kết quả:** Firmware đã có lời gọi trực tiếp và được nối vào task mạng ở commit 401d3a2. HTTP 2xx chỉ xác nhận endpoint chấp nhận, chưa chứng minh email đã tới hộp thư.

**Ngoại lệ và lưu ý:** Cooldown bổ sung: TOO_CLOSE 10 giây, PASSBY 15 giây; vẫn gửi khi DISARM/Exit Delay. Nhánh đột nhập mới không kiểm tra cooldown này. Dùng nguyên URL, không có header token riêng. Timeout 5 giây, không retry; queue có thể đầy; TLS setInsecure(). Chưa có secrets.h để xác minh endpoint hoặc thử gửi thật. Chi tiết: GHI_CHU_TRIEN_KHAI_AZURE.md.

**Điều kiện demo:** Cần ESP32 Online, endpoint hợp lệ, Run history và hộp thư. Có thể nhờ người giữ thiết bị phối hợp; che token trong minh chứng.

**Câu trình bày:** ESP32 POST trực tiếp sự kiện sang logic-chongtrom-alert; Azure chạy workflow gửi email, độc lập luồng sao lưu Blob.

**Code demo — text scope:**

**File:** [src/main.cpp](src/main.cpp#L713)

**Phạm vi:** `sendAzureWebhookEmail() — serialize và POST`, dòng **713–722**.

```cpp
String body;
serializeJson(doc, body);

const int httpCode = http.POST(body);
if (httpCode >= 200 && httpCode < 300) {
    Serial.printf("[AZURE-MAIL] Da gui email [%s] thanh cong! (HTTP %d)\n", ev.eventType, httpCode);
} else {
    Serial.printf("[AZURE-MAIL] Loi gui webhook Logic Apps (HTTP %d): %s\n", httpCode, http.errorToString(httpCode).c_str());
}
http.end();
```

**Ý cần trình bày:** HTTP 2xx chỉ xác nhận request được nhận; phải xem run history và thư thực nhận để xác nhận toàn tuyến.

**Nguồn đối chiếu:** S1, S2, S10, S11

## UC24 — Nhận cảnh báo qua Telegram

**Mục đích:** Nhận sự kiện từ ESP32 trong chat Telegram mà không cần mở dashboard.

**Tác nhân:** ESP32; Telegram Bot; người nhận trong chat cấu hình.

**Điều kiện trước:** ESP32 Online; include/secrets.h có TELEGRAM_BOT_TOKEN và TELEGRAM_CHAT_ID hợp lệ; người dùng có quyền truy cập chat đã cấu hình. Cảm biến đã qua warm-up 30 giây.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | PIR và sonar xác nhận đột nhập khi ARM; hoặc phát hiện đứng quá gần ≥ 1,5 giây / đi ngang, kể cả DISARM. | PIR; HC-SR04; sensorTask |
| 2 | Đưa TOO_CLOSE hoặc PASSBY vào alertQueue. Sự kiện đột nhập có pushFirebase=true; thông báo bổ sung có pushFirebase=false. | ESP32; FreeRTOS queue |
| 3 | networkTask lấy sự kiện và tạo tin nhắn gồm cảm biến, khoảng cách, ARM/DISARM, chốt cửa và thời gian. | ESP32; sendTelegramAlert |
| 4 | POST JSON chat_id và text tới Telegram Bot API sendMessage bằng bot token. | Wi-Fi; HTTPS; Telegram Bot API |
| 5 | Người dùng mở chat nhận tin; đối chiếu Serial và sự kiện cùng thời điểm. | Telegram trên điện thoại/máy tính; Serial |

**Kết quả:** Cùng một sự kiện có thể được gửi Firebase, Telegram và Logic App theo cờ pushFirebase; việc gửi các kênh không phải giao dịch bảo đảm đồng thời.

**Ngoại lệ và lưu ý:** Thông báo TOO_CLOSE bổ sung cách nhau tối thiểu 10 giây, PASSBY 15 giây; nhánh đột nhập khi ARM không kiểm tra hai giới hạn này. Không retry khi gửi thất bại; queue 8 phần tử có thể đầy và xQueueSend chưa được kiểm tra. Không có lưu bền hàng đợi sau mất nguồn. Timeout gửi Telegram 4 giây; setInsecure() bỏ xác minh chứng chỉ.

**Điều kiện demo:** Cần ESP32 Online và chat nhận tin; nhờ thành viên giữ mạch tạo sự kiện. Ảnh chat minh chứng cần che thông tin riêng.

**Câu trình bày:** Telegram nhận cảnh báo trực tiếp từ ESP32, kể cả một số thông báo khi hệ thống DISARM.

**Code demo — text scope:**

**File:** [src/main.cpp](src/main.cpp#L909)

**Phạm vi:** `networkTask() — phân phối alertQueue`, dòng **909–917**.

```cpp
AlertEvent ev;
if (xQueueReceive(alertQueue, &ev, 0) == pdTRUE) {
    if (ev.pushFirebase) {
        sendFirebaseAlert(fbHttp, ev);
        Serial.printf("[FIREBASE-CORE0] Da gui canh bao dot nhap [%s] len Cloud Realtime!\n", ev.sensor);
    }
    sendTelegramAlert(ev);
    sendAzureWebhookEmail(ev);
}
```

**Ý cần trình bày:** Firebase, Telegram và webhook là các bước tuần tự; mỗi bước có thể có kết quả khác nhau.

**Nguồn đối chiếu:** S1, S2, S11

## UC25 — Xem trạng thái và trợ giúp qua Telegram

**Mục đích:** Xem nhanh thiết bị và danh sách lệnh trong chat.

**Tác nhân:** Người dùng trong chat được cấu hình; ESP32; Telegram Bot.

**Điều kiện trước:** ESP32 Online; include/secrets.h có TELEGRAM_BOT_TOKEN và TELEGRAM_CHAT_ID hợp lệ; người dùng có quyền truy cập chat đã cấu hình.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Mở chat bot, gửi /start hoặc /help để xem các lệnh. | Telegram trên điện thoại hoặc máy tính |
| 2 | ESP32 GET getUpdates, bỏ qua update cũ lúc khởi tạo và chỉ xử lý chat ID trùng TELEGRAM_CHAT_ID. | networkTask; Telegram Bot API |
| 3 | Gửi /status; firmware đọc snapshot trạng thái hiện tại. | Telegram; ESP32 SharedState |
| 4 | Bot trả ARM/DISARM, chốt, alarm, PIR, khoảng cách/ngưỡng, IP, RSSI và giờ. | ESP32; Telegram sendMessage |
| 5 | Đối chiếu LCD hoặc telemetry nếu cần; đây là trạng thái phần mềm, không phải cảm biến vị trí chốt. | LCD; Firebase dashboard; ESP32 |

**Kết quả:** Người dùng xem trạng thái theo yêu cầu và biết các lệnh hỗ trợ.

**Ngoại lệ và lưu ý:** ESP32 polling getUpdates khoảng 3 giây, không phải thời gian phản hồi bảo đảm; HTTP các kênh dùng chung task mạng nên có thể làm chậm. Lần polling đầu lấy rồi bỏ qua update cũ; update_id chỉ lưu RAM. Chỉ so khớp chat ID, chưa kiểm tra user ID từng thành viên trong nhóm. Không có Firebase Authentication ở luồng Telegram. Không chia sẻ token. Không có lệnh đổi ngưỡng, lập lịch hay xuất dữ liệu qua Telegram trong bản này.

**Điều kiện demo:** Cần ESP32 Online và bot/chat hợp lệ; /status không cần kích cảm biến.

**Câu trình bày:** Dùng /status để xem nhanh trạng thái; /help và /start hiển thị danh sách lệnh.

**Code demo — text scope:**

**File:** [src/main.cpp](src/main.cpp#L819)

**Phạm vi:** `pollTelegramCommands() — kiểm tra chat và /status`, dòng **819–838**.

```cpp
const String fromChatId = item["message"]["chat"]["id"].as<String>();
String cmd = item["message"]["text"] | "";
cmd.trim();
cmd.toLowerCase();
if (fromChatId != allowedChatId || cmd.length() == 0) return;

Serial.printf("[TELEGRAM-CMD] Nhan lenh: %s\n", cmd.c_str());

if (cmd.startsWith("/status")) {
    const SharedState s = snapshot();
    const String distStr = (s.distanceCm >= 0) ? (String(s.distanceCm, 1) + " cm") : "Ngoài tầm đo";
    String reply = "📊 TRẠNG THÁI HỆ THỐNG AN NINH\n";
    reply += "• Chế độ: " + String(s.armed ? "🛡️ ARMED (Đang bảo vệ)" : "🔓 DISARMED (Tự mở cửa)") + "\n";
    reply += "• Chốt cửa: " + String(s.doorLocked ? "🔒 ĐÃ KHÓA (0°)" : "🔓 ĐANG MỞ (160°)") + "\n";
    reply += "• Báo động: " + String(s.alarm ? "🚨 ĐANG HÚ CÒI!" : "✅ Yên tĩnh") + "\n";
    reply += "• PIR: " + String(s.pir ? "⚠️ Có chuyển động" : "Bình thường") + "\n";
    reply += "• Cự ly: " + distStr + " (Ngưỡng < " + String(s.thresholdCm) + " cm)\n";
    reply += "• Wi-Fi: " + WiFi.localIP().toString() + " (" + String(WiFi.RSSI()) + " dBm)\n";
    reply += "• Giờ: " + getFormattedTimeVN();
    sendTelegramMessage(reply);
```

**Ý cần trình bày:** Chỉ chat ID cấu hình được xử lý; trạng thái trả về là snapshot phần mềm, chưa xác nhận chốt cơ khí.

**Nguồn đối chiếu:** S1, S11

## UC26 — Bật và tắt bảo vệ qua Telegram

**Mục đích:** Đổi chế độ ARM/DISARM từ chat Telegram.

**Tác nhân:** Người dùng có quyền trong chat cấu hình; ESP32.

**Điều kiện trước:** ESP32 Online; include/secrets.h có TELEGRAM_BOT_TOKEN và TELEGRAM_CHAT_ID hợp lệ; người dùng có quyền truy cập chat đã cấu hình.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Gửi /arm để bật bảo vệ hoặc /disarm để tắt bảo vệ. | Telegram |
| 2 | ESP32 polling, kiểm tra chat ID và nhận lệnh hợp lệ. | Telegram Bot API; networkTask |
| 3 | Gọi setArmed(true/false). DISARM xóa alarm và trạng thái đón khách; cả hai lệnh đều requestLockState(true). | ESP32; SharedState; hàng đợi servo |
| 4 | Task servo xử lý yêu cầu khóa về 0°; bot gửi tin xác nhận xử lý lệnh. | Servo SG90; ESP32; Telegram |
| 5 | Kiểm tra /status, LCD và telemetry; trạng thái mới được đẩy Firebase theo chu kỳ. | Telegram; LCD; Firebase dashboard |

**Kết quả:** ARM bật bảo vệ và yêu cầu khóa cửa. DISARM tắt bảo vệ/còi nhưng vẫn yêu cầu khóa chốt ban đầu; không có lệnh mở cửa trực tiếp ở nhánh /disarm.

**Ngoại lệ và lưu ý:** ESP32 polling getUpdates khoảng 3 giây, không phải thời gian phản hồi bảo đảm; HTTP các kênh dùng chung task mạng nên có thể làm chậm. Lần polling đầu lấy rồi bỏ qua update cũ; update_id chỉ lưu RAM. Chỉ so khớp chat ID, chưa kiểm tra user ID từng thành viên trong nhóm. Không có Firebase Authentication ở luồng Telegram. Không chia sẻ token. DISARM vẫn cho phép chế độ tự mở đón khách khi đủ điều kiện cảm biến; không chặn thông báo TOO_CLOSE/PASSBY. Tin bot không chứng minh servo đã tới vị trí cơ khí.

**Điều kiện demo:** Cần ESP32 Online; quan sát chế độ và chốt thật, không chỉ tin nhắn xác nhận.

**Câu trình bày:** /arm bật bảo vệ; /disarm tắt bảo vệ và còi. Trong code hiện tại, cả hai đều gửi yêu cầu khóa chốt.

**Code demo — text scope:**

**File:** [src/main.cpp](src/main.cpp#L839)

**Phạm vi:** `pollTelegramCommands() — /arm và /disarm`, dòng **839–844**.

```cpp
} else if (cmd.startsWith("/arm")) {
    setArmed(true);
    sendTelegramMessage("🛡️ Đã BẬT bảo vệ (ARMED) và khóa chốt cửa!");
} else if (cmd.startsWith("/disarm")) {
    setArmed(false);
    sendTelegramMessage("🔓 Đã TẮT bảo vệ (DISARMED) và tắt còi!");
```

**Ý cần trình bày:** Trích nhánh else-if trong hàm; setArmed(false) còn yêu cầu khóa chốt, không đồng nhất với web DISARM gửi thêm mở chốt.

**Nguồn đối chiếu:** S1, S11

## UC27 — Khóa và mở chốt qua Telegram

**Mục đích:** Điều khiển servo chốt trực tiếp từ chat.

**Tác nhân:** Người dùng trong chat cấu hình; ESP32; servo SG90.

**Điều kiện trước:** ESP32 Online; include/secrets.h có TELEGRAM_BOT_TOKEN và TELEGRAM_CHAT_ID hợp lệ; người dùng có quyền truy cập chat đã cấu hình. Servo có nguồn và đấu nối đúng.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Gửi /lock hoặc /unlock trong chat bot. | Telegram |
| 2 | ESP32 nhận qua getUpdates và kiểm tra TELEGRAM_CHAT_ID. | networkTask; Telegram Bot API |
| 3 | Gọi requestLockState(true) với /lock hoặc false với /unlock; không đổi armed. | ESP32; doorQueue |
| 4 | Task servo xử lý góc khóa 0° hoặc mở 160°, sau đó ngắt PWM theo luồng điều khiển hiện hành. | ESP32; servo SG90 |
| 5 | Bot báo đã gửi lệnh; kiểm tra /status và chốt thật trước khi kết luận đã đóng/mở thành công. | Telegram; ESP32; sản phẩm thực tế |

**Kết quả:** Yêu cầu vị trí servo được gửi độc lập với chế độ bảo vệ.

**Ngoại lệ và lưu ý:** ESP32 polling getUpdates khoảng 3 giây, không phải thời gian phản hồi bảo đảm; HTTP các kênh dùng chung task mạng nên có thể làm chậm. Lần polling đầu lấy rồi bỏ qua update cũ; update_id chỉ lưu RAM. Chỉ so khớp chat ID, chưa kiểm tra user ID từng thành viên trong nhóm. Không có Firebase Authentication ở luồng Telegram. Không chia sẻ token. /unlock không DISARM và không đặt Exit Delay; nếu vẫn ARM, cảm biến có thể kích báo động. Không có cảm biến phản hồi vị trí cửa/chốt; dữ liệu phần mềm không chứng minh trạng thái cơ khí.

**Điều kiện demo:** Cần ESP32/servo Online. Nên kiểm tra /status trước để biết ARM/DISARM.

**Câu trình bày:** Lệnh khóa/mở chốt độc lập với bật/tắt bảo vệ, nên phải kiểm tra chế độ trước khi mở.

**Code demo — text scope:**

**File:** [src/main.cpp](src/main.cpp#L845)

**Phạm vi:** `pollTelegramCommands() — /lock và /unlock`, dòng **845–850**.

```cpp
} else if (cmd.startsWith("/lock")) {
    requestLockState(true);
    sendTelegramMessage("🔒 Đã gửi lệnh KHÓA chốt cửa (0°)!");
} else if (cmd.startsWith("/unlock")) {
    requestLockState(false);
    sendTelegramMessage("🔓 Đã gửi lệnh MỞ chốt cửa (160°)!");
```

**Ý cần trình bày:** Chỉ yêu cầu vị trí servo, không đổi armed; tin bot không phải cảm biến xác nhận chốt.

**Nguồn đối chiếu:** S1, S11

## UC28 — Tắt còi qua Telegram

**Mục đích:** Dừng alarm từ xa mà vẫn giữ chế độ bảo vệ.

**Tác nhân:** Người dùng trong chat cấu hình; ESP32.

**Điều kiện trước:** ESP32 Online; include/secrets.h có TELEGRAM_BOT_TOKEN và TELEGRAM_CHAT_ID hợp lệ; người dùng có quyền truy cập chat đã cấu hình.

| Bước | Thực hiện | Thiết bị / nền tảng |
| --- | --- | --- |
| 1 | Khi còi đang hú, gửi /silence. | Telegram |
| 2 | ESP32 polling và kiểm tra chat ID trước khi chạy silenceAlarm(). | networkTask; Telegram Bot API |
| 3 | Xóa alarm và đặt exitDelayUntilMs bằng thời điểm hiện tại cộng 10 giây. | ESP32 SharedState |
| 4 | Task đầu ra dừng còi; bot trả tin xác nhận. Chế độ armed và vị trí chốt không bị lệnh này thay đổi. | ESP32; buzzer; Telegram |
| 5 | Kiểm tra /status; sau thời gian tạm hoãn, báo động có thể kích lại nếu còn xâm nhập. | Telegram; PIR; sonar; ESP32 |

**Kết quả:** Còi ngừng theo trạng thái mới và nhánh báo động tại chỗ tạm hoãn 10 giây.

**Ngoại lệ và lưu ý:** ESP32 polling getUpdates khoảng 3 giây, không phải thời gian phản hồi bảo đảm; HTTP các kênh dùng chung task mạng nên có thể làm chậm. Lần polling đầu lấy rồi bỏ qua update cũ; update_id chỉ lưu RAM. Chỉ so khớp chat ID, chưa kiểm tra user ID từng thành viên trong nhóm. Không có Firebase Authentication ở luồng Telegram. Không chia sẻ token. Không dừng mail/Telegram đứng gần hoặc đi ngang, không DISARM và không mở cửa. Khác với Mute của trình duyệt.

**Điều kiện demo:** Cần thiết bị Online đang báo động để chứng minh còi thật ngừng.

**Câu trình bày:** /silence tắt còi và hoãn báo động 10 giây; không tắt bảo vệ hoặc các kênh thông báo.

**Code demo — text scope:**

**File:** [src/main.cpp](src/main.cpp#L851)

**Phạm vi:** `pollTelegramCommands() — /silence`, dòng **851–853**.

```cpp
} else if (cmd.startsWith("/silence")) {
    silenceAlarm();
    sendTelegramMessage("🔇 Đã TẮT còi báo động!");
```

**Ý cần trình bày:** Nhánh gọi silenceAlarm; tham khảo code hàm này ở UC11 để giải thích khoảng hoãn và việc giữ nguyên armed.

**Nguồn đối chiếu:** S1, S2, S11
