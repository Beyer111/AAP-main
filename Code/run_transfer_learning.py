#!/usr/bin/env python3
"""
AAP Transfer Learning 训练启动脚本

使用方法：
python run_transfer_learning.py [选项]

选项：
--preset PRESET        使用预设配置 (default, conservative, aggressive, no_augmentation, high_augmentation)
--weights WEIGHTS      预训练权重 (CaH, DASH, FCE, HydroS)
--epochs EPOCHS        训练轮数
--batch-size BATCH     批次大小
--freeze-epochs FREEZE 冻结轮数
--help                 显示帮助信息

示例：
python run_transfer_learning.py --preset conservative --weights CaH --epochs 50
"""

import argparse
import sys
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from transfer_learning_config import get_preset_config, create_experiment_dirs
from transfer_learning_trainer import TransferLearningTrainer, create_ncaa_data_loader

def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='AAP Transfer Learning 训练启动脚本',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例：
  python run_transfer_learning.py
  python run_transfer_learning.py --preset conservative --weights CaH
  python run_transfer_learning.py --epochs 50 --batch-size 16 --freeze-epochs 15
  python run_transfer_learning.py --preset aggressive --weights DASH --epochs 30

预设配置：
  default: 默认配置，使用 CaH 预训练权重
  conservative: 保守配置，更长的冻结期，更小的学习率
  aggressive: 激进配置，更短的冻结期，更大的学习率
  no_augmentation: 无数据增强配置
  high_augmentation: 强数据增强配置

