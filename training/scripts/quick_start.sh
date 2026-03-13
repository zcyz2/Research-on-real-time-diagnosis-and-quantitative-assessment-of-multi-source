#!/bin/bash
# 快速启动训练

echo "=== 植物胁迫诊断模型训练 ==="
echo ""

# 1. 准备数据集
echo "1. 准备数据集目录..."
python prepare_dataset.py

# 2. 训练 YOLO
echo ""
echo "2. 开始训练 YOLO 检测模型..."
python train_yolo.py

# 3. 训练分类器
echo ""
echo "3. 开始训练分类模型..."
python train_classifier.py

echo ""
echo "✓ 训练完成！模型已保存到 ../models/"
