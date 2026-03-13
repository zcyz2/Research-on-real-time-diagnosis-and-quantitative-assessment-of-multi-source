from ultralytics import YOLO

# 加载预训练模型
model = YOLO('yolov11n.pt')

# 训练模型
results = model.train(
    data='../configs/yolo_config.yaml',
    epochs=100,
    imgsz=640,
    batch=16,
    name='plant_stress_yolo',
    project='../models'
)

# 验证模型
metrics = model.val()
print(f"mAP50: {metrics.box.map50}")
print(f"mAP50-95: {metrics.box.map}")