预训练权重：
  CaH: 钙离子通道相关权重
  DASH: DASH 相关权重
  FCE: FCE 相关权重
  HydroS: HydroS 相关权重
        """
    )

    parser.add_argument(
        '--preset',
        choices=['default', 'conservative', 'aggressive', 'no_augmentation', 'high_augmentation'],
        default='default',
        help='使用预设配置'
    )

    parser.add_argument(
        '--weights',
        choices=['CaH', 'DASH', 'FCE', 'HydroS'],
        default=None,
        help='预训练权重选择'
    )

    parser.add_argument(
        '--epochs',
        type=int,
        help='训练轮数'
    )

    parser.add_argument(
        '--batch-size',
        type=int,
        help='批次大小'
    )

    parser.add_argument(
        '--freeze-epochs',
        type=int,
        help='冻结底层网络的轮数'
    )

    parser.add_argument(
        '--lr',
        type=float,
        help='基础学习率'
    )

    parser.add_argument(
        '--augmentation',
        action='store_true',
        default=None,
        help='启用数据增强'
    )

    parser.add_argument(
        '--no-augmentation',
        action='store_true',
        help='禁用数据增强'
    )

    parser.add_argument(
        '--experiment-name',
        help='实验名称'
    )

    parser.add_argument(
        '--ligand-type',
        choices=['CSX', 'CMH'],
        help='配体类型'
    )

    return parser.parse_args()

def validate_environment():
    """验证运行环境"""
    print("验证运行环境...")

    # 检查必要的文件和目录
    required_paths = [
        'ncaa_workspace/affinity_labels',
        'ncaa_workspace/raw_Data',
        'ncaa_workspace/processed_data',
        'Weights',
    ]

    missing_paths = []
    for path_str in required_paths:
        path = project_root / path_str
        if not path.exists():
            missing_paths.append(str(path))

    if missing_paths:
        print("警告：以下路径不存在：")
        for path in missing_paths:
            print(f"  - {path}")
        print("请确保 NCAA 数据集已正确准备")
        return False

    # 检查预训练权重
    weights_dir = project_root / 'Weights'
    weight_files = list(weights_dir.glob('*.pt'))
    if not weight_files:
        print("警告：未找到预训练权重文件 (*.pt)")
        print("请确保 Weights 目录包含预训练模型")
        return False

    print(f"找到 {len(weight_files)} 个预训练权重文件")
    for wf in weight_files:
        print(f"  - {wf.name}")

    return True

def main():
    """主函数"""
    print("="*60)
    print("AAP Transfer Learning 训练启动器")
    print("="*60)

    # 解析参数
    args = parse_arguments()

    # 验证环境
    if not validate_environment():
        print("\n环境验证失败，请检查上述问题后重试")
        sys.exit(1)

    # 获取配置
    print(f"\n使用预设配置: {args.preset}")

    # 构建覆盖参数
    overrides = {}
    if args.weights:
        overrides['pretrained_weights_key'] = args.weights
    if args.epochs:
        overrides['num_epochs'] = args.epochs
    if args.batch_size:
        overrides['batch_size'] = args.batch_size
    if args.freeze_epochs:
        overrides['freeze_epochs'] = args.freeze_epochs
    if args.lr:
        overrides['base_learning_rate'] = args.lr
    if args.experiment_name:
        overrides['experiment_name'] = args.experiment_name
    if args.ligand_type:
        overrides['ligand_type'] = args.ligand_type

    # 处理数据增强参数
    if args.augmentation:
        overrides['use_data_augmentation'] = True
    if args.no_augmentation:
        overrides['use_data_augmentation'] = False

    try:
        config = get_preset_config(args.preset, **overrides)
    except ValueError as e:
        print(f"配置错误: {e}")
        sys.exit(1)

    # 创建实验目录
    dirs = create_experiment_dirs(config)
    config.update(dirs)

    # 更新保存路径
    from transfer_learning_config import get_experiment_name
    exp_name = get_experiment_name(config)
    config['model_save_path'] = os.path.join(dirs['model_dir'], f'{exp_name}.pth')
    config['history_save_path'] = os.path.join(dirs['log_dir'], f'{exp_name}_history.json')

    print("\n实验配置:")
    print(f"  实验名称: {exp_name}")
    print(f"  预训练权重: {config['pretrained_weights_path']}")
    print(f"  训练轮数: {config['num_epochs']}")
    print(f"  批次大小: {config['batch_size']}")
    print(f"  冻结轮数: {config['freeze_epochs']}")
    print(f"  数据增强: {config['use_data_augmentation']}")
    print(f"  配体类型: {config['ligand_type']}")

    print("\n创建数据加载器...")
    try:
        train_loader, val_loader = create_ncaa_data_loader(config)
        if train_loader is None:
            print("创建数据加载器失败")
            sys.exit(1)

        print(f"  训练集大小: {len(train_loader.dataset)}")
        print(f"  验证集大小: {len(val_loader.dataset)}")
    except Exception as e:
        print(f"创建数据加载器时出错: {e}")
        sys.exit(1)

    print("\n初始化训练器...")
    try:
        trainer = TransferLearningTrainer(config)
    except Exception as e:
        print(f"初始化训练器时出错: {e}")
        sys.exit(1)

    print("\n开始训练...")
    print("="*60)

    try:
        # 执行训练
        history = trainer.train(train_loader, val_loader)

        # 保存结果
        trainer.save_model(config['model_save_path'])
        trainer.save_history(config['history_save_path'])

        print("\n" + "="*60)
        print("训练完成！")
        print("="*60)
        print(f"模型保存路径: {config['model_save_path']}")
        print(f"历史记录路径: {config['history_save_path']}")
        print(f"最终训练损失: {history['train_loss'][-1]:.4f}")
        print(f"最终验证损失: {history['val_loss'][-1]:.4f}")

    except KeyboardInterrupt:
        print("\n训练被用户中断")
        # 仍然保存当前模型
        trainer.save_model(config['model_save_path'].replace('.pth', '_interrupted.pth'))
        trainer.save_history(config['history_save_path'].replace('.json', '_interrupted.json'))
        print("已保存中断时的模型状态")

    except Exception as e:
        print(f"\n训练过程中出错: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()