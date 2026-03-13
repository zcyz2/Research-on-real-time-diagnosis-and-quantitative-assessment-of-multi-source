"""
数据集准备工具
用于组织和验证训练数据
"""
import os
import shutil
from pathlib import Path

def create_dataset_structure():
    """创建数据集目录结构"""
    base_path = Path('../datasets/plant_stress')
    
    # YOLO 检测数据集
    for split in ['train', 'val', 'test']:
        (base_path / 'images' / split).mkdir(parents=True, exist_ok=True)
        (base_path / 'labels' / split).mkdir(parents=True, exist_ok=True)
    
    # 分类数据集
    classes = ['drought', 'nutrient', 'disease', 'pest', 'heat', 'cold', 'healthy']
    for split in ['train', 'val']:
        for cls in classes:
            (base_path / 'classification' / split / cls).mkdir(parents=True, exist_ok=True)
    
    print("✓ 数据集目录结构创建完成")

def validate_dataset():
    """验证数据集完整性"""
    base_path = Path('../datasets/plant_stress')
    
    # 检查 YOLO 数据集
    for split in ['train', 'val']:
        img_dir = base_path / 'images' / split
        label_dir = base_path / 'labels' / split
        
        if img_dir.exists():
            images = list(img_dir.glob('*.jpg')) + list(img_dir.glob('*.png'))
            labels = list(label_dir.glob('*.txt'))
            print(f"{split} 集: {len(images)} 张图片, {len(labels)} 个标签")
    
    # 检查分类数据集
    classes = ['drought', 'nutrient', 'disease', 'pest', 'heat', 'cold', 'healthy']
    for split in ['train', 'val']:
        print(f"\n{split} 分类数据集:")
        for cls in classes:
            cls_dir = base_path / 'classification' / split / cls
            if cls_dir.exists():
                count = len(list(cls_dir.glob('*.jpg')) + list(cls_dir.glob('*.png')))
                print(f"  {cls}: {count} 张")

if __name__ == '__main__':
    print("=== 数据集准备工具 ===\n")
    create_dataset_structure()
    print("\n=== 数据集统计 ===")
    validate_dataset()
