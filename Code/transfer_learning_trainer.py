"""
AAP Transfer Learning 训练脚本
支持 NCAA 数据集的迁移学习训练

功能：
1. 加载预训练权重（Transfer Learning）
2. 冻结底层网络（Freeze Layers）
3. 全参数微调
4. 防过拟合措施（Early Stopping，数据增强）
"""

import os
import sys
import torch
from torch import nn, optim
from torch.utils.data import DataLoader, random_split
import numpy as np
from pathlib import Path
import copy
from datetime import datetime
import json

# 添加路径
sys.path.append('../ncaa_workspace/data_cutter')

# 导入 AAP 组件
from modified_dataloader import ModifiedCustomDataset
from fncc_ens.modelSelfAtten import Model as AAP_Model

# 导入 NCAA 数据集
try:
    from ncaa_dataloader import NCAA_Dataset
    from feature_extractor import AAP_FeatureExtractor
except ImportError:
    print("警告：NCAA 数据集模块未找到，将使用模拟数据")
    NCAA_Dataset = None
    AAP_FeatureExtractor = None


class TransferLearningTrainer:
    """
    AAP Transfer Learning 训练器

    实现：
    1. 加载预训练权重
    2. 冻结底层网络
    3. 全参数微调
    4. 防过拟合措施
    """

    def __init__(self, config):
        """
        初始化训练器

        Args:
            config: 配置字典
        """
        self.config = config
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"使用设备: {self.device}")

        # 创建模型
        self.model = self._create_model()
        self.model.to(self.device)

        # 创建优化器
        self.optimizer = self._create_optimizer()

        # 创建损失函数
        self.criterion = nn.L1Loss()  # MAE 损失

        # 早停机制
        self.early_stopping = EarlyStopping(
            patience=config.get('early_stopping_patience', 10),
            min_delta=config.get('early_stopping_min_delta', 0.001)
        )

        # 学习率调度器
        self.scheduler = optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizer,
            mode='min',
            factor=0.5,
            patience=5,
            min_lr=1e-6
        )

        # 训练历史
        self.history = {
            'train_loss': [],
            'val_loss': [],
            'learning_rates': [],
            'epochs': []
        }

    def _create_model(self):
        """创建模型并加载预训练权重"""
        model = AAP_Model()

        # 加载预训练权重
        pretrained_path = self.config.get('pretrained_weights_path')
        if pretrained_path and os.path.exists(pretrained_path):
            print(f"加载预训练权重: {pretrained_path}")
            try:
                state_dict = torch.load(pretrained_path, map_location=self.device)

                # 处理可能的键名不匹配
                model_state_dict = model.state_dict()
                matched_state_dict = {}

                for k, v in state_dict.items():
                    if k in model_state_dict and v.shape == model_state_dict[k].shape:
                        matched_state_dict[k] = v
                    else:
                        print(f"跳过不匹配的参数: {k}")

                model.load_state_dict(matched_state_dict, strict=False)
                print(f"成功加载 {len(matched_state_dict)}/{len(model_state_dict)} 个参数")

            except Exception as e:
                print(f"加载预训练权重失败: {e}")
                print("将使用随机初始化的权重")
        else:
            print("未找到预训练权重，将使用随机初始化")

        return model

    def _create_optimizer(self):
        """创建优化器"""
        # 分层学习率：冻结层使用较小的学习率
        param_groups = []

        # 底层参数（冻结或小学习率）
        base_lr = self.config.get('base_learning_rate', 1e-5)
        frozen_lr = self.config.get('frozen_learning_rate', 1e-6)

        # 分类器参数（较高学习率）
        classifier_lr = self.config.get('classifier_learning_rate', 1e-3)

        # 获取模型参数组
        for name, param in self.model.named_parameters():
            if 'classifier' in name:
                # 分类器层
                param_groups.append({
                    'params': param,
                    'lr': classifier_lr,
                    'weight_decay': self.config.get('weight_decay', 1e-4)
                })
            else:
                # 底层网络
                param_groups.append({
                    'params': param,
                    'lr': frozen_lr,
                    'weight_decay': self.config.get('weight_decay', 1e-4)
                })

        optimizer = optim.AdamW(param_groups)
        return optimizer

    def freeze_layers(self, freeze=True):
        """
        冻结/解冻底层网络层

        Args:
            freeze: True=冻结，False=解冻
        """
        if freeze:
            print("冻结底层网络层...")
        else:
            print("解冻所有网络层...")

        for name, param in self.model.named_parameters():
            if 'classifier' not in name:
                param.requires_grad = not freeze

        # 重新创建优化器以反映参数变化
        self.optimizer = self._create_optimizer()

    def add_gaussian_noise(self, data, noise_std=0.1):
        """
        添加高斯噪声进行数据增强（模拟蛋白质柔性）

        Args:
            data: 输入数据
            noise_std: 噪声标准差

        Returns:
            添加噪声后的数据
        """
        if not self.config.get('use_data_augmentation', False):
            return data

        # 只对坐标数据添加噪声（假设最后几个维度是坐标）
        noise = torch.randn_like(data) * noise_std
        return data + noise

    def train_epoch(self, dataloader):
        """训练一个epoch"""
        self.model.train()
        total_loss = 0.0
        num_batches = 0

        for batch_data, targets in dataloader:
            # 数据增强
            batch_data = [self.add_gaussian_noise(d) for d in batch_data]

            # 移动到设备
            batch_data = [d.to(self.device) for d in batch_data]
            targets = targets.to(self.device)

            # 前向传播
            self.optimizer.zero_grad()
            outputs = self.model(batch_data)
            loss = self.criterion(outputs.squeeze(), targets)

            # 反向传播
            loss.backward()
            self.optimizer.step()

            total_loss += loss.item()
            num_batches += 1

        return total_loss / num_batches

    def validate_epoch(self, dataloader):
        """验证一个epoch"""
        self.model.eval()
        total_loss = 0.0
        num_batches = 0

        with torch.no_grad():
            for batch_data, targets in dataloader:
                batch_data = [d.to(self.device) for d in batch_data]
                targets = targets.to(self.device)

                outputs = self.model(batch_data)
                loss = self.criterion(outputs.squeeze(), targets)

                total_loss += loss.item()
                num_batches += 1

        return total_loss / num_batches

    def train(self, train_loader, val_loader=None):
        """
        执行完整的训练过程

        Args:
            train_loader: 训练数据加载器
            val_loader: 验证数据加载器（可选）
        """
        print("="*60)
        print("开始 AAP Transfer Learning 训练")
        print("="*60)

        num_epochs = self.config.get('num_epochs', 100)
        freeze_epochs = self.config.get('freeze_epochs', 20)
        unfreeze_epochs = self.config.get('unfreeze_epochs', 20)

        best_model_state = None
        best_val_loss = float('inf')

        for epoch in range(1, num_epochs + 1):
            print(f"\nEpoch {epoch}/{num_epochs}")

            # 动态冻结/解冻策略
            if epoch <= freeze_epochs:
                # 阶段 1：冻结底层网络，只训练分类器
                self.freeze_layers(freeze=True)
                current_phase = "冻结底层网络"
            elif epoch <= freeze_epochs + unfreeze_epochs:
                # 阶段 2：解冻所有层，全参数微调
                if epoch == freeze_epochs + 1:
                    self.freeze_layers(freeze=False)
                current_phase = "全参数微调"
            else:
                # 阶段 3：继续微调
                current_phase = "继续微调"

            print(f"当前阶段: {current_phase}")

            # 训练
            train_loss = self.train_epoch(train_loader)
            print(".4f")

            # 验证
            val_loss = float('inf')
            if val_loader is not None:
                val_loss = self.validate_epoch(val_loader)
                print(".4f")

                # 学习率调度
                self.scheduler.step(val_loss)

            # 记录历史
            self.history['epochs'].append(epoch)
            self.history['train_loss'].append(train_loss)
            self.history['val_loss'].append(val_loss)
            self.history['learning_rates'].append(self.optimizer.param_groups[0]['lr'])

            # 保存最佳模型
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                best_model_state = copy.deepcopy(self.model.state_dict())
                print(".4f")

            # 早停检查
            if self.early_stopping(val_loss):
                print(f"\n早停触发！最佳验证损失: {best_val_loss:.4f}")
                break

        # 恢复最佳模型
        if best_model_state is not None:
            self.model.load_state_dict(best_model_state)
            print("已恢复最佳模型状态")

        print("\n训练完成！")
        print(".4f")
        print(f"总训练轮数: {len(self.history['epochs'])}")

        return self.history

    def save_model(self, save_path):
        """保存模型"""
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'config': self.config,
            'history': self.history
        }, save_path)
        print(f"模型已保存到: {save_path}")

    def save_history(self, save_path):
        """保存训练历史"""
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, 'w') as f:
            json.dump(self.history, f, indent=2)
        print(f"训练历史已保存到: {save_path}")


