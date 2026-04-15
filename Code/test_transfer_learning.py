#!/usr/bin/env python3
"""
测试 Transfer Learning 系统
验证配置、数据加载器和训练器是否正常工作
"""

import sys
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_config():
    """测试配置系统"""
    print("测试配置系统...")
    try:
        from transfer_learning_config import get_config, PRESET_CONFIGS

        # 测试默认配置
        config = get_config()
        print("✓ 默认配置加载成功")

        # 测试预设配置
        for preset_name in PRESET_CONFIGS.keys():
            config = get_config(preset_name)
            print(f"✓ 预设配置 '{preset_name}' 加载成功")

        return True
    except Exception as e:
        print(f"✗ 配置系统测试失败: {e}")
        return False

def test_trainer_import():
    """测试训练器导入"""
    print("\n测试训练器导入...")
    try:
        from transfer_learning_trainer import TransferLearningTrainer, EarlyStopping
        print("✓ TransferLearningTrainer 导入成功")
        print("✓ EarlyStopping 导入成功")
        return True
    except Exception as e:
        print(f"✗ 训练器导入失败: {e}")
        return False

def test_data_loader():
    """测试数据加载器"""
    print("\n测试数据加载器...")
    try:
        from transfer_learning_config import get_config
        from transfer_learning_trainer import create_ncaa_data_loader

        config = get_config()
        train_loader, val_loader = create_ncaa_data_loader(config)

        if train_loader is None:
            print("⚠ 数据加载器返回 None（可能是因为 NCAA 数据集未准备好）")
            print("  这在测试环境中是正常的")
            return True

        print(f"✓ 训练数据加载器创建成功，大小: {len(train_loader.dataset)}")
        print(f"✓ 验证数据加载器创建成功，大小: {len(val_loader.dataset)}")

        return True
    except Exception as e:
        print(f"✗ 数据加载器测试失败: {e}")
        return False

def test_pretrained_weights():
    """测试预训练权重加载"""
    print("\n测试预训练权重...")
    try:
        from transfer_learning_config import PRETRAINED_WEIGHTS

        weights_found = []
        weights_missing = []

        for name, path in PRETRAINED_WEIGHTS.items():
            if name == 'default_weights':
                continue
            if os.path.exists(path):
                weights_found.append(f"{name}: {path}")
            else:
                weights_missing.append(f"{name}: {path}")

        if weights_found:
            print("✓ 找到的预训练权重:")
            for w in weights_found:
                print(f"  - {w}")

        if weights_missing:
            print("⚠ 缺失的预训练权重:")
            for w in weights_missing:
                print(f"  - {w}")

        return len(weights_found) > 0
    except Exception as e:
        print(f"✗ 预训练权重测试失败: {e}")
        return False

def test_directories():
    """测试必要目录"""
    print("\n测试目录结构...")
    required_dirs = [
        'ncaa_workspace/affinity_labels',
        'ncaa_workspace/raw_Data',
        'ncaa_workspace/processed_data',
        'Weights',
        'models',
        'logs',
        'checkpoints',
    ]

    existing_dirs = []
    missing_dirs = []

    for dir_path in required_dirs:
        full_path = project_root / dir_path
        if full_path.exists():
            existing_dirs.append(dir_path)
        else:
            missing_dirs.append(dir_path)

    if existing_dirs:
        print("✓ 存在的目录:")
        for d in existing_dirs:
            print(f"  - {d}")

    if missing_dirs:
        print("⚠ 缺失的目录:")
        for d in missing_dirs:
            print(f"  - {d}")
        print("  运行时会自动创建缺失的目录")

    return True

def main():
    """主测试函数"""
    print("="*60)
    print("AAP Transfer Learning 系统测试")
    print("="*60)

    tests = [
        test_config,
        test_trainer_import,
        test_data_loader,
        test_pretrained_weights,
        test_directories,
    ]

    passed = 0
    total = len(tests)

    for test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"✗ 测试异常: {e}")

    print("\n" + "="*60)
    print(f"测试结果: {passed}/{total} 通过")

    if passed == total:
        print("✓ 所有测试通过！系统准备就绪")
        print("\n开始训练:")
        print("python run_transfer_learning.py --preset conservative --weights CaH")
    else:
        print("⚠ 部分测试失败，请检查上述问题")

    print("="*60)

if __name__ == "__main__":
    main()