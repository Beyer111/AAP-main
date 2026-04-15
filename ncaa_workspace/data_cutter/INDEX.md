# 📚 文件导航索引

## 🎯 我想...

### 快速开始（推荐新用户）
1. 首先阅读：[README.md](README.md) - 概述和基本使用
2. 然后运行：`python quick_start.py`
3. 参考：[QUICK_REFERENCE.md](QUICK_REFERENCE.md) - 常见命令

### 学习如何使用
1. 阅读：[README.md](README.md) 的"使用方法"部分
2. 运行：[examples.py](examples.py) - 交互式示例
3. 参考：[QUICK_REFERENCE.md](QUICK_REFERENCE.md) - 命令快速查询

### 理解技术细节
1. 阅读：[TECHNICAL_GUIDE.md](TECHNICAL_GUIDE.md) - 化学原理和实现
2. 参考：[pdb_cutter.py](pdb_cutter.py) - 核心源代码
3. 深入研究：[README.md](README.md) 中的"API 文档"

### 处理单个 PDB 文件
```bash
python quick_start.py
# 选择选项 1
```
或直接：
```bash
python quick_start.py --single 1F8W.pdb 1F8W_CSX_positions.txt output/
```

### 批量处理多个文件
```bash
python quick_start.py
# 选择选项 2
```
或直接：
```bash
python quick_start.py --batch data_dir output_dir CSX
```

### 配置自动化处理
1. 运行：`python data_pipeline.py create-config config.json`
2. 编辑：`config.json`（可选）
3. 执行：`python data_pipeline.py run config.json`

### 检查依赖是否正确安装
```bash
python quick_start.py --check
```