class EarlyStopping:
    """早停机制"""

    def __init__(self, patience=10, min_delta=0.001):
        self.patience = patience
        self.min_delta = min_delta
        self.counter = 0
        self.best_loss = None
        self.early_stop = False

    def __call__(self, val_loss):
        if self.best_loss is None:
            self.best_loss = val_loss
        elif val_loss < self.best_loss - self.min_delta:
            self.best_loss = val_loss
            self.counter = 0
        else:
            self.counter += 1
            if self.counter >= self.patience:
                self.early_stop = True
                return True
        return False


def create_ncaa_data_loader(config):
    """
    创建 NCAA 数据加载器

    Args:
        config: 配置字典

    Returns:
        训练和验证数据加载器
    """
    if NCAA_Dataset is None:
        print("NCAA 数据集不可用，使用模拟数据")
        return None, None

    # 创建数据集
    dataset = ModifiedCustomDataset(
        use_ncaa_dataset=True,
        affinity_labels_csv=config.get('affinity_labels_csv'),
        raw_data_dir=config.get('raw_data_dir'),
        processed_data_dir=config.get('processed_data_dir'),
        ligand_type=config.get('ligand_type', 'CSX')
    )

    # 划分训练/验证集
    val_split = config.get('val_split', 0.2)
    train_size = int((1 - val_split) * len(dataset))
    val_size = len(dataset) - train_size

    train_dataset, val_dataset = random_split(
        dataset, [train_size, val_size],
        generator=torch.Generator().manual_seed(42)
    )

    # 创建数据加载器
    train_loader = DataLoader(
        train_dataset,
        batch_size=config.get('batch_size', 32),
        shuffle=True,
        num_workers=config.get('num_workers', 0)
    )

    val_loader = DataLoader(
        val_dataset,
        batch_size=config.get('batch_size', 32),
        shuffle=False,
        num_workers=config.get('num_workers', 0)
    )

    return train_loader, val_loader


