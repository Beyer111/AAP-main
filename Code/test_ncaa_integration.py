#!/usr/bin/env python
"""
AAP NCAA 数据集集成测试
验证修改后的数据加载器和特征提取流水线
"""

import sys
import os
import numpy as np
from pathlib import Path

# 添加路径
sys.path.append('../ncaa_workspace/data_cutter')
sys.path.append('.')

from ncaa_dataloader import NCAA_Dataset, create_affinity_labels_csv
from feature_extractor import AAP_FeatureExtractor
from modified_dataloader import create_ncaa_dataset_config


def setup_test_data():
    """设置测试数据"""
    print("=== 设置测试数据 ===")

    # 创建测试目录
    test_dirs = [
        '../ncaa_workspace/processed_data',
        '../ncaa_workspace/raw_Data/CSX/structures_with_CSX/1F8W'
    ]

    for dir_path in test_dirs:
        os.makedirs(dir_path, exist_ok=True)

    # 创建示例 affinity_labels.csv
    pdb_ids = ['1F8W', '1J0X', '1K83']
    affinities = [-5.2, -6.1, -4.8]

    csv_path = '../ncaa_workspace/processed_data/affinity_labels.csv'
    create_affinity_labels_csv(csv_path, pdb_ids, affinities)
    print(f"✓ 创建测试 affinity_labels.csv: {csv_path}")

    # 创建模拟的处理后文件（实际使用时这些文件由 data_cutter 生成）
    create_mock_processed_files()

    return csv_path


def create_mock_processed_files():
    """创建模拟的处理后文件"""
    print("创建模拟的处理后文件...")

    # 模拟受体 PDB 文件
    receptor_content = """HEADER    TEST RECEPTOR
ATOM      1  CA  ALA A   1      10.000  10.000  10.000  1.00 20.00           C
ATOM      2  CA  ALA A   2      11.000  11.000  11.000  1.00 20.00           C
END
"""

    # 模拟配体 SDF 文件
    ligand_content = """Test Ligand
  2  1  0  0  0  0  0  0  0  0999 V2000
    0.0000    0.0000    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
    1.0000    1.0000    1.0000 N   0  0  0  0  0  0  0  0  0  0  0  0
  1  2  1  0  0  0  0
M  END
"""

    # 写入文件
    with open('../ncaa_workspace/processed_data/CSX/1F8W_CSX_receptor.pdb', 'w') as f:
        f.write(receptor_content)

    with open('../ncaa_workspace/processed_data/CSX/1F8W_CSX_ligand.sdf', 'w') as f:
        f.write(ligand_content)

    print("✓ 创建模拟文件完成")


