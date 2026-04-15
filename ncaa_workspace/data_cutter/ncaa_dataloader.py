"""
修改 AAP 数据加载器以支持 NCAA 数据集
绕过 PDBbind 解析逻辑，直接读取 affinity_labels.csv
"""

import os
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from torch.utils.data import Dataset
from typing import List, Tuple, Optional, Dict, Any

# 导入我们的数据切割模块
import sys
sys.path.append('../data_cutter')
from pdb_cutter import process_pdb_file


class NCAA_Dataset(Dataset):
    """
    NCAA 数据集加载器
    绕过标准的 PDBbind 解析逻辑，直接读取 affinity_labels.csv
    """

    def __init__(self,
                 affinity_labels_csv: str,
                 raw_data_dir: str,
                 processed_data_dir: str,
                 ligand_type: str = "CSX",
                 feature_extractor: Optional[object] = None):
        """
        初始化 NCAA 数据集

        Args:
            affinity_labels_csv: affinity_labels.csv 文件路径
            raw_data_dir: 原始数据目录（包含 PDB 文件）
            processed_data_dir: 处理后的数据目录（包含分离后的 PDB/SDF 文件）
            ligand_type: 配体类型（CSX, CMH 等）
            feature_extractor: 特征提取器对象（如果为 None，使用默认的）
        """
        self.affinity_labels_csv = affinity_labels_csv
        self.raw_data_dir = Path(raw_data_dir)
        self.processed_data_dir = Path(processed_data_dir)
        self.ligand_type = ligand_type
        self.feature_extractor = feature_extractor

        # 读取亲和力标签
        self.affinity_data = pd.read_csv(affinity_labels_csv)
        print(f"加载了 {len(self.affinity_data)} 个数据点")

        # 验证数据完整性
        self._validate_data()

        # 缓存特征数据
        self.feature_cache = {}

    def _validate_data(self):
        """验证数据完整性"""
        required_columns = ['pdb_id', 'affinity']
        for col in required_columns:
            if col not in self.affinity_data.columns:
                raise ValueError(f"affinity_labels.csv 缺少必需列: {col}")

        print("数据验证通过")

    def _get_processed_files(self, pdb_id: str) -> Dict[str, str]:
        """
        获取处理后的文件路径

        Args:
            pdb_id: PDB ID

        Returns:
            文件路径字典
        """
        base_name = f"{pdb_id}_{self.ligand_type}"

        files = {
            'ligand_raw': self.processed_data_dir / f"{base_name}_ligand_raw.pdb",
            'receptor': self.processed_data_dir / f"{base_name}_receptor.pdb",
            'ligand_final': self.processed_data_dir / f"{base_name}_ligand.sdf"
        }

        return {k: str(v) for k, v in files.items()}

    def _ensure_processed_files(self, pdb_id: str) -> bool:
        """
        确保处理后的文件存在，如果不存在则重新处理

        Args:
            pdb_id: PDB ID

        Returns:
            是否成功
        """
        files = self._get_processed_files(pdb_id)

        # 检查最终文件是否存在
        if os.path.exists(files['ligand_final']):
            return True

        print(f"处理文件不存在，开始处理 {pdb_id}...")

        # 查找原始 PDB 文件
        pdb_file = None
        positions_file = None

        # 在原始数据目录中查找
        for subdir in self.raw_data_dir.glob("*"):
            if subdir.is_dir() and subdir.name == pdb_id:
                pdb_files = list(subdir.glob("*.pdb"))
                pos_files = list(subdir.glob(f"*{self.ligand_type}_positions.txt"))

                if pdb_files:
                    pdb_file = str(pdb_files[0])
                if pos_files:
                    positions_file = str(pos_files[0])
                break

        if not pdb_file or not positions_file:
            print(f"✗ 找不到 {pdb_id} 的原始文件")
            return False

        # 处理 PDB 文件
        output_dir = str(self.processed_data_dir)
        result = process_pdb_file(pdb_file, positions_file, output_dir)

        return result.get('ligand_final') is not None

    def _extract_features(self, pdb_id: str) -> Dict[str, Any]:
        """
        提取特征（对接 AAP 的特征提取流水线）

        Args:
            pdb_id: PDB ID

        Returns:
            特征字典
        """
        if pdb_id in self.feature_cache:
            return self.feature_cache[pdb_id]

        # 确保文件已处理
        if not self._ensure_processed_files(pdb_id):
            raise ValueError(f"无法处理 {pdb_id} 的文件")

        files = self._get_processed_files(pdb_id)

        # 使用默认特征提取器或自定义的
        if self.feature_extractor:
            features = self.feature_extractor.extract(
                protein_file=files['receptor'],
                ligand_file=files['ligand_final']
            )
        else:
            features = self._extract_features_default(
                protein_file=files['receptor'],
                ligand_file=files['ligand_final']
            )

        self.feature_cache[pdb_id] = features
        return features

    def _extract_features_default(self, protein_file: str, ligand_file: str) -> Dict[str, Any]:
        """
        默认特征提取器（模拟 AAP 的特征提取）

        Args:
            protein_file: 受体 PDB 文件
            ligand_file: 配体 SDF 文件

        Returns:
            特征字典
        """
        # 这里应该调用 OpenBabel 提取 7 种二面角
        # 暂时返回模拟数据

        # 模拟 AAP 的数据结构
        features = {
            'll_info': {
                'smile_features': np.random.rand(150)  # 配体特征
            },
            'pp_info': {
                'aa7pcpHHm_feature': np.random.rand(1000, 58)  # 蛋白质特征
            },
            'angle_info': {
                'cah_3p1l_bin_angle': np.random.rand(1000)  # 角度特征
            }
        }

        print(f"✓ 提取特征：protein={protein_file}, ligand={ligand_file}")
        return features

    def __len__(self) -> int:
        return len(self.affinity_data)

    def __getitem__(self, idx: int) -> Tuple[Tuple[np.ndarray, ...], float]:
        """
        获取数据项

        Args:
            idx: 索引

        Returns:
            ((pp, angle, ll), label) 格式的数据
        """
        row = self.affinity_data.iloc[idx]
        pdb_id = row['pdb_id']
        affinity = row['affinity']

        # 提取特征
        features = self._extract_features(pdb_id)

        # 转换为 AAP 期望的格式
        pp = np.float32(features['pp_info']['aa7pcpHHm_feature'])
        angle = np.float32(features['angle_info']['cah_3p1l_bin_angle'])
        ll = np.int32(features['ll_info']['smile_features'])

        return (pp, angle, ll), affinity