### 查找某个功能的代码
参考：[SOURCE_MAP.md](#源代码映射)（见下文）

### 解决问题
1. 查看：[README.md](README.md) 中的"常见问题与解决方案"
2. 参考：[QUICK_REFERENCE.md](QUICK_REFERENCE.md) 中的"常见问题速查表"
3. 检查：日志文件 `logs/data_processing_*.log`

---

## 📂 文件结构总览

```
data_cutter/
│
├── 📖 文档文件（首先阅读）
│   ├── README.md                     ⭐ 【必读】详细使用说明
│   ├── QUICK_REFERENCE.md            ⚡ 【常用】快速参考卡片
│   ├── TECHNICAL_GUIDE.md            🔬 【深入】技术原理与实现
│   ├── PROJECT_SUMMARY.md            📊 【概览】项目完整文档
│   └── INDEX.md                      📚 【本文件】导航索引
│
├── 🚀 用户脚本（直接运行）
│   ├── quick_start.py                ⭐ 【推荐】交互式快速启动
│   ├── examples.py                   📝 【学习】5 个完整示例
│   └── data_pipeline.py              🔄 【高级】自动化数据处理管道
│
├── 🔧 核心模块（API 编程使用）
│   ├── pdb_cutter.py                 ⭐ 【核心】PDB 分离和化学价态修复
│   ├── batch_process.py              📦 【批处理】多文件处理
│   └── __init__.py                   🔌 【导入】模块初始化
│
└── ⚙️ 配置文件（参考和自定义）
    └── config_template.json          📋 【模板】配置文件示例
```

---

## 📖 详细文件说明

### 文档文件

#### [README.md](README.md) ⭐ **首先阅读**
- 项目概述
- 功能说明（3 种核心功能）
- 安装依赖
- **4 种使用方法**（推荐从这里开始）
- 文件结构说明
- 位置信息文件格式
- API 函数详解
- 常见问题与解决方案

**何时阅读**：初次接触本项目时

---

#### [QUICK_REFERENCE.md](QUICK_REFERENCE.md) ⚡ **常用快速查询**
- **核心命令速查表**（4 种主要用法）
- Python API 使用示例
- 文件说明
- 位置文件格式
- **依赖安装一行命令**
- **问题解决速查表**
- 3 个典型工作流示例
- 性能优化建议

**何时查看**：
- 需要快速查询命令时
- 遇到常见问题时
- 想看使用示例时

---

#### [TECHNICAL_GUIDE.md](TECHNICAL_GUIDE.md) 🔬 **深入技术文档**
- 问题背景（为什么需要修复化学价态）
- 解决方案原理（化学和计算方法）
- OpenBabel 和 RDKit 的详细流程
- 代码实现细节解释
- 化学验证方法
- 常见错误处理
- 性能指标
- 理论背景（有机化学）

**何时阅读**：
- 想理解化学价态修复原理时
- 需要自定义实现时
- 遇到复杂问题需要深入理解时

---

#### [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) 📊 **项目完整概览**
- 项目结构全景图
- 各文件详细说明
- 核心功能流程图
- 使用方式对比
- 文件依赖关系
- 快速开始指南
- 功能覆盖矩阵
- 技术指标
- 故障排查流程
- 学习资源推荐

**何时查看**：
- 想全面了解项目时
- 比较不同使用方式时
- 需要项目架构图时

---

#### [INDEX.md](INDEX.md) 📚 **本导航文件**
帮助您快速找到需要的信息

---

### 用户脚本（直接运行）

#### [quick_start.py](quick_start.py) ⭐ **推荐首选**
**类型**：交互式脚本  
**用法**：
```bash
python quick_start.py                              # 交互菜单
python quick_start.py --single <pdb> <pos> [out]  # 单文件
python quick_start.py --batch <data> <out> [type] # 批量
python quick_start.py --check                      # 检查依赖
```

**功能**：
- ✓ 依赖检查
- ✓ 交互式菜单
- ✓ 单文件处理
- ✓ 批量处理
- ✓ 参数校验

**适合**：普通用户，需要图形化操作界面

---

#### [examples.py](examples.py) 📝 **学习示例**
**类型**：演示和教学脚本  
**用法**：
```bash
python examples.py           # 交互菜单
python examples.py 0         # 检查依赖
python examples.py 1         # 示例 1：单文件处理
python examples.py 2         # 示例 2：逐步处理
python examples.py 3         # 示例 3：批量处理
python examples.py 4         # 示例 4：使用管道
```

**内容**：
- 5 个完整的可运行示例
- 各种 API 的演示
- 不同使用场景说明

**适合**：学习者，想了解各种用法

---

#### [data_pipeline.py](data_pipeline.py) 🔄 **自动化处理管道**
**类型**：生产级脚本  
**用法**：
```bash
python data_pipeline.py create-config config.json  # 生成配置
python data_pipeline.py run config.json            # 运行管道
```

**功能**：
- ✓ 配置文件管理
- ✓ 日志记录
- ✓ 多配体类型处理
- ✓ 处理结果追踪

**适合**：大规模数据处理，需要可复现的流程

---

### 核心模块（Python API）

#### [pdb_cutter.py](pdb_cutter.py) ⭐ **核心模块**
**类型**：Python 模块  
**导入**：
```python
from pdb_cutter import (
    process_pdb_file,           # 一键处理
    extract_ligand,             # 提取配体
    extract_receptor,           # 提取受体
    fix_valence_with_openbabel, # OpenBabel 修复
    fix_valence_with_rdkit,     # RDKit 修复
    LigandSelect,               # 选择器类
    ReceptorSelect,             # 选择器类
)
```

**核心函数**：
- `process_pdb_file()` - 完整处理流程（推荐）
- `extract_ligand()` - 提取配体
- `extract_receptor()` - 提取受体
- `fix_valence_with_openbabel()` - 化学价态修复（OpenBabel）
- `fix_valence_with_rdkit()` - 化学价态修复（RDKit）

**适合**：Python 编程，自定义工作流

---

#### [batch_process.py](batch_process.py) 📦 **批量处理模块**
**类型**：Python 模块  
**导入**：
```python
from batch_process import (
    batch_process_pdbs,  # 批处理主函数
    find_pdb_files,      # 查找文件
    save_results,        # 保存结果
)
```

**适合**：需要在自己的脚本中调用批处理功能

---

#### [__init__.py](__init__.py) 🔌 **模块初始化**
**作用**：
- 导出公共 API
- 支持 `from data_cutter import ...` 风格导入

**适合**：模块级使用

---

### 配置文件

#### [config_template.json](config_template.json) 📋 **配置模板**
**用途**：
- 为 `data_pipeline.py` 提供配置
- 管理处理参数
- 定义输入输出路径

**使用**：
```bash
# 生成配置文件
python data_pipeline.py create-config my_config.json

# 或手动复制
cp config_template.json my_config.json
```

---

## 🔍 源代码映射

### 我想... 找到相关代码

#### 提取配体
- 文档：[README.md](README.md#extract_ligand)
- 代码：[pdb_cutter.py](pdb_cutter.py) 第 70-90 行
- 示例：[examples.py](examples.py) 示例 2

#### 提取受体
- 文档：[README.md](README.md#extract_receptor)
- 代码：[pdb_cutter.py](pdb_cutter.py) 第 110-130 行
- 示例：[examples.py](examples.py) 示例 2

#### 修复化学价态
- 文档：[TECHNICAL_GUIDE.md](TECHNICAL_GUIDE.md#化学价态修复)
- 代码（OpenBabel）：[pdb_cutter.py](pdb_cutter.py) 第 140-190 行
- 代码（RDKit）：[pdb_cutter.py](pdb_cutter.py) 第 200-240 行
- 示例：[examples.py](examples.py) 示例 2

#### 批量处理
- 代码：[batch_process.py](batch_process.py) 第 50-150 行
- 示例：[examples.py](examples.py) 示例 3

#### 数据处理管道
- 代码：[data_pipeline.py](data_pipeline.py) 第 30-200 行
- 示例：[examples.py](examples.py) 示例 4

#### 依赖检查
- 代码：[quick_start.py](quick_start.py) `check_dependencies()` 函数
- 使用：`python quick_start.py --check`

---

## 🚀 推荐学习路径

### 初级用户（只想快速处理文件）
1. ✓ 运行：`python quick_start.py --check`（检查依赖）
2. ✓ 运行：`python quick_start.py`（选择选项 1）
3. ✓ 完成！

**所需时间**：5 分钟

---

### 中级用户（想了解如何使用）
1. ✓ 阅读：[README.md](README.md) 的使用方法部分
2. ✓ 运行：[examples.py](examples.py) 中的示例
3. ✓ 查看：[QUICK_REFERENCE.md](QUICK_REFERENCE.md)
4. ✓ 自己运行命令处理数据

**所需时间**：30 分钟

---

### 高级用户（想自定义或理解原理）
1. ✓ 完整阅读：[TECHNICAL_GUIDE.md](TECHNICAL_GUIDE.md)
2. ✓ 研究源代码：[pdb_cutter.py](pdb_cutter.py)
3. ✓ 自定义修改代码
4. ✓ 创建自己的处理脚本

**所需时间**：1-2 小时

---

### 大规模处理（需要自动化和可追踪性）
1. ✓ 阅读：[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
2. ✓ 了解：数据处理管道工作流
3. ✓ 使用：`data_pipeline.py` 创建和运行配置
4. ✓ 监控：日志和结果文件

**所需时间**：1 小时（首次设置），后续自动化

---

## 🎓 学习资源总表

| 学习目标 | 主要资源 | 补充资源 | 花费时间 |
|---------|--------|--------|--------|
| 快速上手 | quick_start.py | README.md | 10 分钟 |
| 基本使用 | README.md | QUICK_REFERENCE.md | 30 分钟 |
| 常见问题 | QUICK_REFERENCE.md | README.md FAQ | 5 分钟 |
| 理解原理 | TECHNICAL_GUIDE.md | pdb_cutter.py | 1 小时 |
| Python API | 源代码 + docstring | examples.py | 30 分钟 |
| 高级自定义 | pdb_cutter.py | data_pipeline.py | 2 小时 |
| 大规模处理 | data_pipeline.py | PROJECT_SUMMARY.md | 1 小时 |

---

## 💡 快速参考

### 最常用的 5 个命令

```bash
# 1. 检查依赖（首先做）
python quick_start.py --check

# 2. 单文件处理（最简单）
python quick_start.py --single 1F8W.pdb 1F8W_CSX_positions.txt output/

# 3. 交互式菜单（最友好）
python quick_start.py

# 4. 批量处理（最高效）
python quick_start.py --batch data_dir output_dir CSX

# 5. 自动化管道（最专业）
python data_pipeline.py create-config config.json
python data_pipeline.py run config.json
```

### 最常用的 3 个 Python API

```python
# 1. 一键完整处理（推荐）
from pdb_cutter import process_pdb_file
result = process_pdb_file('1F8W.pdb', '1F8W_CSX_positions.txt', 'output/')

# 2. 逐步处理（需要更多控制）
from pdb_cutter import extract_ligand, extract_receptor, fix_valence_with_openbabel
extract_ligand('1F8W.pdb', 42, 'ligand.pdb')
extract_receptor('1F8W.pdb', 42, 'receptor.pdb')
fix_valence_with_openbabel('ligand.pdb', 'ligand.sdf')

# 3. 批量处理（处理多个文件）
from batch_process import batch_process_pdbs
batch_process_pdbs('data_dir/', 'output_dir/', 'CSX')
```

---

## 📞 快速帮助

### 我看不懂某个文件
- 查看 [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) 的"各文件说明"部分

### 我不知道从哪里开始
- 按照本文件的"推荐学习路径"操作

### 我遇到了问题
1. 首先查看 [QUICK_REFERENCE.md](QUICK_REFERENCE.md) 的问题速查表
2. 然后查看 [README.md](README.md) 的常见问题部分
3. 检查日志文件：`logs/data_processing_*.log`

### 我想要一个示例
- 查看 [examples.py](examples.py)
- 或查看 [QUICK_REFERENCE.md](QUICK_REFERENCE.md) 的工作流部分

### 我想理解技术细节
- 阅读 [TECHNICAL_GUIDE.md](TECHNICAL_GUIDE.md)
- 阅读源代码 [pdb_cutter.py](pdb_cutter.py) 中的 docstring

---

## 📊 文件大小参考

```
pdb_cutter.py           350 行  ~12 KB   ⭐ 核心
batch_process.py        150 行  ~5 KB    处理
data_pipeline.py        300 行  ~10 KB   管道
quick_start.py          400 行  ~14 KB   用户界面
examples.py             350 行  ~13 KB   示例
README.md              400+ 行  ~25 KB   文档
TECHNICAL_GUIDE.md     300+ 行  ~20 KB   技术
QUICK_REFERENCE.md     250+ 行  ~15 KB   参考
PROJECT_SUMMARY.md     300+ 行  ~20 KB   概览
```

---

## ✅ 检查清单

使用本项目前，请确保：

- [ ] 已安装 Python 3.7+
- [ ] 已阅读 README.md
- [ ] 已运行 `python quick_start.py --check`
- [ ] 依赖检查全部通过
- [ ] 有效的 PDB 文件
- [ ] 有效的位置信息文件
- [ ] 已创建输出目录

---

## 🎯 快速导航快捷键

根据您的需求，直接跳转：

| 需求 | 跳转 |
|------|------|
| 快速开始 | → [README.md](README.md) |
| 查询命令 | → [QUICK_REFERENCE.md](QUICK_REFERENCE.md) |
| 理解原理 | → [TECHNICAL_GUIDE.md](TECHNICAL_GUIDE.md) |
| 查看示例 | → [examples.py](examples.py) |
| 项目概览 | → [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) |
| 源代码 | → [pdb_cutter.py](pdb_cutter.py) |
| 交互使用 | 运行 `python quick_start.py` |

---

**祝您使用愉快！** 🎉

如有任何问题，请参考相应的文档或查看源代码中的 docstring。
