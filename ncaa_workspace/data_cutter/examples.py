"""
快速使用示例和测试脚本
演示如何使用 data_cutter 模块的各种功能
"""

import os
import sys
from pathlib import Path

# 确保能够导入 pdb_cutter 模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pdb_cutter import (
    process_pdb_file,
    extract_ligand,
    extract_receptor,
    read_positions_file,
    fix_valence_with_openbabel,
    fix_valence_with_rdkit
)


def example_1_single_pdb():
    """
    示例 1：处理单个 PDB 文件
    最简单的用法，一个函数搞定所有步骤
    """
    print("\n" + "="*70)
    print("示例 1：处理单个 PDB 文件")
    print("="*70)
    
    # 假设你有以下文件：
    # - data/1F8W.pdb              (PDB 结构文件)
    # - data/1F8W_CSX_positions.txt (位置文件，包含残基序号)
    
    pdb_file = "1F8W.pdb"
    positions_file = "1F8W_CSX_positions.txt"
    output_dir = "./example1_output"
    
    # 检查文件是否存在（示例）
    if not os.path.exists(pdb_file):
        print(f"⚠ 演示文件不存在：{pdb_file}")
        print("  请确保文件在当前目录，或修改路径")
        print("\n期望的处理结果：")
        print(f"  ✓ {output_dir}/1F8W_ligand_raw.pdb  (原始配体)")
        print(f"  ✓ {output_dir}/1F8W_receptor.pdb     (受体)")
        print(f"  ✓ {output_dir}/1F8W_ligand.sdf       (最终配体 - 已修复化学价态)")
        return
    
    # 一个函数完成所有处理
    result = process_pdb_file(pdb_file, positions_file, output_dir, 
                             use_rdkit=False)
    
    print("\n处理完成！")
    print(f"输出目录：{output_dir}")
    print(f"结果信息：{result}")


def example_2_step_by_step():
    """
    示例 2：逐步处理
    分别调用各个函数，对每个步骤有更多控制
    """
    print("\n" + "="*70)
    print("示例 2：逐步处理（高级用法）")
    print("="*70)
    
    pdb_file = "1F8W.pdb"
    positions_file = "1F8W_CSX_positions.txt"
    output_dir = "./example2_output"
    
    if not os.path.exists(pdb_file):
        print(f"⚠ 演示文件不存在：{pdb_file}")
        return
    
    print("\n步骤 1：读取位置信息")
    residue_nums = read_positions_file(positions_file)
    print(f"  目标残基序号：{residue_nums}")
    
    if not residue_nums:
        print("  ✗ 无法读取位置信息")
        return
    
    residue_num = residue_nums[0]
    
    print("\n步骤 2：提取配体（残基 {})".format(residue_num))
    ligand_file = os.path.join(output_dir, f"{Path(pdb_file).stem}_ligand_raw.pdb")
    if extract_ligand(pdb_file, residue_num, ligand_file):
        print(f"  ✓ 配体已保存：{ligand_file}")
    
    print("\n步骤 3：提取受体（去除残基 {})".format(residue_num))
    receptor_file = os.path.join(output_dir, f"{Path(pdb_file).stem}_receptor.pdb")
    if extract_receptor(pdb_file, residue_num, receptor_file):
        print(f"  ✓ 受体已保存：{receptor_file}")
    
    print("\n步骤 4：修复化学价态并添加氢原子")
    sdf_file = os.path.join(output_dir, f"{Path(pdb_file).stem}_ligand.sdf")
    
    # 尝试使用 OpenBabel
    if fix_valence_with_openbabel(ligand_file, sdf_file):
        print(f"  ✓ 配体已转换为 SDF：{sdf_file}")
    else:
        print("  ⚠ OpenBabel 失败，尝试 RDKit...")
        if fix_valence_with_rdkit(ligand_file, sdf_file):
            print(f"  ✓ 使用 RDKit 成功转换：{sdf_file}")
        else:
            print("  ✗ 化学价态修复失败")


