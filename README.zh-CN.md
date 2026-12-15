# MagSqueeze-11 磁触觉挤压数据集

[English](README.md) · [文件索引](index.csv) · [Python 读取示例](read_example.py) · [下载完整数据集](https://github.com/azhi6/MagSqueeze-11/archive/refs/heads/main.zip)

MagSqueeze-11 用于研究如何根据挤压过程中的磁场变化识别物体。柔性触觉终端内嵌 4 块磁体，4 枚磁传感芯片记录加载、保持和释放过程中磁场的变化。每个类别对应一个实物试样。

本仓库收录第 01–20 轮的 **6,820 个原始 CSV 文件**，涵盖 **11 个试样**，预设目标力从 **10 N 到 40 N**，间隔 1 N。每轮包含 341 个文件。额外的跨时段对比实验不在本次发布范围内。

## 快速读取

下载仓库后，只解压最外层的 ZIP，保留各轮的压缩包。在仓库根目录运行下面的命令。示例使用 Python 3.9 或更新版本的标准库。

```sh
python read_example.py
```

默认读取第 01 轮、01 号固体胶、预设目标力 10 N 的记录。只想试读时，可单独下载 [第 01 轮压缩包](data/train/round_01.zip)、[索引](index.csv) 和 [示例脚本](read_example.py)，保持仓库里的相对路径。

下面的代码读取验证集第 13 轮、08 号充电宝、预设目标力 30 N 的记录。

```python
from read_example import load_record

row, x = load_record(round_id=13, class_id=8, target_force_N=30)
print(row["split"], row["file"])
print(len(x), len(x[0]))  # 原始帧数、磁场通道数
```

## 数据划分

| 目录 | 采集轮次 | CSV 文件数 | 每类文件数 |
| --- | --- | ---: | ---: |
| `data/train/` 训练集 | 01–12 | 4,092 | 372 |
| `data/validation/` 验证集 | 13–14 | 682 | 62 |
| `data/test/` 测试集 | 15–20 | 2,046 | 186 |
| 合计 | 01–20 | 6,820 | 620 |

每个 ZIP 包含一整轮数据。复现实验时请按完整轮次划分。三个集合使用同一设备和同一批试样，结果反映这些试样在不同采集轮次下的识别表现，不能直接推及新试样或新设备。相关研究还参考了第 15–20 轮的结果来选择辅助损失权重和编码器深度。

## 如何定位文件和理解标签

`index.csv` 每行对应一个 CSV 文件。例如，打开 `data/train/round_01.zip`，其中的 `01_GlueStick_data/GlueStick_10N_01.csv` 对应第 01 轮、01 号试样、10 N。原始文件名存在大小写差异，建议直接使用索引中的完整路径。

| 索引字段 | 含义 |
| --- | --- |
| `split` | train、validation 或 test |
| `round` | 采集轮次，01–20 |
| `class_id` | 试样编号，01–11 |
| `target_force_N` | 从原文件名提取的整次挤压预设目标力，单位为 N |
| `archive` | 相对于仓库根目录的压缩包路径 |
| `file` | CSV 在压缩包内的完整路径 |

目标力是训练时用于辅助回归的试次级标签。它不代表逐帧实测力或实测峰值。上表按索引中的文件数统计。如需对独立观测进行统计推断，请先检查重复记录。

| 编号 | 英文名称 | 试样 | 原始目录 |
| --- | --- | --- | --- |
| 01 | Glue stick | 固体胶 | `01_GlueStick_data` |
| 02 | Smartphone | 智能手机 | `02_Phone_data` |
| 03 | Hex nut | 六角螺母 | `03_Case_data` |
| 04 | Ping-pong ball | 乒乓球 | `04_PpBall_data` |
| 05 | Crystal pyramid | 水晶金字塔 | `05_Crystal_data` |
| 06 | Rugby-shaped sponge ball | 橄榄球形海绵球 | `06_Rugby_data` |
| 07 | Block | 方块 | `07_Sieve_data` |
| 08 | Power bank | 充电宝 | `08_Charger_data` |
| 09 | Twelve-sided die | 十二面骰子 | `09_shaizi_data` |
| 10 | Wireless mouse | 无线鼠标 | `10_Mouse_data` |
| 11 | USB charger | USB 充电器 | `11_PowerAdapter_data` |

## 原始数据与模型输入

CSV 使用 UTF-8 编码，首行为表头，之后每行对应一帧。每帧共 26 列，包含两列时间信息和 4 枚芯片各自的 6 列记录。下表的 `i` 取 1、2、3、4。

| 列名 | 含义 | 用于物体识别 |
| --- | --- | --- |
| `时间` | 采集时间戳 | 否 |
| `相对时间(s)` | 相对时间，单位为秒 | 否 |
| `Si_Traw`、`Si温度` | 温度原始读数与摄氏温度 | 否 |
| `Si_X`、`Si_Y`、`Si_Z` | 三轴磁通密度分量，单位为 µT | 是 |
| `Si总场` | 记录的磁通密度模长，单位为 µT | 是 |

示例按 S1 到 S4 排列芯片，每枚芯片依次取 X、Y、Z 和总场，返回形状为 **原始帧数 × 16** 的嵌套列表。示例只负责读取。论文使用的 **1,024 × 16** 输入还需要对每次挤压的各通道分别执行以下步骤。

1. 以 float32 读取 16 个磁场通道，在原始帧位置上减去最小二乘线性拟合趋势。
2. 使用 Savitzky–Golay 滤波，窗口为 5 帧，二阶多项式，边界模式为 `interp`。
3. 按帧位置进行线性插值，生成包含首尾两帧的 1,024 个等间隔位置。
4. 在每次挤压内部，逐通道减去重采样后的均值，再除以总体标准差。标准差小于 1e-6 时除以 1。

## 相关研究

*Magnetic Tactile Measurement and Object Recognition with a Multi-Scale Gated Interaction Network*

报告实验结果时，建议注明数据集名称、所用仓库提交版本和划分方式。[SHA256SUMS](SHA256SUMS) 提供文件索引及每轮压缩包的校验值。