def main():
    """主函数"""

    # 配置参数
    config = {
        # 数据集配置
        'affinity_labels_csv': '../ncaa_workspace/affinity_labels.csv',
        'raw_data_dir': '../ncaa_workspace/raw_Data',
        'processed_data_dir': '../ncaa_workspace/processed_data',
        'ligand_type': 'CSX',

        # 预训练权重
        'pretrained_weights_path': '../Weights/CaH.pt',  # 或其他权重文件

        # 训练配置
        'num_epochs': 100,
        'batch_size': 32,
        'val_split': 0.2,

        # 冻结策略
        'freeze_epochs': 20,      # 前 20 轮冻结底层
        'unfreeze_epochs': 20,    # 接下来 20 轮全参数微调

        # 学习率配置
        'base_learning_rate': 1e-5,
        'frozen_learning_rate': 1e-6,     # 冻结层学习率
        'classifier_learning_rate': 1e-3, # 分类器学习率
        'weight_decay': 1e-4,

        # 数据增强
        'use_data_augmentation': True,
        'noise_std': 0.1,

        # 早停机制
        'early_stopping_patience': 10,
        'early_stopping_min_delta': 0.001,

        # 保存配置
        'model_save_path': f'./models/ncaa_transfer_learning_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pth',
        'history_save_path': f'./logs/training_history_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json',

        # 其他
        'num_workers': 0,
        'random_seed': 42
    }

    # 设置随机种子
    torch.manual_seed(config['random_seed'])
    np.random.seed(config['random_seed'])

    print("AAP Transfer Learning 配置:")
    for k, v in config.items():
        print(f"  {k}: {v}")

    # 创建数据加载器
    print("\n创建数据加载器...")
    train_loader, val_loader = create_ncaa_data_loader(config)

    if train_loader is None:
        print("无法创建数据加载器，退出")
        return

    print(f"训练集大小: {len(train_loader.dataset)}")
    print(f"验证集大小: {len(val_loader.dataset)}")

    # 创建训练器
    print("\n初始化 Transfer Learning 训练器...")
    trainer = TransferLearningTrainer(config)

    # 开始训练
    history = trainer.train(train_loader, val_loader)

    # 保存模型和历史
    trainer.save_model(config['model_save_path'])
    trainer.save_history(config['history_save_path'])

    print("\n" + "="*60)
    print("Transfer Learning 训练完成！")
    print("="*60)
    print(f"模型保存路径: {config['model_save_path']}")
    print(f"历史记录路径: {config['history_save_path']}")


if __name__ == "__main__":
    main()