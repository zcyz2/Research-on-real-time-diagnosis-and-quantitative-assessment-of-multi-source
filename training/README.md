# 植物胁迫诊断模型训练指南

## 目录结构

```
training/
├── datasets/           # 数据集目录
│   └── plant_stress/
│       ├── images/     # YOLO 检测数据集
│       │   ├── train/
│       │   ├── val/
│       │   └── test/
│       └── classification/  # 分类数据集
│           ├── train/
│           │   ├── drought/
│           │   ├── nutrient/
│           │   ├── disease/
│           │   ├── pest/
│           │   ├── heat/
│           │   ├── cold/
│           │   └── healthy/
│           └── val/
│               └── (同上)
├── configs/           # 配置文件
│   └── yolo_config.yaml
├── scripts/           # 训练脚本
│   ├── train_yolo.py
│   └── train_classifier.py
└── models/            # 训练好的模型保存目录

```

## 数据集准备

### 1. YOLO 检测数据集

用于检测植物叶片的位置。

**图片格式**：
- 放在 `datasets/plant_stress/images/train/` 等目录
- 支持 jpg, png 格式

**标注格式**（YOLO 格式）：
- 每张图片对应一个同名的 .txt 文件
- 放在 `datasets/plant_stress/labels/train/` 等目录
- 格式：`class_id x_center y_center width height`（归一化坐标）

示例：
```
0 0.5 0.5 0.3 0.4
```

### 2. 分类数据集

用于分类植物胁迫类型。

**目录结构**：
```
classification/train/
├── drought/      # 干旱胁迫图片
├── nutrient/     # 营养缺乏图片
├── disease/      # 病害图片
├── pest/         # 虫害图片
├── heat/         # 高温胁迫图片
├── cold/         # 低温胁迫图片
└── healthy/      # 健康图片
```

每个类别至少需要 100 张图片。

## 训练步骤

### 1. 训练 YOLO 检测模型

```bash
cd training/scripts
python train_yolo.py
```

训练完成后，模型保存在 `training/models/plant_stress_yolo/weights/best.pt`

### 2. 训练分类模型

```bash
cd training/scripts
python train_classifier.py
```

训练完成后，模型保存在 `training/models/swin_classifier.pth`

## 使用训练好的模型

### 更新后端配置

将训练好的模型复制到后端目录：

```bash
cp training/models/plant_stress_yolo/weights/best.pt backend/yolov11n.pt
cp training/models/swin_classifier.pth backend/swin_classifier.pth
```

### 修改 AI 引擎

编辑 `backend/app/core/ai_engine.py`，加载训练好的模型：

```python
self.yolo = YOLO("yolov11n.pt")  # 使用训练好的模型
self.swin.load_state_dict(torch.load("swin_classifier.pth"))
```

## 数据增强建议

为了提高模型性能，建议使用以下数据增强：

- 随机旋转（-15° 到 15°）
- 随机翻转（水平、垂直）
- 随机亮度调整
- 随机对比度调整
- 随机裁剪

## 训练参数调整

### YOLO 参数

在 `configs/yolo_config.yaml` 中调整：
- `epochs`: 训练轮数（建议 100-200）
- `batch`: 批次大小（根据 GPU 内存调整）
- `imgsz`: 图片大小（640 或 1280）

### 分类器参数

在 `scripts/train_classifier.py` 中调整：
- `lr`: 学习率（0.0001 - 0.001）
- `batch_size`: 批次大小（16-64）
- `epochs`: 训练轮数（50-100）

## 评估模型

训练完成后，查看以下指标：

**YOLO**：
- mAP50: 平均精度（IoU=0.5）
- mAP50-95: 平均精度（IoU=0.5-0.95）

**分类器**：
- Accuracy: 准确率
- Precision: 精确率
- Recall: 召回率
- F1-Score: F1 分数

## 常见问题

### 1. GPU 内存不足
- 减小 batch_size
- 减小图片尺寸

### 2. 训练过慢
- 使用更小的模型（yolov11n 而不是 yolov11x）
- 减少训练轮数

### 3. 过拟合
- 增加数据增强
- 使用 dropout
- 减少模型复杂度
