"""
批量处理 PDB 文件
用于处理多个 PDB 文件的分离和化学价态修复
"""

import os
import sys
from pathlib import Path
from typing import List, Dict
import json
from pdb_cutter import process_pdb_file


def find_pdb_files(data_dir: str, ligand_type: str = "CSX") -> List[str]:
    """
    在目录中查找 PDB 文件
    
    Args:
        data_dir: 数据目录路径
        ligand_type: 配体类型（如 CSX, CMH）
        
    Returns:
        PDB 文件路径列表
    """
    pdb_files = list(Path(data_dir).glob("*/"), )
    return [str(p) for p in pdb_files if p.is_dir()]


def batch_process_pdbs(data_dir: str, output_base_dir: str, 
                       ligand_type: str = "CSX",
                       use_rdkit: bool = False) -> Dict:
    """
    批量处理 PDB 文件
    
    Args:
        data_dir: 数据目录（包含各个 PDB ID 的子目录）
        output_base_dir: 输出基础目录
        ligand_type: 配体类型（CSX, CMH 等）
        use_rdkit: 是否使用 RDKit（如果 False，使用 OpenBabel）
        
    Returns:
        处理结果字典
    """
    results = {
        'total': 0,
        'success': 0,
        'failed': 0,
        'processed_files': []
    }
    
    # 找到所有 PDB ID 目录
    pdb_dirs = [d for d in Path(data_dir).iterdir() if d.is_dir()]
    results['total'] = len(pdb_dirs)
    
    print(f"\n{'='*70}")
    print(f"批量处理 PDB 文件（配体类型：{ligand_type}）")
    print(f"{'='*70}")
    print(f"找到 {results['total']} 个 PDB 目录\n")
    
    for idx, pdb_dir in enumerate(pdb_dirs, 1):
        pdb_id = pdb_dir.name
        print(f"\n[{idx}/{results['total']}] 处理 {pdb_id}...")
        
        # 查找 PDB 文件
        pdb_files = list(pdb_dir.glob("*.pdb"))
        if not pdb_files:
            print(f"  ✗ 未找到 PDB 文件，跳过")
            results['failed'] += 1
            continue
        
        pdb_file = str(pdb_files[0])
        
        # 查找位置信息文件
        positions_file = pdb_dir / f"{pdb_id}_{ligand_type}_positions.txt"
        if not positions_file.exists():
            print(f"  ✗ 位置文件不存在：{positions_file}")
            results['failed'] += 1
            continue
        
        # 创建输出目录
        output_dir = os.path.join(output_base_dir, pdb_id)
        
        # 处理 PDB 文件
        try:
            result = process_pdb_file(pdb_file, str(positions_file), output_dir, 
                                     use_rdkit=use_rdkit)
            
            if result.get('ligand_final'):
                results['success'] += 1
                results['processed_files'].append({
                    'pdb_id': pdb_id,
                    'ligand_raw': result.get('ligand_raw'),
                    'receptor': result.get('receptor'),
                    'ligand_final': result.get('ligand_final'),
                    'residue_num': result.get('residue_num')
                })
                print(f"  ✓ 处理成功")
            else:
                results['failed'] += 1
                print(f"  ✗ 处理失败")
                
        except Exception as e:
            results['failed'] += 1
            print(f"  ✗ 错误：{e}")
    
    # 打印统计信息
    print(f"\n{'='*70}")
    print(f"处理完成")
    print(f"{'='*70}")
    print(f"总数：{results['total']}")
    print(f"成功：{results['success']}")
    print(f"失败：{results['failed']}")
    print(f"成功率：{results['success']/max(results['total'], 1)*100:.1f}%")
    
    return results


def save_results(results: Dict, output_file: str):
    """
    保存处理结果为 JSON 文件
    
    Args:
        results: 处理结果字典
        output_file: 输出文件路径
    """
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n✓ 结果已保存到：{output_file}")


if __name__ == "__main__":
    # 配置参数
    if len(sys.argv) > 1:
        data_dir = sys.argv[1]
        output_dir = sys.argv[2] if len(sys.argv) > 2 else "./processed_output"
        ligand_type = sys.argv[3] if len(sys.argv) > 3 else "CSX"
    else:
        # 默认配置（根据实际结构修改）
        data_dir = "../raw_Data/CSX/structures_with_CSX"
        output_dir = "../processed_data/CSX"
        ligand_type = "CSX"
    
    # 批量处理
    results = batch_process_pdbs(data_dir, output_dir, ligand_type, use_rdkit=False)
    
    # 保存结果
    results_file = os.path.join(output_dir, "processing_results.json")
    save_results(results, results_file)
