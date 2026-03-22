import torch
import torch.nn as nn
import base64
from io import BytesIO
from PIL import Image
from ultralytics import YOLO
import timm
from torchvision import transforms
import numpy as np

# ==========================================
# 核心网络：多模态双头诊断模型 (Multi-Modal & Multi-Task)
# ==========================================
class MultiModalDiagnosisModel(nn.Module):
    def __init__(self, num_classes=4):
        super().__init__()
        # 1. 视觉特征提取器 (Swin Transformer Backbone)
        # num_classes=0 表示去掉原有的分类头，只输出特征向量 (1024维)
        self.swin = timm.create_model("swin_base_patch4_window7_224", pretrained=True, num_classes=0)
        num_visual_features = self.swin.num_features

        # 2. 环境特征编码器 (Environmental MLP)
        # 输入维度 6 = 温度(1) + 湿度(1) + 天气状况的One-hot编码(4种: sunny, cloudy, rainy, overcast)
        self.env_mlp = nn.Sequential(
            nn.Linear(6, 32),
            nn.ReLU(),
            nn.Linear(32, 64),
            nn.ReLU()
        )

        # 3. 融合层与多任务头 (Multi-task Heads)
        fusion_dim = num_visual_features + 64

        # 分类头: 判断是哪种胁迫 (输出 4 个类别的 logits)
        self.cls_head = nn.Sequential(
            nn.Linear(fusion_dim, 256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, num_classes)
        )

        # 回归头: 判断受损程度 (Sigmoid 将输出严格限制在 0~1 之间)
        self.reg_head = nn.Sequential(
            nn.Linear(fusion_dim, 128),
            nn.ReLU(),
            nn.Linear(128, 1),
            nn.Sigmoid()
        )

    def forward(self, x_img, x_env):
        # 提取图像特征 [BatchSize, 1024]
        v_feat = self.swin(x_img)
        # 提取环境特征 [BatchSize, 64]
        e_feat = self.env_mlp(x_env)
        # 拼接特征 [BatchSize, 1088]
        fused = torch.cat([v_feat, e_feat], dim=1)
        
        # 双头输出
        out_cls = self.cls_head(fused)
        out_reg = self.reg_head(fused)
        return out_cls, out_reg

# ==========================================
# AI 推理引擎：负责流水线调度
# ==========================================
class AIEngine:
    def __init__(self):
        # 充分利用 RTX 5060 Ti 的 CUDA 算力
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # 1. 加载目标检测模型 (YOLOv11)
        self.yolo = YOLO("yolov11n.pt").to(self.device)
        
        # 2. 加载自定义的多模态双头模型
        self.multimodal_model = MultiModalDiagnosisModel(num_classes=4).to(self.device)
        self.multimodal_model.eval() # 设置为推理模式

        # 胁迫类别映射 (与前端匹配)
        self.classes = ['healthy', 'heat', 'cold', 'pest'] # 健康, 高温(日灼), 低温(冻害), 虫害
        
        # 图像预处理 (缩放至 Swin 需要的 224x224，并标准化)
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

    async def process(self, image_base64, environment):
        # 1. 解码图像
        img = self._decode_image(image_base64)
        
        # 2. YOLO 检测 ROI
        boxes = self._detect_roi(img)
        
        # 如果 YOLO 没找到叶片，我们使用整张图作为备选
        crop_img = img
        if len(boxes) > 0:
            x1, y1, x2, y2 = map(int, boxes[0][:4])
            crop_img = img.crop((x1, y1, x2, y2))
            
        # 3. 多模态诊断
        stress_type, confidence, severity = self._multimodal_infer(crop_img, environment)

        return {
            "bounding_boxes": boxes,
            "stress_type": stress_type,
            "confidence": float(confidence),
            "severity_percentage": float(severity),
            "temperature": environment.temperature,
            "humidity": environment.humidity,
            "weather_condition": environment.condition
        }

    def _decode_image(self, base64_str):
        # 处理前端传来的 base64，兼容不同的图片格式头
        if "," in base64_str:
            base64_str = base64_str.split(",")[1]
        img_data = base64.b64decode(base64_str)
        return Image.open(BytesIO(img_data)).convert("RGB")

    def _detect_roi(self, img):
        # 使用 YOLO 推理，关闭打印，提高速度
        results = self.yolo(img, verbose=False)
        boxes = results[0].boxes.xyxy.cpu().numpy().tolist()
        return boxes

    def _encode_environment(self, env):
        # 将天气参数转化为 Tensor
        temp_norm = env.temperature / 50.0  # 简单归一化: 假设最高50度
        hum_norm = env.humidity / 100.0     # 湿度归一化: 0-1
        
        # 天气状况 One-hot 编码 ['sunny', 'cloudy', 'rainy', 'overcast']
        weather_dict = {'sunny': [1,0,0,0], 'cloudy': [0,1,0,0], 'rainy': [0,0,1,0], 'overcast': [0,0,0,1]}
        weather_vec = weather_dict.get(env.condition, [1,0,0,0]) # 默认晴天
        
        # 拼接特征: [温度, 湿度, 天气1, 天气2, 天气3, 天气4]
        env_vector = [temp_norm, hum_norm] + weather_vec
        return torch.tensor(env_vector, dtype=torch.float32).unsqueeze(0).to(self.device)

    def _multimodal_infer(self, crop_img, env):
        # 将图像转化为 Tensor
        img_tensor = self.transform(crop_img).unsqueeze(0).to(self.device)
        # 将环境数据转化为 Tensor
        env_tensor = self._encode_environment(env)

        # 禁用梯度计算，加速推理
        with torch.no_grad():
            out_cls, out_reg = self.multimodal_model(img_tensor, env_tensor)
            
            # 处理分类结果
            probs = torch.softmax(out_cls, dim=1)[0]
            class_idx = torch.argmax(probs).item()
            confidence = probs[class_idx].item()
            stress_type = self.classes[class_idx]
            
            # 处理回归结果 (0~1 转换为百分比)
            severity = out_reg.item() * 100.0
            
        return stress_type, confidence, round(severity, 2)