"""
完整的数据处理管道
集成 PDB 分离、化学价态修复、特征计算等功能
"""

import os
import sys
from pathlib import Path
from typing import Dict, List, Optional
import json
import logging
from datetime import datetime

# 导入数据切割模块
from pdb_cutter import process_pdb_file
from batch_process import batch_process_pdbs, save_results


def setup_logging(log_dir: str) -> logging.Logger:
    """
    设置日志系统
    
    Args:
        log_dir: 日志文件目录
        
    Returns:
        Logger 对象
    """
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    
    log_file = os.path.join(log_dir, f"data_processing_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)


class DataProcessingPipeline:
    """数据处理管道"""
    
    def __init__(self, config_file: Optional[str] = None):
        """
        初始化管道
        
        Args:
            config_file: 配置文件路径（JSON 格式）
        """
        self.config = self._load_config(config_file)
        self.logger = setup_logging(self.config['log_dir'])
        
    def _load_config(self, config_file: Optional[str]) -> Dict:
        """加载配置文件"""
        default_config = {
            'data_dir': '../raw_Data',
            'output_base_dir': '../processed_data',
            'log_dir': './logs',
            'ligand_types': ['CSX', 'CMH'],
            'use_rdkit': False,
            'batch_size': 10
        }
        
        if config_file and os.path.exists(config_file):
            with open(config_file, 'r') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def process_single_pdb(self, pdb_file: str, positions_file: str, 
                          output_dir: str) -> Dict:
        """
        处理单个 PDB 文件
        
        Args:
            pdb_file: PDB 文件路径
            positions_file: 位置文件路径
            output_dir: 输出目录
            
        Returns:
            处理结果
        """
        self.logger.info(f"处理 PDB 文件：{pdb_file}")
        
        try:
            result = process_pdb_file(pdb_file, positions_file, output_dir,
                                     use_rdkit=self.config['use_rdkit'])
            
            if result.get('ligand_final'):
                self.logger.info(f"✓ {Path(pdb_file).stem} 处理成功")
                return {'status': 'success', 'result': result}
            else:
                self.logger.warning(f"✗ {Path(pdb_file).stem} 处理失败")
                return {'status': 'failed', 'error': '无法完成化学价态修复'}
                
        except Exception as e:
            self.logger.error(f"✗ 处理错误：{e}")
            return {'status': 'error', 'error': str(e)}
    
    def process_ligand_type(self, ligand_type: str) -> Dict:
        """
        处理特定类型的配体
        
        Args:
            ligand_type: 配体类型（如 CSX, CMH）
            
        Returns:
            处理结果统计
        """
        self.logger.info(f"\n{'='*70}")
        self.logger.info(f"开始处理配体类型：{ligand_type}")
        self.logger.info(f"{'='*70}")
        
        data_dir = os.path.join(self.config['data_dir'], ligand_type, 
                               f"structures_with_{ligand_type}")
        output_dir = os.path.join(self.config['output_base_dir'], ligand_type)
        
        if not os.path.exists(data_dir):
            self.logger.warning(f"数据目录不存在：{data_dir}")
            return {'ligand_type': ligand_type, 'status': 'skipped'}
        
        results = batch_process_pdbs(data_dir, output_dir, ligand_type,
                                    use_rdkit=self.config['use_rdkit'])
        
        self.logger.info(f"配体类型 {ligand_type} 处理完成")
        self.logger.info(f"成功：{results['success']}/{results['total']}")
        
        return results
    
    def run(self):
        """运行完整的数据处理管道"""
        self.logger.info(f"\n{'='*70}")
        self.logger.info(f"启动数据处理管道")
        self.logger.info(f"开始时间：{datetime.now()}")
        self.logger.info(f"{'='*70}")
        
        all_results = {}
        
        for ligand_type in self.config['ligand_types']:
            result = self.process_ligand_type(ligand_type)
            all_results[ligand_type] = result
        
        # 保存最终结果
        final_result_file = os.path.join(
            self.config['output_base_dir'], 
            'pipeline_results.json'
        )
        save_results(all_results, final_result_file)
        
        self.logger.info(f"\n{'='*70}")
        self.logger.info(f"数据处理管道完成")
        self.logger.info(f"结束时间：{datetime.now()}")
        self.logger.info(f"结果文件：{final_result_file}")
        self.logger.info(f"{'='*70}")
        
        return all_results


def create_sample_config(output_file: str):
    """
    创建样本配置文件
    
    Args:
        output_file: 输出文件路径
    """
    config = {
        'data_dir': '../raw_Data',
        'output_base_dir': '../processed_data',
        'log_dir': './logs',
        'ligand_types': ['CSX', 'CMH'],
        'use_rdkit': False,
        'batch_size': 10,
        'description': '数据处理管道配置文件'
    }
    
    with open(output_file, 'w') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print(f"✓ 样本配置文件已创建：{output_file}")


if __name__ == "__main__":
    # 命令行参数处理
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "create-config":
            # 创建样本配置文件
            config_file = sys.argv[2] if len(sys.argv) > 2 else "config.json"
            create_sample_config(config_file)
            
        elif command == "run":
            # 运行数据处理管道
            config_file = sys.argv[2] if len(sys.argv) > 2 else None
            pipeline = DataProcessingPipeline(config_file)
            pipeline.run()
            
        else:
            print("未知命令")
            print("用法：")
            print("  python data_pipeline.py create-config [config_file]  # 创建配置文件")
            print("  python data_pipeline.py run [config_file]            # 运行管道")
    
    else:
        # 默认运行
        print("数据处理管道")
        print("用法：")
        print("  python data_pipeline.py create-config [config_file]  # 创建配置文件")
        print("  python data_pipeline.py run [config_file]            # 运行管道")
        print("\n示例：")
        print("  python data_pipeline.py create-config config.json")
        print("  python data_pipeline.py run config.json")
