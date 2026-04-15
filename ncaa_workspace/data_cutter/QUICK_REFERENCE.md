# 快速参考卡片

## 核心命令

### 1. 交互式快速启动
```bash
cd ncaa_workspace/data_cutter
python quick_start.py
```
按照菜单提示操作。

### 2. 命令行单文件处理
```bash
python quick_start.py --single 1F8W.pdb 1F8W_CSX_positions.txt ./output
```

### 3. 命令行批量处理
```bash
python quick_start.py --batch ../raw_Data/CSX/structures_with_CSX ../processed_data/CSX CSX
```

### 4. 完整管道处理
```bash
python data_pipeline.py create-config config.json
python data_pipeline.py run config.json
```

## Python API 使用

### 最简单的方式
```python
from pdb_cutter import process_pdb_file

result = process_pdb_file(
    pdb_file='1F8W.pdb',
    positions_file='1F8W_CSX_positions.txt',
    output_dir='./output'
)
```

### 逐步处理
```python
from pdb_cutter import extract_ligand, extract_receptor, fix_valence_with_openbabel

# 提取配体
extract_ligand('1F8W.pdb', 42, '1F8W_ligand_raw.pdb')

# 提取受体
extract_receptor('1F8W.pdb', 42, '1F8W_receptor.pdb')

# 修复化学价态
fix_valence_with_openbabel('1F8W_ligand_raw.pdb', '1F8W_ligand.sdf')
```

### 批量处理
```python
from batch_process import batch_process_pdbs

results = batch_process_pdbs(
    data_dir='../raw_Data/CSX/structures_with_CSX',
    output_base_dir='../processed_data/CSX',
    ligand_type='CSX'
)
```

## 文件说明

### 输入文件
- `*.pdb` - PDB 结构文件
- `*_positions.txt` - 残基位置文件（包含目标残基序号）

### 输出文件
- `*_ligand_raw.pdb` - 原始配体（未修复）
- `*_receptor.pdb` - 受体
- `*_ligand.sdf` - 最终配体（已修复化学价态）⭐

## 位置文件格式

**推荐格式**：每行一个残基序号
```
42
```

**其他支持的格式**：
```
# 注释
42  CSX

或者
42
```

## 依赖安装

### 最小安装（必需）
```bash
pip install biopython openbabel-wheel
```

### 完整安装（推荐）
```bash
pip install biopython openbabel-wheel rdkit
```

### 检查安装
```bash
python quick_start.py --check
```

## 常见问题速查表

| 问题 | 解决方案 |
|------|---------|
| OpenBabel 未找到 | `pip install openbabel-wheel` |
| PDB 无法读取 | 检查文件格式或使用 `use_rdkit=True` |
| 化学价态修复失败 | 尝试 RDKit 备选方案或检查输入文件 |
| 位置文件未找到 | 确保 `*_positions.txt` 文件存在且命名正确 |
| 内存不足 | 减少批处理文件数或分批处理 |

## 典型工作流

### 场景 1：处理单个蛋白质
```bash
# 1. 准备文件
cp data/1F8W.pdb .
cp data/1F8W_CSX_positions.txt .

# 2. 处理
python quick_start.py --single 1F8W.pdb 1F8W_CSX_positions.txt ./output

# 3. 验证
ls -lh output/
# 应该看到 3 个文件：
# - 1F8W_ligand_raw.pdb
# - 1F8W_receptor.pdb
# - 1F8W_ligand.sdf
```

### 场景 2：批量处理所有 CSX 配体
```bash
# 1. 进入目录
cd ncaa_workspace/data_cutter

# 2. 批量处理
python quick_start.py --batch \
  ../raw_Data/CSX/structures_with_CSX \
  ../processed_data/CSX \
  CSX

# 3. 查看结果
cat ../processed_data/CSX/processing_results.json
```

### 场景 3：使用配置文件管理
```bash
# 1. 生成配置
python data_pipeline.py create-config my_config.json

# 2. 编辑配置（如果需要）
vi my_config.json

# 3. 运行管道
python data_pipeline.py run my_config.json

# 4. 查看日志
tail -f logs/data_processing_*.log
```

## 性能优化建议

### 加快处理
- 使用 OpenBabel（比 RDKit 快 2-3 倍）
- 批量处理多个文件（减少启动开销）
- 在固态硬盘上运行

### 节省内存
- 分批处理大数据集
- 及时删除中间文件（如 `*_ligand_raw.pdb`）
- 监控内存使用：`python -m tracemalloc`

### 并行处理（高级）
```python
from multiprocessing import Pool
from batch_process import batch_process_pdbs

# 为不同配体类型分别启动进程
with Pool(2) as p:
    p.starmap(batch_process_pdbs, [
        ('../raw_Data/CSX/structures_with_CSX', '../processed_data/CSX', 'CSX'),
        ('../raw_Data/CMH/structures_with_CMH', '../processed_data/CMH', 'CMH'),
    ])
```

## 输出验证

### 检查生成的文件
```bash
# 查看文件大小和时间戳
ls -lh output/1F8W_*

# 检查 PDB 文件的原子数
grep "^ATOM" output/1F8W_ligand.sdf | wc -l

# 验证 SDF 格式
head -20 output/1F8W_ligand.sdf
```

### Python 验证
```python
from rdkit import Chem

mol = Chem.MolFromMolFile('1F8W_ligand.sdf')
if mol:
    print(f"✓ 原子数：{mol.GetNumAtoms()}")
    print(f"✓ 键数：{mol.GetNumBonds()}")
    print(f"✓ 分子式：{Chem.rdMolDescriptors.CalcMolFormula(mol)}")
else:
    print("✗ 无法读取 SDF")
```

## 日志位置

```
logs/
├── data_processing_20240415_143022.log
├── data_processing_20240415_153045.log
└── ...
```

查看最新日志：
```bash
tail -50 logs/data_processing_*.log | tail -50
```

## 环境变量（可选）

```bash
# 设置 OpenBabel 路径
export OPENBABEL_PATH=/usr/bin/obabel

# 设置输出目录
export OUTPUT_DIR=./my_output

# 启用详细日志
export DEBUG=1
```

## 获取帮助

### 内置帮助
```bash
python pdb_cutter.py --help
python batch_process.py --help
python data_pipeline.py --help
python quick_start.py --help
```

### 查看示例
```bash
python examples.py        # 交互菜单
python examples.py 1      # 运行示例 1
```

### 文档
- `README.md` - 详细使用说明
- `TECHNICAL_GUIDE.md` - 技术原理和实现细节
- 源代码中的 docstring

## 许可
BioPython (BSD) • OpenBabel (GPL/LGPL) • RDKit (BSD)

## 版本信息
- data_cutter v1.0.0
- 最后更新：2024-04-15
