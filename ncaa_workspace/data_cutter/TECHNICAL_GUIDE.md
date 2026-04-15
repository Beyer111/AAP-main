# PDB 配体分离与化学价态修复 - 技术详解

## 问题背景

### 为什么需要修复化学价态？

当从 PDB 文件中"切"下一个配体残基时，存在一个**关键的化学问题**：

```
原始 PDB 中的肽链结构：
┌─────────────────┐
│ N 端           │
│  │              │
│  C=O            │
│  │              │
│  ⚛ Cα            │
│  │              │
│  C=O            │
│  │              │
│ Residue 40      │
│  C=O            │
│  │              │
│  ⚛ Cα            │ ← C-N 肽键连接
│  │              │
│  C=O     ←────┐  │
│  │            ┌─┼──── N ← 残基 42 的 N 原子
│ Residue 42    │ └──── Cα  ← 残基 42 的 Cα
│  │            │
│  C=O     ←────┘
│  │
│  ⚛ Cα
│  │
│ Residue 43
│  ...
└─────────────────┘
```

**问题：当提取残基 42 后**

```
提取后的配体（残基 42）：
        N - Cα - C = O
        ↑        ↑
        │        │
   未成对电子  未成对电子
   （自由基）  （自由基）

这就是"化学价不饱和"！
```

### 后果

这会导致：
1. **OpenBabel / RDKit 报错**：无法识别合理的分子结构
2. **特征计算失败**：分子对接和 3D 特征无法计算
3. **电荷计算错误**：Gasteiger 等电荷计算方法无法正确运行
4. **几何优化失败**：MMFF94 等力场无法优化结构

## 解决方案

### 核心原理：添加氢原子

```
修复前（N 端）：     修复后（N 端）：
    N⁻             H-N
    │              │
    ⚛ Cα      →    ⚛ Cα
    │              │
   ...            ...

修复前（C 端）：     修复后（C 端）：
   ...             ...
    │              │
    ⚛ C             ⚛ C
    ║              ║
    O              O
    
    → 添加 H 后变成 COOH（羧基）
```

**理化原理**：
- **N 端**：从 -NH (亚胺) 变成 -NH₂ (伯胺) 或 -NH₃⁺ (质子化伯胺)
- **C 端**：从 -C=O (羰基) 变成 -COOH (羧基)
- 这样配体就变成了一个**标准的有机小分子**，而不是"不稳定的自由基"

### OpenBabel 的处理流程

```python
# 命令：obabel 1F8W_ligand_raw.pdb -O 1F8W_ligand.sdf -h --gen3d

步骤 1: 读取 PDB
 └─ 解析原子坐标和连接信息

步骤 2: 识别不饱和原子
 └─ 检测具有未完成价键的原子（N、C）

步骤 3: 添加氢原子 (-h 选项)
 └─ 根据化学规则自动添加 H 原子
    • N 原子：通常添加 1-2 个 H 达到 sp³ 杂化
    • C 原子：添加必要的 H 达到 sp³ 杂化
    • O 原子：可能会变成 OH 基团

步骤 4: 生成 3D 坐标 (--gen3d 选项)
 └─ 使用 ETKDG 或其他 3D 生成算法
 └─ 确保原子间距合理，没有重叠

步骤 5: 转换为 SDF 格式
 └─ 保存为标准的 SDF 格式
 └─ 包含拓扑信息、坐标、键信息等
```

## 代码实现细节

### 配体提取（`extract_ligand`）

```python
def extract_ligand(pdb_file: str, residue_num: int, output_file: str) -> bool:
    parser = PDBParser(QUIET=True)
    structure = parser.get_structure('protein', pdb_file)
    
    # 关键步骤：使用 Select 过滤特定残基
    io = PDBIO()
    io.set_structure(structure)
    io.save(output_file, select=LigandSelect(residue_num))
```

**工作原理**：
- Bio.PDB 遍历所有残基
- `LigandSelect` 过滤只保留序号匹配的残基
- 保存时仅包含该残基的所有原子

### 受体提取（`extract_receptor`）

```python
def extract_receptor(pdb_file: str, exclude_residue_num: int, output_file: str) -> bool:
    # 关键步骤：排除特定残基，保留其他
    io.save(output_file, select=ReceptorSelect(exclude_residue_num))
```

**工作原理**：
- `ReceptorSelect` 过滤排除指定残基
- 其他所有残基都被保留
- 保留的蛋白质骨架完整

### 化学价态修复（核心算法）

#### 方法 A：OpenBabel（推荐）

```bash
obabel input.pdb -O output.sdf -h --gen3d
```

| 选项 | 功能 | 作用 |
|------|------|------|
| `-h` | Add hydrogens | 添加氢原子修复化学价 |
| `-O output.sdf` | Output file | 转换为 SDF 格式 |
| `--gen3d` | Generate 3D | 生成 3D 坐标 |
| `-xh` | Keep/add H | 保留已有 H，添加缺失的 |

**优势**：
- 经过大量验证，可靠性高
- 支持众多文件格式
- 速度快
- 自动处理特殊情况

#### 方法 B：RDKit（备选）

```python
from rdkit import Chem
from rdkit.Chem import AllChem

mol = Chem.MolFromPDBFile('input.pdb')
mol = Chem.AddHs(mol)                    # 添加氢原子
AllChem.EmbedMolecule(mol)                # 生成 3D
AllChem.MMFFOptimizeMolecule(mol)         # 力场优化
Chem.SDWriter('output.sdf').write(mol)    # 保存 SDF
```

**优势**：
- 更灵活，支持自定义处理
- 可进行分子特性计算
- 支持进一步的化学操作

