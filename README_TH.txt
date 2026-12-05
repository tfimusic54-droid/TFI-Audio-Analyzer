TFI AUDIO ANALYZER — โปรเจกต์ต้นฉบับสำหรับสร้าง APK

คุณสมบัติ
- อ่านเสียงจากไมโครโฟน Android ผ่าน AudioRecord
- วิเคราะห์ FFT แบบต่อเนื่อง
- แสดงระดับ SUB / LOW-MID / HIGH-MID / TREBLE
- ตรวจจับ Beat แบบพื้นฐาน
- ประมวลผลในเครื่อง ไม่ส่งเสียงออกอินเทอร์เน็ต

ข้อกำหนด
- Android 6.0 ขึ้นไป (ตั้ง minapi 23)
- APK ที่สร้างสำหรับ arm64-v8a
- ต้องอนุญาตสิทธิ์ไมโครโฟนเมื่อแอปถาม

ไฟล์สำคัญ
- main.py: โค้ดแอป
- buildozer.spec: การตั้งค่าสำหรับ Buildozer
- .github/workflows/build-apk.yml: สร้าง APK บน GitHub Actions

วิธีสร้าง APK โดยไม่ต้องใช้คอมพิวเตอร์ส่วนตัว
1. แตกไฟล์ ZIP
2. สร้าง GitHub repository ใหม่ แล้วอัปโหลดไฟล์ทั้งหมดในโฟลเดอร์นี้
3. เข้าแท็บ Actions ของ repository
4. เลือก workflow ชื่อ Build Android APK แล้วกด Run workflow
5. เมื่อทำงานเสร็จ เปิดรายการ workflow run ล่าสุด แล้วดาวน์โหลด artifact ชื่อ TFI-Audio-Analyzer-APK
6. แตกไฟล์ artifact แล้วติดตั้ง APK บน Android

หมายเหตุสำคัญ
- ไฟล์ ZIP นี้เป็นซอร์สโปรเจกต์พร้อมตั้งค่าสร้าง APK ไม่ใช่ไฟล์ APK ที่คอมไพล์แล้ว
- การ build ครั้งแรกอาจใช้เวลานานและอาจต้องแก้ dependency หาก Buildozer / python-for-android เปลี่ยนแปลง
- หากติดตั้ง APK ไม่ได้ ให้ตรวจว่าอนุญาตติดตั้งแอปจากแหล่งที่มานี้แล้ว
- Beat detection เป็นอัลกอริทึมพื้นฐาน อาจตรวจจับเสียงกระแทกหรือเสียงดังเป็น Beat ได้
