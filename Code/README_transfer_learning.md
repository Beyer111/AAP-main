# AAP Transfer Learning for NCAA Datasets

这个模块实现了 AAP (Affinity Prediction) 框架的迁移学习训练，专门用于 NCAA (Non-Canonical Amino Acids) 数据集。

## 功能特性

- **预训练权重加载**: 支持从现有 AAP 模型加载预训练权重
- **分层训练策略**: 冻结底层网络 → 全参数微调 → 继续微调
- **数据增强**: 添加高斯噪声模拟蛋白质柔性
- **早停机制**: 防止过拟合
- **学习率调度**: 自适应调整学习率
- **完整日志记录**: 保存训练历史和模型检查点

## 文件结构

```
Code/
├── transfer_learning_trainer.py    # 核心训练器类
├── transfer_learning_config.py     # 配置管理
├── run_transfer_learning.py        # 训练启动脚本
├── modified_dataloader.py          # NCAA 数据集适配器
└── README_transfer_learning.md     # 本文档
```

## 快速开始

### 1. 环境准备

确保已安装必要的依赖：
```bash
pip install torch torchvision numpy pandas scikit-learn
```

### 2. 数据准备

确保 NCAA 数据集已正确准备：
- `ncaa_workspace/affinity_labels/affinity_labels.csv`
- `ncaa_workspace/raw_Data/` (包含 CSX 和 CMH 数据)
- `ncaa_workspace/processed_data/`
- `Weights/` (包含预训练权重文件)

### 3. 运行训练

#### 基本用法
```bash
python run_transfer_learning.py
```

#### 使用预设配置
```bash
# 保守配置（推荐用于 NCAA 数据集）
python run_transfer_learning.py --preset conservative --weights CaH

# 激进配置（更快收敛）
python run_transfer_learning.py --preset aggressive --weights DASH
```

#### 自定义参数
```bash
python run_transfer_learning.py \
    --epochs 50 \
    --batch-size 16 \
    --freeze-epochs 15 \
    --weights FCE \
    --ligand-type CSX
```

## 配置选项

### 预设配置

- `default`: 默认配置，使用 CaH 预训练权重
- `conservative`: 保守配置，更长的冻结期，更小的学习率
- `aggressive`: 激进配置，更短的冻结期，更大的学习率
- `no_augmentation`: 无数据增强配置
- `high_augmentation`: 强数据增强配置

### 预训练权重

- `CaH`: 钙离子通道相关权重 (推荐)
- `DASH`: DASH 相关权重
- `FCE`: FCE 相关权重
- `HydroS`: HydroS 相关权重

### 主要参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--epochs` | 100 | 训练轮数 |
| `--batch-size` | 32 | 批次大小 |
| `--freeze-epochs` | 20 | 冻结底层网络的轮数 |
| `--lr` | 1e-5 | 基础学习率 |
| `--weights` | CaH | 预训练权重选择 |
| `--ligand-type` | CSX | 配体类型 (CSX/CMH) |

## 训练策略

### 三阶段训练

1. **冻结阶段** (前 20 轮):
   - 冻结底层网络 (嵌入层、卷积层、自注意力层)
   - 只训练分类器层
   - 使用较小的学习率 (1e-6)

2. **全参数微调阶段** (接下来 30 轮):
   - 解冻所有网络层
   - 全参数微调
   - 使用中等学习率 (1e-3 用于分类器，1e-5 用于底层)

3. **继续微调阶段** (剩余轮数):
   - 继续全参数微调
   - 学习率调度器自动调整

### 数据增强

- 添加高斯噪声到蛋白质坐标数据
- 噪声标准差默认为 0.1
- 可以模拟蛋白质的柔性运动

### 防过拟合措施

- **早停机制**: 验证损失 15 轮无改善时停止
- **学习率调度**: 验证损失无改善时降低学习率
- **权重衰减**: L2 正则化 (1e-4)
- **Dropout**: 分类器中使用 0.2 dropout

## 输出文件

训练完成后会在以下目录生成文件：

```
models/[experiment_name]/
└── [experiment_name].pth                 # 训练好的模型

logs/[experiment_name]/
└── [experiment_name]_history.json        # 训练历史记录

checkpoints/[experiment_name]/
└── checkpoint_epoch_[N].pth              # 定期检查点
```

## 监控训练

训练历史记录包含：
- 训练损失和验证损失
- 学习率变化
- 每个 epoch 的指标

可以使用以下代码可视化训练过程：
```python
import json
import matplotlib.pyplot as plt

# 加载历史记录
with open('logs/experiment_name/experiment_name_history.json', 'r') as f:
    history = json.load(f)

# 绘制损失曲线
plt.plot(history['train_loss'], label='Train Loss')
plt.plot(history['val_loss'], label='Validation Loss')
plt.xlabel('Epoch')
plt.ylabel('Loss')
plt.legend()
plt.show()
```

## 故障排除

### 常见问题

1. **CUDA 内存不足**
   - 减小 `batch_size`
   - 使用 `--batch-size 16` 或更小

2. **训练不收敛**
   - 尝试 `conservative` 预设配置
   - 增加 `freeze_epochs`
   - 减小学习率

3. **过拟合**
   - 启用数据增强: `--augmentation`
   - 增加权重衰减
   - 早停 patience 调小

4. **数据加载错误**
   - 检查 NCAA 数据集路径
   - 确认 `affinity_labels.csv` 存在
   - 验证配体类型 (`CSX` 或 `CMH`)

### 调试模式

启用详细日志：
```bash
export PYTHONPATH=$PYTHONPATH:$(pwd)
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
from transfer_learning_trainer import TransferLearningTrainer
# 你的调试代码
"
```

## 扩展功能

### 自定义数据增强

在 `transfer_learning_trainer.py` 中修改 `add_gaussian_noise` 方法：

```python
def add_gaussian_noise(self, data, noise_std=0.1):
    # 添加你的自定义增强逻辑
    # 例如：随机旋转、缩放等
    pass
```

### 添加新的预训练权重

在 `transfer_learning_config.py` 中添加：

```python
PRETRAINED_WEIGHTS = {
    # 现有权重...
    'your_model': PROJECT_ROOT / 'Weights' / 'your_model.pt',
}
```

### 自定义评估指标

在训练器中添加额外的评估指标：

```python
def validate_epoch(self, dataloader):
    # 添加 RMSE、MAE、R² 等指标
    pass
```

## 引用

如果在研究中使用此代码，请引用：

```
AAP Transfer Learning for NCAA Datasets
用于非天然氨基酸亲和力预测的迁移学习框架
```

## 许可证

本项目遵循与原始 AAP 框架相同的许可证。