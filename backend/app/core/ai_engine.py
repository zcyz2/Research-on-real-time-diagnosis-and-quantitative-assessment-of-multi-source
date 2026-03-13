import torch
import base64
from io import BytesIO
from PIL import Image
from ultralytics import YOLO
import timm

class AIEngine:
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.yolo = YOLO("yolov11n.pt").to(self.device)
        self.swin = timm.create_model("swin_base_patch4_window7_224", pretrained=True, num_classes=2)
        self.swin.to(self.device)
        self.swin.eval()

    async def process(self, image_base64, environment):
        img = self._decode_image(image_base64)
        boxes = self._detect_roi(img)
        stress_type, confidence, severity = self._classify_stress(img, boxes, environment)

        return {
            "bounding_boxes": boxes,
            "stress_type": stress_type,
            "confidence": confidence,
            "severity_percentage": severity,
            "temperature": environment.temperature,
            "humidity": environment.humidity,
            "weather_condition": environment.condition
        }

    def _decode_image(self, base64_str):
        img_data = base64.b64decode(base64_str.split(",")[1])
        return Image.open(BytesIO(img_data))

    def _detect_roi(self, img):
        results = self.yolo(img)
        boxes = results[0].boxes.xyxy.cpu().numpy().tolist()
        return boxes

    def _classify_stress(self, img, boxes, env):
        # Simplified classification logic
        stress_type = "Sunburn" if env.temperature > 30 else "Frostbite"
        confidence = 0.92
        severity = 45.2
        return stress_type, confidence, severity
