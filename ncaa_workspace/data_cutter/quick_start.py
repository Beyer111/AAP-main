#!/usr/bin/env python
"""
快速启动脚本 - PDB 数据切割工具
直接运行此脚本即可使用核心功能
"""

import os
import sys
from pathlib import Path
from typing import Optional

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pdb_cutter import process_pdb_file


def print_header():
    """打印欢迎信息"""
    print("\n" + "="*70)
    print("PDB 分子分离与化学价态修复工具")
    print("="*70)
    print("\n本工具用于：")
    print("  1. 从 PDB 文件中提取配体（非天然氨基酸）")
    print("  2. 从 PDB 文件中提取受体（蛋白质）")
    print("  3. 修复配体的化学价态（添加氢原子）")
    print("  4. 输出标准化的 SDF 格式\n")


def get_user_input() -> tuple:
    """获取用户输入"""
    print("请提供以下信息：\n")
    
    pdb_file = input("PDB 文件路径（如 1F8W.pdb）：").strip()
    if not os.path.exists(pdb_file):
        print(f"✗ 文件不存在：{pdb_file}")
        return None, None, None
    
    positions_file = input("位置文件路径（如 1F8W_CSX_positions.txt）：").strip()
    if not os.path.exists(positions_file):
        print(f"✗ 文件不存在：{positions_file}")
        return None, None, None
    
    output_dir = input("输出目录（默认 ./output）：").strip() or "./output"
    
    return pdb_file, positions_file, output_dir


def process_with_confirmation(pdb_file: str, positions_file: str, 
                             output_dir: str) -> bool:
    """处理文件（带确认）"""
    print("\n" + "-"*70)
    print("确认处理信息：")
    print(f"  PDB 文件：{pdb_file}")
    print(f"  位置文件：{positions_file}")
    print(f"  输出目录：{output_dir}")
    print("-"*70)
    
    confirm = input("\n是否开始处理？(y/n)：").strip().lower()
    if confirm != 'y':
        print("已取消")
        return False
    
    print("\n正在处理...")
    print("="*70)
    
    try:
        result = process_pdb_file(pdb_file, positions_file, output_dir, 
                                 use_rdkit=False)
        
        if result.get('ligand_final'):
            print("\n✓ 处理成功！")
            print("\n生成的文件：")
            if result.get('ligand_raw'):
                print(f"  • 配体（原始）：{result['ligand_raw']}")
            if result.get('receptor'):
                print(f"  • 受体：{result['receptor']}")
            if result.get('ligand_final'):
                print(f"  • 配体（最终）：{result['ligand_final']}")
            return True
        else:
            print("\n✗ 处理失败")
            return False
            
    except Exception as e:
        print(f"\n✗ 错误：{e}")
        import traceback
        traceback.print_exc()
        return False


def batch_mode():
    """批量处理模式"""
    print("\n" + "="*70)
    print("批量处理模式")
    print("="*70)
    
    from batch_process import batch_process_pdbs
    
    data_dir = input("\n数据目录（包含多个 PDB 子目录）：").strip()
    if not os.path.exists(data_dir):
        print(f"✗ 目录不存在：{data_dir}")
        return
    
    output_dir = input("输出目录：").strip()
    ligand_type = input("配体类型（如 CSX, CMH）：").strip() or "CSX"
    
    print("\n" + "-"*70)
    print("确认批量处理信息：")
    print(f"  数据目录：{data_dir}")
    print(f"  输出目录：{output_dir}")
    print(f"  配体类型：{ligand_type}")
    print("-"*70)
    
    confirm = input("\n是否开始处理？(y/n)：").strip().lower()
    if confirm != 'y':
        print("已取消")
        return
    
    print("\n正在处理...")
    print("="*70)
    
    try:
        results = batch_process_pdbs(data_dir, output_dir, ligand_type, 
                                    use_rdkit=False)
        
        print("\n" + "="*70)
        print("处理完成！")
        print(f"  总数：{results['total']}")
        print(f"  成功：{results['success']}")
        print(f"  失败：{results['failed']}")
        print(f"  成功率：{results['success']/max(results['total'], 1)*100:.1f}%")
        
    except Exception as e:
        print(f"\n✗ 错误：{e}")
        import traceback
        traceback.print_exc()