def example_3_batch_processing():
    """
    示例 3：批量处理
    处理一个目录下的所有 PDB 文件
    """
    print("\n" + "="*70)
    print("示例 3：批量处理多个 PDB 文件")
    print("="*70)
    
    from batch_process import batch_process_pdbs
    
    data_dir = "../raw_Data/CSX/structures_with_CSX"
    output_dir = "../processed_data/CSX"
    
    if not os.path.exists(data_dir):
        print(f"⚠ 数据目录不存在：{data_dir}")
        print("  使用方法：python batch_process.py <data_dir> <output_dir> <ligand_type>")
        return
    
    print(f"\n处理目录：{data_dir}")
    print(f"输出目录：{output_dir}")
    
    results = batch_process_pdbs(data_dir, output_dir, "CSX", use_rdkit=False)
    
    print(f"\n处理结果：")
    print(f"  总数：{results['total']}")
    print(f"  成功：{results['success']}")
    print(f"  失败：{results['failed']}")


def example_4_using_pipeline():
    """
    示例 4：使用完整的数据处理管道
    最方便的方式，支持配置文件
    """
    print("\n" + "="*70)
    print("示例 4：使用完整的数据处理管道")
    print("="*70)
    
    from data_pipeline import DataProcessingPipeline, create_sample_config
    
    config_file = "example_config.json"
    
    # 创建示例配置
    print("\n创建配置文件...")
    create_sample_config(config_file)
    
    # 运行管道
    print("\n启动数据处理管道...")
    pipeline = DataProcessingPipeline(config_file)
    results = pipeline.run()
    
    print("\n处理完成！")


def example_5_check_installation():
    """
    示例 5：检查依赖安装情况
    """
    print("\n" + "="*70)
    print("示例 5：检查依赖安装情况")
    print("="*70)
    
    print("\n检查必需的包...")
    
    # 检查 Bio.PDB
    try:
        import Bio
        print("✓ BioPython 已安装")
    except ImportError:
        print("✗ BioPython 未安装：pip install biopython")
    
    # 检查 OpenBabel
    try:
        import subprocess
        result = subprocess.run(['obabel', '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ OpenBabel 已安装")
        else:
            print("✗ OpenBabel 命令行工具未找到")
    except:
        print("✗ OpenBabel 未安装：pip install openbabel-wheel")
    
    # 检查 RDKit
    try:
        import rdkit
        print("✓ RDKit 已安装")
    except ImportError:
        print("✗ RDKit 未安装（可选）：pip install rdkit")
    
    print("\n推荐安装命令：")
    print("  pip install biopython openbabel-wheel rdkit")


def print_menu():
    """打印菜单"""
    print("\n" + "="*70)
    print("PDB 数据切割工具 - 示例菜单")
    print("="*70)
    print("\n选择要运行的示例：")
    print("  0 - 检查依赖安装情况 ⭐ 首先运行这个")
    print("  1 - 处理单个 PDB 文件（简单用法）")
    print("  2 - 逐步处理 PDB（高级用法）")
    print("  3 - 批量处理多个 PDB 文件")
    print("  4 - 使用完整的数据处理管道")
    print("  5 - 显示此菜单")
    print("  q - 退出")
    print()


def main():
    """主程序"""
    examples = {
        '0': ('检查依赖安装', example_5_check_installation),
        '1': ('处理单个 PDB 文件', example_1_single_pdb),
        '2': ('逐步处理 PDB', example_2_step_by_step),
        '3': ('批量处理多个 PDB', example_3_batch_processing),
        '4': ('使用数据处理管道', example_4_using_pipeline),
        '5': ('显示菜单', print_menu),
    }
    
    print_menu()
    
    while True:
        choice = input("请选择（0-5, q 退出）：").strip().lower()
        
        if choice == 'q':
            print("再见！")
            break
        elif choice in examples:
            name, func = examples[choice]
            try:
                func()
            except Exception as e:
                print(f"\n✗ 运行出错：{e}")
                import traceback
                traceback.print_exc()
        else:
            print("✗ 无效的选择，请重试")
        
        if choice != '5':
            input("\n按 Enter 继续...")


if __name__ == "__main__":
    # 检查命令行参数
    if len(sys.argv) > 1:
        choice = sys.argv[1]
        examples = {
            '0': example_5_check_installation,
            '1': example_1_single_pdb,
            '2': example_2_step_by_step,
            '3': example_3_batch_processing,
            '4': example_4_using_pipeline,
        }
        
        if choice in examples:
            examples[choice]()
        else:
            print(f"未知选择：{choice}")
            print("用法：python examples.py [0-4]")
    else:
        main()
