"""
PDB 分子分离工具
功能：
1. 从 PDB 文件中提取目标残基（配体）
2. 从 PDB 文件中提取受体（去除目标残基）
3. 使用 OpenBabel 修复化学价态，添加氢原子
"""

import os
import sys
from pathlib import Path
from Bio.PDB import PDBParser, PDBIO, Select
import subprocess
from typing import Tuple, List, Optional


class LigandSelect(Select):
    """选择指定残基的选择器"""
    def __init__(self, target_residue_num: int):
        self.target_residue_num = target_residue_num
    
    def accept_residue(self, residue):
        # 只选择目标残基
        return residue.get_id()[1] == self.target_residue_num


class ReceptorSelect(Select):
    """选择除去指定残基的选择器"""
    def __init__(self, exclude_residue_num: int):
        self.exclude_residue_num = exclude_residue_num
    
    def accept_residue(self, residue):
        # 排除目标残基，选择其他所有残基
        return residue.get_id()[1] != self.exclude_residue_num


def read_positions_file(positions_file: str) -> List[int]:
    """
    读取位置信息文件
    
    Args:
        positions_file: 位置文件路径（如 1F8W_CSX_positions.txt）
        
    Returns:
        目标残基序号列表
    """
    residue_numbers = []
    try:
        with open(positions_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    # 假设文件格式为每行一个序号，或者逗号分隔
                    try:
                        # 尝试直接转换为整数
                        num = int(line)
                        residue_numbers.append(num)
                    except ValueError:
                        # 如果不是整数，可能是包含其他信息的行，尝试提取数字
                        parts = line.split()
                        if parts and parts[0].isdigit():
                            residue_numbers.append(int(parts[0]))
    except FileNotFoundError:
        print(f"警告：位置文件未找到：{positions_file}")
    
    return residue_numbers


def extract_ligand(pdb_file: str, residue_num: int, output_file: str) -> bool:
    """
    从 PDB 文件中提取目标残基（配体）
    
    Args:
        pdb_file: 输入 PDB 文件路径
        residue_num: 目标残基序号
        output_file: 输出 PDB 文件路径
        
    Returns:
        成功返回 True，失败返回 False
    """
    try:
        parser = PDBParser(QUIET=True)
        structure = parser.get_structure('protein', pdb_file)
        
        # 使用 PDBIO 写出选定的残基
        io = PDBIO()
        io.set_structure(structure)
        io.save(output_file, select=LigandSelect(residue_num))
        
        print(f"✓ 成功提取残基 {residue_num} 到 {output_file}")
        return True
    except Exception as e:
        print(f"✗ 提取配体失败：{e}")
        return False


def extract_receptor(pdb_file: str, exclude_residue_num: int, output_file: str) -> bool:
    """
    从 PDB 文件中提取受体（排除目标残基）
    
    Args:
        pdb_file: 输入 PDB 文件路径
        exclude_residue_num: 要排除的残基序号
        output_file: 输出 PDB 文件路径
        
    Returns:
        成功返回 True，失败返回 False
    """
    try:
        parser = PDBParser(QUIET=True)
        structure = parser.get_structure('protein', pdb_file)
        
        # 使用 PDBIO 写出排除指定残基的结构
        io = PDBIO()
        io.set_structure(structure)
        io.save(output_file, select=ReceptorSelect(exclude_residue_num))
        
        print(f"✓ 成功提取受体（排除残基 {exclude_residue_num}）到 {output_file}")
        return True
    except Exception as e:
        print(f"✗ 提取受体失败：{e}")
        return False


def fix_valence_with_openbabel(input_pdb: str, output_sdf: str, 
                                ligand_name: str = "LIG") -> bool:
    """
    使用 OpenBabel 修复化学价态并添加氢原子
    
    功能：
    1. 将 PDB 转换为 SDF 格式
    2. 自动添加氢原子以饱和未成对电子
    3. 计算 3D 坐标和部分电荷
    
    Args:
        input_pdb: 输入 PDB 文件路径
        output_sdf: 输出 SDF 文件路径
        ligand_name: 配体名称（用于标识）
        
    Returns:
        成功返回 True，失败返回 False
    """
    try:
        # 检查 OpenBabel 是否安装
        result = subprocess.run(['obabel', '--version'], 
                              capture_output=True, text=True)
        if result.returncode != 0:
            print("✗ 错误：OpenBabel 未安装，请安装：pip install openbabel-wheel")
            return False
        
        # 使用 OpenBabel 进行转换
        # 选项说明：
        # -h: 添加氢原子
        # -O: 输出文件（自动格式检测）
        # --gen3d: 生成 3D 坐标
        cmd = [
            'obabel', input_pdb, '-O', output_sdf,
            '-h',        # 添加氢原子（重要！修复化学价态）
            '--gen3d',   # 生成 3D 坐标
            '-xh'        # 保留已有的氢原子，并添加缺失的
        ]
        
        print(f"执行命令：{' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print(f"✓ 成功转换并修复化学价态：{output_sdf}")
            # 打印 OpenBabel 的输出信息
            if result.stdout:
                print(f"  信息：{result.stdout.strip()}")
            return True
        else:
            print(f"✗ OpenBabel 转换失败：{result.stderr}")
            return False
            
    except FileNotFoundError:
        print("✗ 错误：OpenBabel 命令未找到")
        print("  请安装 OpenBabel：pip install openbabel-wheel")
        return False
    except subprocess.TimeoutExpired:
        print("✗ 错误：OpenBabel 处理超时")
        return False
    except Exception as e:
        print(f"✗ 错误：{e}")
        return False


def fix_valence_with_rdkit(input_pdb: str, output_sdf: str) -> bool:
    """
    使用 RDKit 修复化学价态并添加氢原子（备选方案）
    
    Args:
        input_pdb: 输入 PDB 文件路径
        output_sdf: 输出 SDF 文件路径
        
    Returns:
        成功返回 True，失败返回 False
    """
    try:
        from rdkit import Chem
        from rdkit.Chem import AllChem
        
        # 从 PDB 读取分子
        mol = Chem.MolFromPDBFile(input_pdb)
        if mol is None:
            print("✗ RDKit 无法读取 PDB 文件")
            return False
        
        # 添加氢原子
        mol = Chem.AddHs(mol)
        
        # 生成 3D 坐标
        AllChem.EmbedMolecule(mol, randomSeed=42)
        AllChem.MMFFOptimizeMolecule(mol)
        
        # 保存为 SDF
        writer = Chem.SDWriter(output_sdf)
        writer.write(mol)
        writer.close()
        
        print(f"✓ 使用 RDKit 成功转换并修复化学价态：{output_sdf}")
        return True
        
    except ImportError:
        print("✗ RDKit 未安装，请安装：pip install rdkit")
        return False
    except Exception as e:
        print(f"✗ RDKit 处理失败：{e}")
        return False


def process_pdb_file(pdb_file: str, positions_file: str, output_dir: str,
                     use_rdkit: bool = False) -> dict:
    """
    完整的 PDB 处理流程
    
    Args:
        pdb_file: PDB 文件路径（如 1F8W.pdb）
        positions_file: 位置信息文件路径（如 1F8W_CSX_positions.txt）
        output_dir: 输出目录
        use_rdkit: 是否使用 RDKit（如果 True，使用 RDKit；否则使用 OpenBabel）
        
    Returns:
        包含输出文件路径的字典
    """
    # 创建输出目录
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # 获取 PDB 文件名（不含扩展名）
    pdb_name = Path(pdb_file).stem
    
    # 读取位置信息
    residue_numbers = read_positions_file(positions_file)
    if not residue_numbers:
        print("✗ 无法读取目标残基序号")
        return {}
    
    residue_num = residue_numbers[0]  # 使用第一个残基号
    print(f"\n处理 PDB 文件：{pdb_file}")
    print(f"目标残基序号：{residue_num}")
    
    results = {
        'pdb_file': pdb_file,
        'residue_num': residue_num,
        'ligand_raw': None,
        'receptor': None,
        'ligand_final': None
    }
    
    # 步骤 1：提取原始配体
    ligand_raw_file = os.path.join(output_dir, f"{pdb_name}_ligand_raw.pdb")
    if extract_ligand(pdb_file, residue_num, ligand_raw_file):
        results['ligand_raw'] = ligand_raw_file
    else:
        print("✗ 配体提取失败，中止处理")
        return results
    
    # 步骤 2：提取受体
    receptor_file = os.path.join(output_dir, f"{pdb_name}_receptor.pdb")
    if extract_receptor(pdb_file, residue_num, receptor_file):
        results['receptor'] = receptor_file
    else:
        print("⚠ 受体提取失败，但继续处理配体")
    
    # 步骤 3：修复化学价态
    ligand_final_file = os.path.join(output_dir, f"{pdb_name}_ligand.sdf")
    
    print(f"\n修复化学价态并添加氢原子...")
    if use_rdkit:
        success = fix_valence_with_rdkit(ligand_raw_file, ligand_final_file)
    else:
        success = fix_valence_with_openbabel(ligand_raw_file, ligand_final_file)
    
    if success:
        results['ligand_final'] = ligand_final_file
        print(f"\n✓ 处理完成！")
        print(f"  配体（原始）：{ligand_raw_file}")
        print(f"  受体：{receptor_file}")
        print(f"  配体（最终）：{ligand_final_file}")
    else:
        print("\n✗ 化学价态修复失败")
        print("  尝试使用备选方案...")
        # 如果 OpenBabel 失败，尝试 RDKit
        if not use_rdkit:
            success = fix_valence_with_rdkit(ligand_raw_file, ligand_final_file)
            if success:
                results['ligand_final'] = ligand_final_file
    
    return results


if __name__ == "__main__":
    # 示例用法
    if len(sys.argv) > 1:
        pdb_file = sys.argv[1]
        positions_file = sys.argv[2] if len(sys.argv) > 2 else None
        output_dir = sys.argv[3] if len(sys.argv) > 3 else "./output"
    else:
        # 默认示例
        pdb_file = "1F8W.pdb"
        positions_file = "1F8W_CSX_positions.txt"
        output_dir = "./output"
    
    print("="*60)
    print("PDB 分子分离工具")
    print("="*60)
    
    results = process_pdb_file(pdb_file, positions_file, output_dir)
    
    print("\n" + "="*60)
