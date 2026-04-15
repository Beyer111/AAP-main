"""
修改后的 AAP 数据加载器
支持 NCAA 数据集，绕过标准的 PDBbind 解析逻辑
"""

import os
import pickle
from pathlib import Path
import numpy as np
from torch.utils.data import Dataset
from config import LL_LENGTH, P_LENGTH, A_LENGTH, P_FDIM, LL_FEATURE_PATH, ANGLE_FEATURE_PATH, PP_FEATURE_PATH

# 导入我们的 NCAA 数据集
import sys
sys.path.append('../ncaa_workspace/data_cutter')
from ncaa_dataloader import NCAA_Dataset
from feature_extractor import AAP_FeatureExtractor


class ModifiedCustomDataset(Dataset):
    """
    修改后的 AAP 数据集类
    支持 NCAA 数据集，绕过标准的 PDBbind 解析逻辑
    """

    def __init__(self, pid_path: Path = None, label_path: Path = None,
                 use_ncaa_dataset: bool = True,
                 affinity_labels_csv: str = None,
                 raw_data_dir: str = None,
                 processed_data_dir: str = None,
                 ligand_type: str = "CSX"):
        """
        初始化数据集

        Args:
            pid_path: 原始 PID 文件路径（PDBbind 格式）
            label_path: 原始标签文件路径（PDBbind 格式）
            use_ncaa_dataset: 是否使用 NCAA 数据集
            affinity_labels_csv: NCAA affinity_labels.csv 文件路径
            raw_data_dir: 原始数据目录
            processed_data_dir: 处理后的数据目录
            ligand_type: 配体类型
        """
        if use_ncaa_dataset:
            # 使用 NCAA 数据集
            if not all([affinity_labels_csv, raw_data_dir, processed_data_dir]):
                raise ValueError("使用 NCAA 数据集时必须提供 affinity_labels_csv, raw_data_dir, processed_data_dir")

            self.ncaa_dataset = NCAA_Dataset(
                affinity_labels_csv=affinity_labels_csv,
                raw_data_dir=raw_data_dir,
                processed_data_dir=processed_data_dir,
                ligand_type=ligand_type,
                feature_extractor=AAP_FeatureExtractor()
            )

            self.use_ncaa = True
            print("✓ 使用 NCAA 数据集模式")

        else:
            # 使用原始 PDBbind 数据集
            if not pid_path or not label_path:
                raise ValueError("使用原始数据集时必须提供 pid_path 和 label_path")

            print("使用原始 PDBbind 数据集模式")
            self._load_original_data(pid_path, label_path)
            self.use_ncaa = False

    def _load_original_data(self, pid_path: Path, label_path: Path):
        """加载原始 PDBbind 数据（保持兼容性）"""
        all_pids: list = np.loadtxt(fname=str(pid_path.absolute()), dtype='str').tolist()
        y_all: list = np.loadtxt(fname=str(label_path.absolute()), dtype='float').tolist()

        self.ll_data = np.zeros((len(all_pids), LL_LENGTH))
        self.pp_data = np.zeros((len(all_pids), P_LENGTH, P_FDIM))
        self.angle_data = np.zeros((len(all_pids), A_LENGTH))
        self.y_labels = []

        for i, pid in enumerate(all_pids):
            # 加载角度特征
            with open(f"{ANGLE_FEATURE_PATH.absolute()}/{pid}_angle_info.pkl", "rb") as dif:
                angle_info = pickle.load(dif)
            if angle_info['cah_3p1l_bin_angle'].shape[0] > A_LENGTH:
                self.angle_data[i, :] = angle_info['cah_3p1l_bin_angle'][:A_LENGTH]
            else:
                self.angle_data[i, :angle_info['cah_3p1l_bin_angle'].shape[0]] = angle_info['cah_3p1l_bin_angle']

            # 加载配体特征
            with open(f"{LL_FEATURE_PATH.absolute()}/{pid}_ll_info.pkl", "rb") as dif:
                ll_info = pickle.load(dif)
            self.ll_data[i] = ll_info['smile_features'][:LL_LENGTH]

            # 加载蛋白质特征
            with open(f"{PP_FEATURE_PATH.absolute()}/{pid}_pp_info.pkl", "rb") as dif:
                pp_info = pickle.load(dif)
            if pp_info['aa7pcpHHm_feature'].shape[0] > P_LENGTH:
                self.pp_data[i, :, :] = pp_info['aa7pcpHHm_feature'][:P_LENGTH, :]
            else:
                self.pp_data[i, :pp_info['aa7pcpHHm_feature'].shape[0], :] = pp_info['aa7pcpHHm_feature'][:,:]

            self.y_labels.append(y_all[i])

    def __getitem__(self, idx):
        if self.use_ncaa:
            # 使用 NCAA 数据集
            (pp, angle, ll), label = self.ncaa_dataset[idx]

            # 确保数据格式符合 AAP 期望
            pp = np.float32(pp)
            angle = np.float32(angle)
            ll = np.int32(ll)

            return (pp, angle, ll), label
        else:
            # 使用原始数据
            pp = np.float32(self.pp_data[idx, :])
            al = np.float32(self.angle_data[idx, :])
            ll = np.int32(self.ll_data[idx, :])
            return (pp, al, ll), self.y_labels[idx]

    def __len__(self):
        if self.use_ncaa:
            return len(self.ncaa_dataset)
        else:
            return len(self.y_labels)


# 保持向后兼容性
class CustomDataset(ModifiedCustomDataset):
    """
    原始 CustomDataset 的包装器
    保持向后兼容性
    """
    def __init__(self, pid_path: Path, label_path: Path):
        super().__init__(pid_path=pid_path, label_path=label_path, use_ncaa_dataset=False)


def create_ncaa_dataset_config(affinity_labels_csv: str,
                              raw_data_dir: str,
                              processed_data_dir: str,
                              ligand_type: str = "CSX") -> ModifiedCustomDataset:
    """
    创建 NCAA 数据集配置的便捷函数

    Args:
        affinity_labels_csv: affinity_labels.csv 文件路径
        raw_data_dir: 原始数据目录
        processed_data_dir: 处理后的数据目录
        ligand_type: 配体类型

    Returns:
        配置好的数据集
    """
    return ModifiedCustomDataset(
        use_ncaa_dataset=True,
        affinity_labels_csv=affinity_labels_csv,
        raw_data_dir=raw_data_dir,
        processed_data_dir=processed_data_dir,
        ligand_type=ligand_type
    )


# 测试函数
if __name__ == "__main__":
    print("测试修改后的数据加载器...")

    # 测试 NCAA 数据集模式
    try:
        ncaa_dataset = create_ncaa_dataset_config(
            affinity_labels_csv='../ncaa_workspace/processed_data/affinity_labels.csv',
            raw_data_dir='../ncaa_workspace/raw_Data/CSX/structures_with_CSX',
            processed_data_dir='../ncaa_workspace/processed_data/CSX',
            ligand_type='CSX'
        )

        print(f"✓ NCAA 数据集创建成功，大小: {len(ncaa_dataset)}")

        # 测试数据获取
        if len(ncaa_dataset) > 0:
            (pp, angle, ll), label = ncaa_dataset[0]
            print(f"✓ 数据格式验证: pp={pp.shape}, angle={angle.shape}, ll={ll.shape}, label={label}")

    except Exception as e:
        print(f"✗ NCAA 数据集测试失败: {e}")

    print("\n测试完成")