def create_affinity_labels_csv(output_file: str, pdb_ids: List[str],
                              affinities: List[float]) -> None:
    """
    创建 affinity_labels.csv 文件

    Args:
        output_file: 输出文件路径
        pdb_ids: PDB ID 列表
        affinities: 亲和力值列表
    """
    df = pd.DataFrame({
        'pdb_id': pdb_ids,
        'affinity': affinities
    })
    df.to_csv(output_file, index=False)
    print(f"✓ 创建 affinity_labels.csv: {output_file}")


# 示例用法
if __name__ == "__main__":
    # 创建示例 affinity_labels.csv
    pdb_ids = ['1F8W', '1J0X', '1K83']  # 示例 PDB IDs
    affinities = [-5.2, -6.1, -4.8]     # 示例亲和力值

    create_affinity_labels_csv(
        output_file='../processed_data/affinity_labels.csv',
        pdb_ids=pdb_ids,
        affinities=affinities
    )

    # 创建数据集
    dataset = NCAA_Dataset(
        affinity_labels_csv='../processed_data/affinity_labels.csv',
        raw_data_dir='../raw_Data/CSX/structures_with_CSX',
        processed_data_dir='../processed_data/CSX',
        ligand_type='CSX'
    )

    print(f"数据集大小: {len(dataset)}")

    # 测试获取第一个数据项
    (pp, angle, ll), label = dataset[0]
    print(f"数据形状: pp={pp.shape}, angle={angle.shape}, ll={ll.shape}")
    print(f"标签: {label}")
