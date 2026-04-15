"""
AAP Transfer Learning 配置文件
用于 NCAA 数据集的迁移学习训练
"""

import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

# 数据集配置
DATASET_CONFIG = {
    # NCAA 数据集路径
    'affinity_labels_csv': PROJECT_ROOT / 'ncaa_workspace' / 'affinity_labels' / 'affinity_labels.csv',
    'raw_data_dir': PROJECT_ROOT / 'ncaa_workspace' / 'raw_Data',
    'processed_data_dir': PROJECT_ROOT / 'ncaa_workspace' / 'processed_data',
    'ligand_type': 'CSX',  # 'CSX' 或 'CMH'

    # 数据集划分
    'val_split': 0.2,
    'test_split': 0.1,
    'random_seed': 42,
}

# 预训练权重配置
PRETRAINED_WEIGHTS = {
    # 可用预训练权重
    'CaH': PROJECT_ROOT / 'Weights' / 'CaH.pt',
    'DASH': PROJECT_ROOT / 'Weights' / 'DASHydero.pt',
    'FCE': PROJECT_ROOT / 'Weights' / 'FCE.pt',
    'HydroS': PROJECT_ROOT / 'Weights' / 'HydroS.pt',

    # 默认使用 CaH 权重（适用于 NCAA 数据集）
    'default_weights': 'CaH',
}

# 训练配置
TRAINING_CONFIG = {
    # 训练参数
    'num_epochs': 100,
    'batch_size': 32,
    'num_workers': 0,

    # 冻结策略
    'freeze_epochs': 20,      # 前 N 轮冻结底层网络
    'unfreeze_epochs': 30,    # 接下来 N 轮全参数微调
    # 剩余轮数继续微调

    # 学习率配置
    'base_learning_rate': 1e-5,
    'frozen_learning_rate': 1e-6,     # 冻结层学习率
    'classifier_learning_rate': 1e-3, # 分类器学习率
    'weight_decay': 1e-4,

    # 学习率调度
    'lr_scheduler_factor': 0.5,
    'lr_scheduler_patience': 5,
    'lr_scheduler_min_lr': 1e-6,

    # 数据增强
    'use_data_augmentation': True,
    'noise_std': 0.1,  # 高斯噪声标准差

    # 早停机制
    'early_stopping_patience': 15,
    'early_stopping_min_delta': 0.001,
}

# 保存配置
SAVE_CONFIG = {
    'model_save_dir': PROJECT_ROOT / 'models',
    'log_save_dir': PROJECT_ROOT / 'logs',
    'checkpoint_save_dir': PROJECT_ROOT / 'checkpoints',

    # 保存频率
    'save_every_epoch': 10,
    'save_best_model': True,
    'save_training_history': True,
}

# 设备配置
DEVICE_CONFIG = {
    'device': 'auto',  # 'auto', 'cuda', 'cpu'
    'gpu_id': 0,       # GPU 设备 ID
}

# 实验配置
EXPERIMENT_CONFIG = {
    'experiment_name': 'ncaa_transfer_learning',
    'timestamp': True,  # 在文件名中添加时间戳

    # 实验标签
    'tags': ['transfer_learning', 'ncaa', 'affinity_prediction'],
}

def get_config(pretrained_weights_key=None, **overrides):
    """
    获取完整配置

    Args:
        pretrained_weights_key: 预训练权重键名 ('CaH', 'DASH', 'FCE', 'HydroS')
        **overrides: 覆盖配置的参数

    Returns:
        配置字典
    """
    # 基础配置
    config = {}
    config.update(DATASET_CONFIG)
    config.update(TRAINING_CONFIG)
    config.update(SAVE_CONFIG)
    config.update(DEVICE_CONFIG)
    config.update(EXPERIMENT_CONFIG)

    # 设置预训练权重
    if pretrained_weights_key is None:
        pretrained_weights_key = PRETRAINED_WEIGHTS.get('default_weights', 'CaH')

    if pretrained_weights_key in PRETRAINED_WEIGHTS:
        config['pretrained_weights_path'] = PRETRAINED_WEIGHTS[pretrained_weights_key]
    else:
        raise ValueError(f"未知的预训练权重键: {pretrained_weights_key}")

    # 应用覆盖参数
    config.update(overrides)

    # 转换路径为字符串
    for key, value in config.items():
        if isinstance(value, Path):
            config[key] = str(value)

    return config

def get_experiment_name(config):
    """生成实验名称"""
    name = config['experiment_name']
    if config['timestamp']:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        name = f"{name}_{timestamp}"
    return name

def create_experiment_dirs(config):
    """创建实验目录"""
    experiment_name = get_experiment_name(config)

    dirs = {
        'model_dir': os.path.join(config['model_save_dir'], experiment_name),
        'log_dir': os.path.join(config['log_save_dir'], experiment_name),
        'checkpoint_dir': os.path.join(config['checkpoint_save_dir'], experiment_name),
    }

    for dir_path in dirs.values():
        os.makedirs(dir_path, exist_ok=True)

    return dirs

# 预设配置模板
PRESET_CONFIGS = {
    'default': {
        'description': '默认配置，使用 CaH 预训练权重',
    },

    'conservative': {
        'description': '保守配置，更长的冻结期，更小的学习率',
        'freeze_epochs': 30,
        'unfreeze_epochs': 40,
        'frozen_learning_rate': 1e-7,
        'classifier_learning_rate': 5e-4,
        'early_stopping_patience': 20,
    },

    'aggressive': {
        'description': '激进配置，更短的冻结期，更大的学习率',
        'freeze_epochs': 10,
        'unfreeze_epochs': 20,
        'frozen_learning_rate': 1e-5,
        'classifier_learning_rate': 2e-3,
        'early_stopping_patience': 10,
    },

    'no_augmentation': {
        'description': '无数据增强配置',
        'use_data_augmentation': False,
    },

    'high_augmentation': {
        'description': '强数据增强配置',
        'noise_std': 0.2,
    },
}

def get_preset_config(preset_name, pretrained_weights_key=None, **overrides):
    """
    获取预设配置

    Args:
        preset_name: 预设配置名
        pretrained_weights_key: 预训练权重键名
        **overrides: 覆盖参数

    Returns:
        配置字典
    """
    if preset_name not in PRESET_CONFIGS:
        raise ValueError(f"未知的预设配置: {preset_name}")

    # 获取基础配置
    config = get_config(pretrained_weights_key)

    # 应用预设覆盖
    preset_overrides = PRESET_CONFIGS[preset_name]
    # 移除描述，只保留配置参数
    preset_params = {k: v for k, v in preset_overrides.items() if k != 'description'}
    config.update(preset_params)

    # 应用用户覆盖
    config.update(overrides)

    return config

if __name__ == "__main__":
    # 测试配置
    config = get_config()
    print("默认配置:")
    for k, v in config.items():
        print(f"  {k}: {v}")

    print("\n预设配置:")
    for name, preset in PRESET_CONFIGS.items():
        print(f"  {name}: {preset['description']}")