# PDB 数据切割与处理工具

## 概述

这是一套完整的 PDB 分子分离和化学价态修复工具，用于从蛋白质 PDB 文件中提取配体（非天然氨基酸）和受体（蛋白质骨架），并修复分离过程中产生的化学价态问题。

## 核心功能

### 1. **配体提取** (`extract_ligand`)
- 从 PDB 文件中提取指定残基（配体）
- 保存为独立的 PDB 文件
- 输出文件：`{pdb_id}_ligand_raw.pdb`

### 2. **受体提取** (`extract_receptor`)
- 从 PDB 文件中提取除了目标残基外的所有原子（受体）
- 保存为独立的 PDB 文件
- 输出文件：`{pdb_id}_receptor.pdb`

### 3. **化学价态修复** ⚠️ **极度重要**

#### 问题背景
当从 PDB 中"切"下配体残基时，该残基原本通过肽键连接的两端碳原子和氮原子会变成带有未成对电子的"自由基"（化合价不饱和）。这会导致后续特征计算严重报错。

#### 解决方案
提供两种修复方式：

**方案 A：OpenBabel** （推荐，功能完整）
```python
fix_valence_with_openbabel(input_pdb, output_sdf)
```
- 自动添加氢原子饱和化合价
- 生成 3D 坐标
- 计算部分电荷
- 输出格式：SDF（支持更多化学特性）

**方案 B：RDKit** （备选方案）
```python
fix_valence_with_rdkit(input_pdb, output_sdf)
```
- 使用 RDKit 的分子处理能力
- 自动生成合理的 3D 构象
- 输出格式：SDF

## 安装依赖

### 基础依赖
```bash
pip install biopython
```

### OpenBabel（推荐）
```bash
pip install openbabel-wheel
```

或者从源代码安装：
- Ubuntu/Debian: `sudo apt-get install openbabel`
- MacOS: `brew install open-babel`
- Windows: 下载预编译版本 https://openbabel.org/wiki/Category:Installation

### RDKit（备选）
```bash
pip install rdkit
```

## 使用方法

### 方法 1：处理单个 PDB 文件

```python
from pdb_cutter import process_pdb_file

# 处理单个 PDB 文件
result = process_pdb_file(
    pdb_file='1F8W.pdb',
    positions_file='1F8W_CSX_positions.txt',
    output_dir='./output',
    use_rdkit=False  # 使用 OpenBabel（推荐）
)

# 访问结果
print(result['ligand_raw'])   # 原始配体 PDB
print(result['receptor'])     # 受体 PDB
print(result['ligand_final']) # 最终配体 SDF（已修复化学价态）
```

### 方法 2：命令行处理单个文件

```bash
cd ncaa_workspace/data_cutter
python pdb_cutter.py
```

编辑脚本底部的参数：
```python
pdb_file = "1F8W.pdb"
positions_file = "1F8W_CSX_positions.txt"
output_dir = "./output"
```

### 方法 3：批量处理多个 PDB 文件

```bash
cd ncaa_workspace/data_cutter

# 处理 CSX 配体
python batch_process.py ../raw_Data/CSX/structures_with_CSX ../processed_data/CSX CSX

# 处理 CMH 配体
python batch_process.py ../raw_Data/CMH/structures_with_CMH ../processed_data/CMH CMH
```

### 方法 4：使用完整的数据处理管道

```bash
cd ncaa_workspace/data_cutter

# 第一步：创建配置文件
python data_pipeline.py create-config config.json

# 编辑 config.json 调整参数（如需要）
# 然后运行管道
python data_pipeline.py run config.json
```

## 文件结构与输出

### 输入文件结构
```
raw_Data/
├── CSX/
│   └── structures_with_CSX/
│       ├── 1F8W/
│       │   ├── 1F8W.pdb          # PDB 结构文件
│       │   └── 1F8W_CSX_positions.txt  # 目标残基序号（如：42）
│       ├── 1J0X/
│       └── ...
└── CMH/
    └── structures_with_CMH/
        └── ...
```

### 输出文件结构
```
processed_data/
├── CSX/
│   ├── 1F8W/
│   │   ├── 1F8W_ligand_raw.pdb   # 原始配体（未修复）
│   │   ├── 1F8W_receptor.pdb     # 受体（蛋白质）
│   │   └── 1F8W_ligand.sdf       # 最终配体（已修复化学价态）
│   ├── 1J0X/
│   └── ...
└── CMH/
    └── ...
```

## 位置信息文件格式

文件 `{pdb_id}_{ligand_type}_positions.txt` 应包含目标残基序号：

**格式选项 1**（每行一个序号）：
```
42
```

**格式选项 2**（多个序号）：
```
42
43
```

**格式选项 3**（带标签）：
```
# 非天然氨基酸位置
42  CSX

# 或者只有序号
42
```

