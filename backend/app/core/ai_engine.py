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
        stress_predictions = self._classify_stress(img, boxes, environment)

        return {
            "bounding_boxes": boxes,
            "stress_predictions": stress_predictions,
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

        # # 如果没有检测到，添加模拟边界框用于演示
        # if len(boxes) == 0:
        #     width, height = img.size
        #     # 在图片中心添加一个模拟边界框
        #     center_x, center_y = width // 2, height // 2
        #     box_width, box_height = width // 3, height // 3
        #     boxes = [[
        #         center_x - box_width // 2,
        #         center_y - box_height // 2,
        #         center_x + box_width // 2,
        #         center_y + box_height // 2
        #     ]]

        return boxes

    def _classify_stress(self, img, boxes, env):
        # 模拟返回所有类别的概率
        stress_types = {
            "drought": 0.15,
            "nutrient": 0.08,
            "disease": 0.12,
            "pest": 0.05,
            "heat": 0.35 if env.temperature > 30 else 0.10,
            "cold": 0.40 if env.temperature < 10 else 0.08,
            "healthy": 0.25
        }

        # 归一化概率
        total = sum(stress_types.values())
        stress_types = {k: round(v/total * 100, 1) for k, v in stress_types.items()}

        # 按概率排序
        sorted_predictions = sorted(stress_types.items(), key=lambda x: x[1], reverse=True)

        return [{"type": k, "probability": v} for k, v in sorted_predictions]