def check_dependencies():
    """检查依赖"""
    print("\n检查依赖...")
    print("-"*70)
    
    deps = {
        'BioPython': None,
        'OpenBabel': None,
        'RDKit': None
    }
    
    # 检查 BioPython
    try:
        import Bio
        deps['BioPython'] = True
        print("✓ BioPython")
    except ImportError:
        deps['BioPython'] = False
        print("✗ BioPython - 必需（pip install biopython）")
    
    # 检查 OpenBabel
    try:
        import subprocess
        result = subprocess.run(['obabel', '--version'], 
                              capture_output=True, text=True,
                              timeout=5)
        if result.returncode == 0:
            deps['OpenBabel'] = True
            print("✓ OpenBabel - 推荐（化学价态修复）")
        else:
            deps['OpenBabel'] = False
            print("✗ OpenBabel - 推荐（pip install openbabel-wheel）")
    except:
        deps['OpenBabel'] = False
        print("✗ OpenBabel - 推荐（pip install openbabel-wheel）")
    
    # 检查 RDKit
    try:
        import rdkit
        deps['RDKit'] = True
        print("✓ RDKit - 可选（备选化学价态修复）")
    except ImportError:
        deps['RDKit'] = False
        print("✗ RDKit - 可选（pip install rdkit）")
    
    print("-"*70)
    
    if not deps['BioPython']:
        print("\n✗ 缺少必要的依赖，请安装：")
        print("  pip install biopython")
        return False
    
    if not (deps['OpenBabel'] or deps['RDKit']):
        print("\n⚠ 缺少化学价态修复工具，请至少安装一个：")
        print("  pip install openbabel-wheel  (推荐)")
        print("  或")
        print("  pip install rdkit")
        return False
    
    return True


def main():
    """主程序"""
    print_header()
    
    # 检查依赖
    if not check_dependencies():
        print("\n请安装必要的依赖后重试")
        return
    
    while True:
        print("\n" + "="*70)
        print("主菜单")
        print("="*70)
        print("\n1. 处理单个 PDB 文件")
        print("2. 批量处理多个 PDB 文件")
        print("3. 检查依赖安装")
        print("0. 退出")
        
        choice = input("\n请选择（0-3）：").strip()
        
        if choice == '1':
            pdb_file, positions_file, output_dir = get_user_input()
            if pdb_file and positions_file and output_dir:
                process_with_confirmation(pdb_file, positions_file, output_dir)
        
        elif choice == '2':
            batch_mode()
        
        elif choice == '3':
            check_dependencies()
        
        elif choice == '0':
            print("\n再见！")
            break
        
        else:
            print("✗ 无效选择")
        
        if choice in ['1', '2', '3']:
            input("\n按 Enter 继续...")


if __name__ == "__main__":
    # 支持命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] == "--single":
            # 单文件模式
            if len(sys.argv) >= 4:
                pdb_file = sys.argv[2]
                positions_file = sys.argv[3]
                output_dir = sys.argv[4] if len(sys.argv) > 4 else "./output"
                
                if process_with_confirmation(pdb_file, positions_file, output_dir):
                    sys.exit(0)
                else:
                    sys.exit(1)
        
        elif sys.argv[1] == "--batch":
            # 批量模式
            if len(sys.argv) >= 4:
                from batch_process import batch_process_pdbs
                data_dir = sys.argv[2]
                output_dir = sys.argv[3]
                ligand_type = sys.argv[4] if len(sys.argv) > 4 else "CSX"
                
                batch_process_pdbs(data_dir, output_dir, ligand_type)
                sys.exit(0)
        
        elif sys.argv[1] == "--check":
            # 检查依赖
            check_dependencies()
            sys.exit(0)
        
        else:
            print("用法：")
            print("  python quick_start.py                              # 交互模式")
            print("  python quick_start.py --single <pdb> <pos> [out]  # 单文件模式")
            print("  python quick_start.py --batch <data> <out> [type] # 批量模式")
            print("  python quick_start.py --check                      # 检查依赖")
            sys.exit(1)
    
    else:
        # 交互模式
        main()
