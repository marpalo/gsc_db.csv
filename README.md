# gsc_db.csv

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-blue.svg)](./LICENSE)
[![Data: 8,105 characters](https://img.shields.io/badge/Data-8,105_characters-green)](#数据)
[![Standards: GSC + HSK 3.0 + Unihan 18](https://img.shields.io/badge/Standards-GSC_+_HSK_3.0_+_Unihan_18-orange)](#来源与许可)

The Table of General Standard Chinese Characters (8,105 characters) as a CSV / JSON dataset: pinyin, English definition, Kangxi radical and code, stroke count, HSK 3.0 level, frequency rank.

《通用规范汉字表》（GSC，国务院 2013 年发布，共 8,105 字）的汉字字表，列结构与上游仓库的 `hanzi_db` 相同。本仓库 fork 自 [ruddfawcett/hanziDB.csv](https://github.com/ruddfawcett/hanziDB.csv)。

数据来自五处：hanziDB.org 的[《通用规范汉字表》列表](http://hanzidb.org/character-list/general-standard)（原始抓取），用来给它补齐空字段的 Unihan 18.0.0 和 CC-CEDICT，给 `hsk_level` 赋值的 HSK 3.0 认读字表，以及笔画数的来源——《通用规范汉字笔顺规范》笔顺表。

## 署名（Attribution）

使用本数据集请注明：

```
Data: chinese-typing-practice.com/data/
License: CC BY 4.0
```

署名请链接到 <https://chinese-typing-practice.com/data/>。例外见 [NOTICE.md](NOTICE.md)：`definition` 列里有 167 个值派生自 CC-CEDICT，这部分按 CC BY-SA 4.0 提供。

## 文件

`data/` 放原始数据，根目录放由它生成的成品，和上游仓库的规矩一样。

| 文件 | 行数 | 说明 |
|---|---|---|
| `gsc_db.csv` / `gsc_db.json` | 8,105 | **成品**。按 GSC 序号 0001–8105 排列，由下面六项生成 |
| `data/hanzidb_general_standard.csv` | 8,105 | 原始抓取：hanziDB.org 的 GSC 列表，由 `fetch_general_standard.py` 抓取（2026-12-11） |
| `data/unihan/unihan-18.0.0.tsv` | 8,105 | Unihan 18.0.0 的抽取：每个字的读音、释义、笔画数、部首号，由 `fetch_unihan.py` 生成；见 [data/unihan/README.md](data/unihan/README.md) |
| `data/hsk30/hsk30-chars.json` | 3,088 | HSK 3.0 认读字表：每个字所在的级别；见 [data/hsk30/README.md](data/hsk30/README.md) |
| `data/cedict/cedict-2026-12-09.tsv` | 7,784 | CC-CEDICT 的抽取：每个字的英文释义，由 `fetch_cccedict.py` 生成；见 [data/cedict/README.md](data/cedict/README.md) |
| `data/stroke-order/汉字笔顺表_通用规范汉字8105.tsv` | 8,105 | 《通用规范汉字笔顺规范》（GF 0023-2020）的笔顺表，笔画数的来源；见 [data/stroke-order/README.md](data/stroke-order/README.md) |
| `data/gsc/gsc_level_{1,2,3}.txt` | 8,105 | 官方三份字表，用来逐字校验；见 [data/gsc/README.md](data/gsc/README.md) |
| `fetch_general_standard.py`、`fetch_unihan.py`、`fetch_cccedict.py` | | 抓取脚本 |
| `build.py` | | 不联网：校验原始抓取，用 Unihan 和 CC-CEDICT 补空字段，把 HSK 级别换成 3.0 版，笔画数改用官方笔顺规范，编配合成的字频名次，写出成品 |
| `LICENSE`、`NOTICE.md`、`licenses/` | | 许可：CC BY 4.0 全文；CC-CEDICT 派生部分的声明；上游的 MIT 声明 |

## 数据

- **字**：8,105 个，每个序号上的字与官方三份字表一致。
- **`frequency_rank`**：1–9,933 是 Jun Da 现代汉语字频名次（字频表共 9,933 字，本表收录其中 6,976 个）。其余 1,129 字不在字频表里，按规范表序号从 10000 起顺次编了合成名次（10000–11128），只用于排序，不代表字频。
- **各列的来源**：

| 列 | 成品非空 | 成品为空 | 值从哪来 |
|---|---|---|---|
| `pinyin` | 8,105 | 0 | 原始抓取 7,955，Unihan 补 150 |
| `definition` | 7,925 | 180 | 原始抓取 7,307，Unihan 补 451，CC-CEDICT 补 167；其余三处都没有 |
| `radical`、`radical_code` | 8,105 | 0 | 原始抓取 7,976，Unihan 补 129 |
| `stroke_count` | 8,105 | 0 | 整列取自《通用规范汉字笔顺规范》笔顺表 |
| `hsk_level` | 3,088 | 5,017 | 整列取自 HSK 3.0 认读字表 |
| `frequency_rank` | 8,105 | 0 | 6,976 个是 Jun Da 名次（原始抓取）；1,129 个是合成名次，从 10000 起按 GSC 序号递增 |

| | GSC 字数 | Jun Da 名次 | 合成名次 |
|---|---|---|---|
| 一级 | 3,500 | 3,499 | 1 |
| 二级 | 3,000 | 2,876 | 124 |
| 三级 | 1,605 | 601 | 1,004 |
| 合计 | 8,105 | 6,976 | 1,129 |

### 空字段是怎么补的

`build.py` 只给空着的单元格补值，原始抓取里已有的值一律不动。下表各列与原始抓取相比多出的值都来自 Unihan 18.0.0，另有 167 个释义来自 CC-CEDICT；笔画数不在此列，整列另见下文：

| 列 | 取自 Unihan 18.0.0 的 | 规则 |
|---|---|---|
| `pinyin` | `kMandarin` | 第一个读音 |
| `definition` | `kDefinition` | 原样 |
| `radical_code` | `kRSUnicode` | 主值；去掉表示简化字形的撇号，剩余笔画数为负时记 0 |
| `radical` | — | 部首号对应的部首字，沿用原始抓取里「部首号 → 部首字」的对应关系，所以是部首的传统形（言、金、馬、魚…） |

Unihan 18.0.0 也没有释义的，用 CC-CEDICT 的单字条目补，共 167 个：一个字的全部词条的全部释义按顺序用「; 」连接，去掉量词信息，「繁|简[拼音]」写成「简[拼音]」，详见 [data/cedict/README.md](data/cedict/README.md)。三处都没有释义的 180 字保持为空。

### frequency_rank：合成名次从 10000 起

不在 Jun Da 字频表里的 1,129 个字没有真实名次。`build.py` 按规范表序号从 10000 起给它们顺次编号（10000–11128），所以全表 8,105 行都能按名次排序，这些字一定排在所有真实名次之后。名次大于等于 10000 的就是合成名次，不代表字频。如果原始抓取里出现了大于等于 10000 的真实名次，`build.py` 会报错而不是写出可能重复的名次。

### stroke_count：以官方笔顺规范为准

`stroke_count` 整列取自《通用规范汉字笔顺规范》（GF 0023-2020）笔顺表的「笔画数」，原始抓取里的值和 Unihan 18.0.0 都不用。原因：hanziDB.org 的原值与规范相比有 38 处不同，Unihan 18.0.0 的 `kTotalStrokes` 与规范相比有 304 处不同，后者连 及、之、巨、瓦 这样的常用字都多算 1 画。`build.py` 用笔顺表的总表序号和本表的 GSC 序号交叉校验，对不上就报错；笔顺表里没有的字才沿用其他来源的值（现在没有这样的字）。核对记录见 [data/stroke-order/README.md](data/stroke-order/README.md)。

### hsk_level：HSK 3.0

`hsk_level` 整列取自 HSK 3.0 认读字表（`data/hsk30/hsk30-chars.json`），不用原始抓取里的 HSK 2.0 级别。值是该字所在的级别：`1`–`6`；七—九级在大纲里是一档，记作 `7-9`。不在字表里的字留空。

| 级别 | 1 | 2 | 3 | 4 | 5 | 6 | 7-9 | 合计 |
|---|---|---|---|---|---|---|---|---|
| 字数 | 246 | 125 | 284 | 441 | 431 | 413 | 1,148 | 3,088 |

原始抓取里的 HSK 2.0 级别覆盖 2,663 字。换成 3.0 之后：两边都有的 2,654 字里，级别不变 1,545、变高 900、变低 209；HSK 2.0 有而 3.0 认读字表没有的 9 字（伶咋俐桔啥斯儒甭嗨）变为空；3.0 另新增 434 字。

### 站点已有的值与 Unihan 18.0.0 不同的地方

原始抓取里站点已经给出的值，有一部分和 Unihan 18.0.0 不一样：拼音 194 处、笔画数 269 处、部首号 147 处、释义 572 处。拼音、部首号、释义三列，成品保留站点的值，没有用 Unihan 覆盖；笔画数两边都不用，整列取自《通用规范汉字笔顺规范》笔顺表（见上）。

### 与上游 `hanzi_db` 的关系

上游仓库的 `hanzi_db`（本仓库已不再保留）是 hanziDB.org 按字频排列的前 9,900 字，其中属于 GSC 的 6,972 字都在本表里。原始抓取与它相比，字频、拼音、部首、部首号、笔画数、HSK、序号 7 列完全相同（成品的 `hsk_level` 已换成 HSK 3.0，见上）；释义有 23 处不同，都是 `hanzi_db` 被上游爬虫截断（如 后 的释义停在 `(simp. for `），本表是完整句。另外本表多出 `hanzi_db` 没有的 1,133 个 GSC 字。

## 列

`frequency_rank, character, pinyin, definition, radical, radical_code, stroke_count, hsk_level, general_standard_num`

- `general_standard_num`：GSC 全表序号。0001–3500 一级，3501–6500 二级，6501–8105 三级。
- `radical`、`radical_code`：部首与它的康熙部首号，形如「部首号.除部首外的笔画数」，如 的 是 `白`、`106.3`。
- `stroke_count`：笔画数，取自《通用规范汉字笔顺规范》GF 0023-2020 的笔顺表。
- `definition`：英文释义。以 hanziDB.org 给出的为主，空缺依次用 Unihan 18.0.0、CC-CEDICT 补。
- `hsk_level`：HSK 3.0 认读字表的等级，`1`–`6`，七—九级记 `7-9`。
- `frequency_rank`：小于 10000 是 Jun Da 字频名次，10000 及以上是合成名次（见上文）。

格式：CSV 为 UTF-8、LF 换行，只在字段含逗号或引号时加引号；JSON 为 JSON Lines，一行一个对象，键序同上，非 ASCII 字符写成 `\uXXXX`，空值写 `null`。

## 重新生成

```
python3 fetch_general_standard.py  # 抓 hanziDB.org 的 GSC 列表 → data/hanzidb_general_standard.csv
python3 fetch_unihan.py            # 下载 Unihan 18.0.0 并抽取 → data/unihan/unihan-18.0.0.tsv
python3 fetch_cccedict.py         # 下载 CC-CEDICT 并抽取 → data/cedict/cedict-<日期>.tsv
python3 build.py                   # 校验原始抓取、补空字段 → gsc_db.csv、gsc_db.json
python3 build.py --check           # 不写文件，确认成品与输入一致；不一致时退出码为 1
```

四个脚本都只依赖 Python 3 标准库。

- 重新生成后，如果 CC-CEDICT 派生的字有变化，[NOTICE.md](NOTICE.md) 里的字表要同步更新。
- 笔顺表（`data/stroke-order/`）没有抓取脚本：文件是原样拷入的，来源与核对记录见其 README。

- hanziDB.org 只能走 http（https 证书不属于这个域名）。`fetch_general_standard.py` 要求序号从 0001 起连续，否则不写文件；写完后再按 `build.py` 的规则校验，不通过时文件照写、留作凭证，退出码为 1。
- `build.py` 的校验规则：8,105 行、序号 0001–8105 按序排列、每个序号上的字与官方字表一致、字频名次与部首号的格式。原始抓取不通过就不写成品。

## 来源与许可

- 许可：本仓库的整理、脚本和派生数据以 [CC BY 4.0](LICENSE) 发布，署名方式见上文。
- `definition` 列里有 167 个值（字表见 [NOTICE.md](NOTICE.md)），连同 `data/cedict/` 的抽取结果，派生自 [CC-CEDICT](https://cc-cedict.org)，按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 提供。再分发时保留 NOTICE.md、署名 CC-CEDICT，并为这部分内容保留 CC BY-SA 4.0。来源与改动说明见 [data/cedict/README.md](data/cedict/README.md)。
- 《通用规范汉字表》和《HSK 考试大纲》都是官方文件，见 [data/hsk30/README.md](data/hsk30/README.md)。
- 笔画数：《通用规范汉字笔顺规范》GF 0023-2020（教育部国家语委语言文字规范）的笔顺表。转录文件取自 chinese-typing-practice.com 仓库，自身没有明确的开源许可；见 [data/stroke-order/README.md](data/stroke-order/README.md)。
- 原始抓取来自 [hanziDB.org](http://hanzidb.org/)，字频基于 Jun Da 的 Modern Chinese Character Frequency List（MTSU），与上游 [ruddfawcett/hanziDB.csv](https://github.com/ruddfawcett/hanziDB.csv) 同源。上游的 MIT 声明保留在 [licenses/hanziDB-MIT.txt](licenses/hanziDB-MIT.txt)。
- Unihan 18.0.0：Unicode, Inc.，Unicode License V3，全文见 [data/unihan/LICENSE](data/unihan/LICENSE)。
- 校验用的官方字表：[ben-hua/general_standard_chinese](https://github.com/ben-hua/general_standard_chinese)，Apache-2.0，整理自《通用规范汉字表》，许可证全文见 [data/gsc/LICENSE](data/gsc/LICENSE)。

## 网站

本项目由 [chinese-typing-practice.com](https://chinese-typing-practice.com/) 维护。