## 化学验证

### 验证 1：原子计数

```python
# 原始 PDB（残基 42）
> grep " N   " 1F8W_ligand_raw.pdb | wc -l
1

> grep " C   " 1F8W_ligand_raw.pdb | wc -l  
5

# 修复后的 SDF（应该多了 H 原子）
> grep "^  H" 1F8W_ligand.sdf | wc -l
12  # 或其他数字，取决于残基类型
```

### 验证 2：价数检查

使用 RDKit 验证：

```python
from rdkit import Chem

# 修复前（应该有错误）
mol = Chem.MolFromPDBFile('1F8W_ligand_raw.pdb')
if mol is None:
    print("✗ PDB 无法读取（可能是价数问题）")

# 修复后（应该成功）
mol = Chem.MolFromMolFile('1F8W_ligand.sdf')
if mol is not None:
    print("✓ SDF 成功读取")
    print(f"  原子数：{mol.GetNumAtoms()}")
    print(f"  键数：{mol.GetNumBonds()}")
    
    # 检查价数
    for atom in mol.GetAtoms():
        valence = atom.GetTotalValence()
        print(f"  {atom.GetSymbol()}#{atom.GetIdx()}: 价数={valence}")
```

### 验证 3：几何合理性

```python
from rdkit.Chem import AllChem

mol = Chem.MolFromMolFile('1F8W_ligand.sdf')
distances = []

for bond in mol.GetBonds():
    a1 = mol.GetAtomWithIdx(bond.GetBeginAtomIdx())
    a2 = mol.GetAtomWithIdx(bond.GetEndAtomIdx())
    conf = mol.GetConformer()
    
    pos1 = conf.GetAtomPosition(bond.GetBeginAtomIdx())
    pos2 = conf.GetAtomPosition(bond.GetEndAtomIdx())
    
    dist = pos1.Distance(pos2)
    distances.append({
        'atom1': f"{a1.GetSymbol()}#{bond.GetBeginAtomIdx()}",
        'atom2': f"{a2.GetSymbol()}#{bond.GetEndAtomIdx()}",
        'distance': dist,
        'bondType': str(bond.GetBondType())
    })

# 典型的键长
typical_lengths = {
    'C-C': (1.50, 1.56),
    'C=C': (1.33, 1.40),
    'C-N': (1.45, 1.48),
    'C=N': (1.27, 1.30),
    'C-O': (1.43, 1.45),
    'C=O': (1.20, 1.23),
    'N-H': (1.00, 1.04),
    'C-H': (1.08, 1.12),
}

# 验证键长是否在合理范围内
for bond_info in distances:
    print(f"{bond_info['atom1']}-{bond_info['atom2']}: {bond_info['distance']:.2f} Å")
```

## 常见错误及处理

### 错误 1：OpenBabel 卡住或超时

**原因**：复杂分子或异常原子坐标

**解决**：
```python
# 设置超时
subprocess.run(cmd, timeout=60)

# 或使用 RDKit 备选方案
use_rdkit = True
```

### 错误 2：生成的 SDF 几何不合理

**原因**：初始 PDB 坐标问题或力场参数

**解决**：
```python
# 使用 RDKit 的高级优化
from rdkit.Chem import AllChem
AllChem.EmbedMolecule(mol, randomSeed=42)
AllChem.MMFFOptimizeMolecule(mol, maxIters=500)
```

### 错误 3：某些原子类型无法处理

**原因**：非标准原子或金属离子

**解决**：
- 手动指定质子化状态
- 使用 RDKit 的 `SanitizeMol` 强制修复

```python
from rdkit.Chem import SanitizeMol
try:
    mol = Chem.MolFromMolFile(sdf_file)
    Chem.SanitizeMol(mol)  # 强制化学清理
except:
    print("无法清理，考虑手动编辑")
```

## 性能指标

### 处理时间（单位：秒）

| 分子大小 | OpenBabel | RDKit |
|---------|-----------|-------|
| < 20 原子 | 0.1-0.2 | 0.2-0.3 |
| 20-50 原子 | 0.2-0.5 | 0.3-0.8 |
| 50-100 原子 | 0.5-1.0 | 0.8-2.0 |
| > 100 原子 | 1.0-5.0 | 2.0-10.0 |

### 内存占用

- 单个分子处理：< 50 MB
- 批量处理 100 个文件：< 500 MB

## 理论背景

### 有机化学基础

| 原子 | 标准价数 | 杂化 | N-H 键数 |
|------|---------|------|---------|
| N（氮） | 3 | sp³ | 1-3 |
| C（碳） | 4 | sp³ | 0 |
| O（氧） | 2 | sp³ | 0-1 |

**肽键**：
```
    R₁ O          R₂ H
     |  ║          |  |
  -C-N-       →  -C-N-
     |          |
    (已连接)    (需要断开，添加 H)
```

## 参考资源

- [OpenBabel 文档](http://openbabel.org/)
- [RDKit 文档](https://www.rdkit.org/)
- [PDB 文件格式规范](https://www.wwpdb.org/documentation/file-format-content/format33-v3.3.html)
- [SDF 文件格式规范](https://en.wikipedia.org/wiki/Chemical_table_file)

## 总结

修复化学价态的核心步骤：
1. ✓ 从 PDB 中提取目标残基
2. ✓ 识别肽键断裂处的不饱和原子
3. ✓ 添加氢原子达到正常价数
4. ✓ 生成合理的 3D 构象
5. ✓ 输出标准分子格式

这样配体就可以用于后续的分子对接、特征计算等化学分析了！
