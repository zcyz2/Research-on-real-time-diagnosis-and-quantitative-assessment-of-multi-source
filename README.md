# 植物胁迫实时诊断系统

基于 YOLOv11 和 Swin Transformer 的植物胁迫诊断系统

## 技术栈

### 前端
- Vue 3 + Vite + TypeScript
- Element Plus
- Pinia

### 后端
- FastAPI + Python 3.10+
- PyTorch + CUDA 12.1+
- YOLOv11 + Swin Transformer

### 数据库
- MySQL 8.0+

## 安装步骤

### 1. 前端安装
```bash
cd frontend
npm install
npm run dev
```

### 2. 后端安装（使用 Conda）
```bash
cd backend
conda env create -f environment.yml
conda activate plant-diagnosis
uvicorn main:app --reload --port 8000
```

### 3. 数据库初始化
```bash
mysql -u root -p < database/init.sql
```

## 项目结构
```
├── frontend/          # Vue3 前端
├── backend/           # FastAPI 后端
├── ai_models/         # AI 模型文件
├── database/          # 数据库脚本
└── docs/              # 文档
```
