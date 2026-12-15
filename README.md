# MagSqueeze-11

[中文说明](README.zh-CN.md) · [File index](index.csv) · [Python example](read_example.py) · [Download the dataset](https://github.com/azhi6/MagSqueeze-11/archive/refs/heads/main.zip)

MagSqueeze-11 contains multichannel magnetic tactile recordings from controlled squeezes of 11 physical specimens. A compliant terminal with four embedded magnets and four magnetic sensing chips records how the field changes during loading, holding and release. The main task is to identify the specimen from its magnetic sequence.

The release contains **6,820 raw CSV files** across **20 acquisition rounds** and **31 preset target forces** from 10 to 40 N in 1 N steps. Each class corresponds to one physical specimen. Each round contains 341 indexed files.

## Read one recording

Download and unpack the repository ZIP once, or clone the repository. Leave the 20 round archives zipped. From the repository root run the following command with Python 3.9 or later. Only the standard library is needed.

```sh
python read_example.py
```

The example reads the glue stick at a preset target of 10 N in round 01. To select a different recording, use the tuple of round, class and target force.

```python
from read_example import load_record

row, x = load_record(round_id=13, class_id=8, target_force_N=30)
print(row["split"], row["file"])  # validation, power bank
print(len(x), len(x[0]))          # original frame count, 16 magnetic channels
```

To try the first example without downloading all rounds, keep [round 01](data/train/round_01.zip), [index.csv](index.csv) and [read_example.py](read_example.py) at their original relative paths.

## Partitions

| Directory | Rounds | CSV files | Files per class |
| --- | --- | ---: | ---: |
| `data/train/` | 01–12 | 4,092 | 372 |
| `data/validation/` | 13–14 | 682 | 62 |
| `data/test/` | 15–20 | 2,046 | 186 |
| **Total** | **01–20** | **6,820** | **620** |

Each ZIP holds one complete round. Keep each round together when reproducing the split. All partitions use the same apparatus and the same 11 specimens. Performance on these rounds describes recognition across sessions with familiar specimens. It does not establish generalization to unseen specimens or other devices. In the associated study, rounds 15–20 also informed the choice of auxiliary loss weight and encoder depth.

## Index and labels

Each row of `index.csv` points to one file. For example, open `data/train/round_01.zip` and read `01_GlueStick_data/GlueStick_10N_01.csv` inside it. Use the exact indexed paths because capitalization varies in some original filenames.

| Field | Meaning |
| --- | --- |
| `split` | train, validation or test |
| `round` | Two-digit acquisition round, 01–20 |
| `class_id` | Two-digit specimen ID, 01–11 |
| `target_force_N` | Preset force for the entire squeeze in newtons, taken from the filename |
| `archive` | ZIP path relative to the repository root |
| `file` | Exact path inside that ZIP |

The target force is a trial-level auxiliary label for regression during training. It does not provide an instantaneous force trace or a measured peak. The counts above refer to indexed files. For analyses requiring independent observations, check for repeated records before estimating uncertainty.

| ID | Specimen | 中文 | Original directory |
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

## CSV fields and model input

Each UTF-8 CSV has a header followed by one row per frame. The 26 columns consist of two time fields and six fields for each chip. Replace `i` below with 1, 2, 3 or 4.

| Column | Meaning | Used for recognition |
| --- | --- | --- |
| `时间` | Recorded timestamp | No |
| `相对时间(s)` | Relative time in seconds | No |
| `Si_Traw`, `Si温度` | Raw temperature reading and temperature in °C | No |
| `Si_X`, `Si_Y`, `Si_Z` | Three magnetic flux density components in µT | Yes |
| `Si总场` | Recorded magnetic field magnitude in µT | Yes |

The example returns the raw **frames × 16** array as a list of rows, ordered by chip S1 through S4, with X, Y, Z and magnitude for each chip.

For the study's **1,024 × 16** input, start with the 16 channels as float32. Work independently on each channel of each complete squeeze.

1. Subtract the least-squares linear trend over the original frame positions.
2. Apply a Savitzky–Golay filter with a 5-frame window, polynomial order 2 and `interp` edge handling.
3. Linearly interpolate to 1,024 evenly spaced frame positions including both endpoints.
4. Subtract the channel mean and divide by the population standard deviation after interpolation. Use a divisor of 1 for standard deviations below 1e-6.

The example stops before preprocessing. This release covers rounds 01–20 of the recognition dataset. The additional session comparisons are outside its scope.

## Related study

*Magnetic Tactile Measurement and Object Recognition with a Multi-Scale Gated Interaction Network*

When reporting results, identify the dataset, the repository commit and the split you used. [SHA256SUMS](SHA256SUMS) lists checksums for the index and each round archive.
