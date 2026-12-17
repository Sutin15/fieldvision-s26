# Field Vision S26

เว็บแอปตรวจจับ ติดตาม นับวัตถุ และวัดความเร็วจากกล้องมือถือ ประมวลผลบนเครื่องด้วย TensorFlow.js + COCO-SSD

- เปิดใช้: https://sutin15.github.io/fieldvision-s26/
- ทดสอบ: `node test/test.js FieldVision_S26.html`

## โมเดลเครื่องจักรเหมือง (โหมด ⛏️ ทดลอง)
- `models/mine_yolo11n.onnx` — YOLO11n (Ultralytics, AGPL-3.0) เทรนจากภาพหน้างาน Zone 3 + ภาพ Wikimedia Commons (เครดิตใน `models/ATTRIBUTION.csv`)
- ป้ายฝึกสร้างโดย YOLO-World (teacher) + กฎคำค้น + แก้ด้วยมือบางภาพ — ยังไม่ได้ตรวจโดยคนครบทุกภาพ
- สคริปต์เทรน: `train/tools/` (ข้อมูลภาพไม่อยู่ใน repo)