工具会自动提取第一个有效的序号作为目标残基。

## 核心类与函数 API

### LigandSelect
配体选择器，用于从 PDB 中提取特定残基。

```python
from pdb_cutter import LigandSelect, extract_ligand
select = LigandSelect(target_residue_num=42)
extract_ligand('protein.pdb', 42, 'output.pdb')
```

### ReceptorSelect
受体选择器，用于从 PDB 中提取除去特定残基的部分。

```python
from pdb_cutter import ReceptorSelect, extract_receptor
select = ReceptorSelect(exclude_residue_num=42)
extract_receptor('protein.pdb', 42, 'output.pdb')
```

### read_positions_file
读取位置信息文件。

```python
from pdb_cutter import read_positions_file
residue_numbers = read_positions_file('1F8W_CSX_positions.txt')
# 返回：[42]
```

## 处理流程详解

```
┌─────────────────────────────────┐
│     输入 PDB 文件 & 位置信息      │
│    (1F8W.pdb, _positions.txt)    │
└──────────────┬──────────────────┘
               │
        ┌──────▼──────────────────────┐
        │ 使用 Bio.PDB 解析文件          │
        │ 定位目标残基序号（如：42）     │
        └──────┬──────────────────────┘
               │
        ┌──────┴─────────────┬────────────────┐
        │                    │                 │
   ┌────▼────┐          ┌────▼────┐      ┌────▼────┐
   │提取配体  │          │提取受体  │      │ 写出原始│
   │残基 42   │          │去除 42   │      │配体 PDB │
   └────┬────┘          └────┬────┘      └─────────┘
        │                    │
   ┌────▼────────────────────▼────┐
   │  分别保存为 PDB 文件           │
   │  _ligand_raw.pdb, receptor.pdb│
   └────┬─────────────────────────┘
        │
   ┌────▼──────────────────────────────────────┐
   │  化学价态修复（★核心步骤★）                 │
   │  OpenBabel / RDKit                         │
   │  - 识别肽键断裂处的不饱和原子               │
   │  - 自动添加氢原子                          │
   │  - 调整化学价                              │
   │  - 生成 3D 坐标                           │
   └────┬──────────────────────────────────────┘
        │
   ┌────▼──────────────────────────┐
   │  转换为 SDF 格式                │
   │  输出：_ligand.sdf              │
   │  （可用于后续特征计算）         │
   └──────────────────────────────┘
```

## 常见问题与解决方案

### Q1: OpenBabel 未安装错误
```
✗ 错误：OpenBabel 命令未找到
```

**解决方案**：
```bash
pip install openbabel-wheel
```

### Q2: 化学价态修复失败
```
✗ OpenBabel 转换失败
```

**解决方案**：
1. 检查输入 PDB 文件格式是否正确
2. 尝试使用备选的 RDKit 方案：`use_rdkit=True`
3. 检查目标残基是否确实存在于 PDB 文件中

### Q3: 位置文件格式问题
工具支持多种格式自动识别，但确保：
- 文件包含有效的整数
- 整数对应真实的 PDB 残基序号

### Q4: 如何验证处理结果？

```python
# 检查输出文件
import os
output_dir = './output'
files = {
    'ligand_raw': f'{output_dir}/1F8W_ligand_raw.pdb',
    'receptor': f'{output_dir}/1F8W_receptor.pdb',
    'ligand_final': f'{output_dir}/1F8W_ligand.sdf'
}

for name, path in files.items():
    if os.path.exists(path):
        size = os.path.getsize(path)
        print(f"✓ {name}: {size} bytes")
    else:
        print(f"✗ {name}: 文件不存在")
```

## 性能与最佳实践

### 批量处理优化
- 批量处理时间随 PDB 数量线性增长
- 平均每个 PDB 处理时间：1-5 秒
- 化学价态修复是最耗时的步骤

### 推荐工作流
1. 先处理少量文件测试配置
2. 逐步扩大到完整数据集
3. 定期检查 JSON 结果文件 `processing_results.json`

### 内存使用
- 单个 PDB 处理内存占用 < 50MB
- 批量处理建议每批 10-20 个文件

## 日志与调试

处理过程中会生成详细日志：
```
logs/
├── data_processing_20240415_143022.log
├── data_processing_20240415_153045.log
└── ...
```

查看日志：
```bash
tail -f logs/data_processing_*.log
```

## 下一步：特征计算

修复后的 SDF 文件可用于：
- 分子对接特征提取
- 3D 结构分析
- 机器学习模型输入

## 许可与引用

- Bio.PDB: BioPython 项目
- OpenBabel: 开源化学信息学
- RDKit: 开源化学信息学与机器学习

## 作者与支持

如有问题或改进建议，请创建 Issue 或提交 Pull Request。