def test_feature_extractor():
    """测试特征提取器"""
    print("\n=== 测试特征提取器 ===")

    try:
        extractor = AAP_FeatureExtractor()

        # 测试文件路径
        protein_file = '../ncaa_workspace/processed_data/CSX/1F8W_CSX_receptor.pdb'
        ligand_file = '../ncaa_workspace/processed_data/CSX/1F8W_CSX_ligand.sdf'

        if not os.path.exists(protein_file) or not os.path.exists(ligand_file):
            print("✗ 测试文件不存在")
            return False

        # 提取特征
        features = extractor.extract(protein_file, ligand_file)

        # 验证特征结构
        required_keys = ['ll_info', 'pp_info', 'angle_info']
        for key in required_keys:
            if key not in features:
                print(f"✗ 缺少必需的特征键: {key}")
                return False

        # 验证数据类型和形状
        ll_features = features['ll_info']['smile_features']
        pp_features = features['pp_info']['aa7pcpHHm_feature']
        angle_features = features['angle_info']['cah_3p1l_bin_angle']

        assert isinstance(ll_features, np.ndarray), "配体特征应该是 numpy 数组"
        assert isinstance(pp_features, np.ndarray), "蛋白质特征应该是 numpy 数组"
        assert isinstance(angle_features, np.ndarray), "角度特征应该是 numpy 数组"

        print(f"✓ 配体特征形状: {ll_features.shape}")
        print(f"✓ 蛋白质特征形状: {pp_features.shape}")
        print(f"✓ 角度特征形状: {angle_features.shape}")

        print("✓ 特征提取器测试通过")
        return True

    except Exception as e:
        print(f"✗ 特征提取器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_ncaa_dataloader():
    """测试 NCAA 数据加载器"""
    print("\n=== 测试 NCAA 数据加载器 ===")

    try:
        csv_path = '../ncaa_workspace/processed_data/affinity_labels.csv'

        dataset = NCAA_Dataset(
            affinity_labels_csv=csv_path,
            raw_data_dir='../ncaa_workspace/raw_Data/CSX/structures_with_CSX',
            processed_data_dir='../ncaa_workspace/processed_data/CSX',
            ligand_type='CSX',
            feature_extractor=AAP_FeatureExtractor()
        )

        print(f"✓ 数据集大小: {len(dataset)}")

        if len(dataset) == 0:
            print("✗ 数据集为空")
            return False

        # 测试数据获取
        (pp, angle, ll), label = dataset[0]

        print(f"✓ 数据项 0: pp={pp.shape}, angle={angle.shape}, ll={ll.shape}, label={label}")

        # 验证数据类型
        assert isinstance(pp, np.ndarray), "pp 应该是 numpy 数组"
        assert isinstance(angle, np.ndarray), "angle 应该是 numpy 数组"
        assert isinstance(ll, np.ndarray), "ll 应该是 numpy 数组"
        assert isinstance(label, (int, float)), "label 应该是数值类型"

        print("✓ NCAA 数据加载器测试通过")
        return True

    except Exception as e:
        print(f"✗ NCAA 数据加载器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_modified_dataloader():
    """测试修改后的 AAP 数据加载器"""
    print("\n=== 测试修改后的 AAP 数据加载器 ===")

    try:
        dataset = create_ncaa_dataset_config(
            affinity_labels_csv='../ncaa_workspace/processed_data/affinity_labels.csv',
            raw_data_dir='../ncaa_workspace/raw_Data/CSX/structures_with_CSX',
            processed_data_dir='../ncaa_workspace/processed_data/CSX',
            ligand_type='CSX'
        )

        print(f"✓ 修改后数据集大小: {len(dataset)}")

        if len(dataset) == 0:
            print("✗ 数据集为空")
            return False

        # 测试数据获取
        (pp, angle, ll), label = dataset[0]

        print(f"✓ 数据项 0: pp={pp.shape}, angle={angle.shape}, ll={ll.shape}, label={label}")

        # 验证 AAP 期望的数据格式
        assert pp.dtype == np.float32, f"pp 数据类型应该是 float32, 实际是 {pp.dtype}"
        assert angle.dtype == np.float32, f"angle 数据类型应该是 float32, 实际是 {angle.dtype}"
        assert ll.dtype == np.int32, f"ll 数据类型应该是 int32, 实际是 {ll.dtype}"

        print("✓ 修改后的 AAP 数据加载器测试通过")
        return True

    except Exception as e:
        print(f"✗ 修改后的 AAP 数据加载器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_integration():
    """测试完整集成流水线"""
    print("\n=== 测试完整集成流水线 ===")

    try:
        # 1. 创建数据集
        dataset = create_ncaa_dataset_config(
            affinity_labels_csv='../ncaa_workspace/processed_data/affinity_labels.csv',
            raw_data_dir='../ncaa_workspace/raw_Data/CSX/structures_with_CSX',
            processed_data_dir='../ncaa_workspace/processed_data/CSX',
            ligand_type='CSX'
        )

        # 2. 模拟 AAP 训练循环
        print("模拟 AAP 训练数据加载...")

        batch_size = 2
        for i in range(min(batch_size, len(dataset))):
            (pp, angle, ll), label = dataset[i]

            # 验证数据可以用于 PyTorch Geometric 或类似框架
            print(f"批次 {i}: pp={pp.shape}, angle={angle.shape}, ll={ll.shape}, label={label}")

            # 这里可以添加更多的验证逻辑
            # 例如：检查数据范围、NaN 值等

        print("✓ 完整集成流水线测试通过")
        return True

    except Exception as e:
        print(f"✗ 完整集成流水线测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("AAP NCAA 数据集集成测试")
    print("=" * 60)

    # 设置测试数据
    csv_path = setup_test_data()

    # 运行各项测试
    tests = [
        ("特征提取器", test_feature_extractor),
        ("NCAA 数据加载器", test_ncaa_dataloader),
        ("修改后的 AAP 数据加载器", test_modified_dataloader),
        ("完整集成流水线", test_integration)
    ]

    results = []
    for test_name, test_func in tests:
        print(f"\n开始测试: {test_name}")
        result = test_func()
        results.append((test_name, result))

    # 汇总结果
    print("\n" + "=" * 60)
    print("测试结果汇总:")
    all_passed = True

    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"  {test_name}: {status}")
        if not result:
            all_passed = False

    if all_passed:
        print("\n🎉 所有测试通过！AAP NCAA 数据集集成成功")
        print("\n下一步:")
        print("1. 使用实际的 PDB 数据替换模拟文件")
        print("2. 实现真实的 OpenBabel 二面角提取")
        print("3. 在 AAP 训练脚本中使用 modified_dataloader.py")
    else:
        print("\n❌ 部分测试失败，请检查上述错误信息")

    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)