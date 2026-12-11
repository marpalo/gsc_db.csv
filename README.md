# gsc_db.csv

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-blue.svg)](./LICENSE)
[![Data: 11,062 rows](https://img.shields.io/badge/Data-11,062_rows-green)](#数据)
[![Standards: GSC + HSK 3.0 + Unihan 18](https://img.shields.io/badge/Standards-GSC_+_HSK_3.0_+_Unihan_18-orange)](#来源与许可)

The Table of General Standard Chinese Characters (8,105 characters) as a CSV / JSON dataset — pinyin, English definition, Kangxi radical and code, stroke count, HSK 3.0 level, frequency rank — followed by the 2,957 hanziDB.org characters outside the table, in frequency order.

《通用规范汉字表》（GSC，国务院 2013 年发布，共 8,105 字）的汉字字表，列结构与上游仓库的 `hanzi_db` 相同，并保留了 hanziDB.org 字频表里不属于 GSC 的字。本仓库 fork 自 [ruddfawcett/hanziDB.csv](https://github.com/ruddfawcett/hanziDB.csv)。

数据来自六处：上游仓库的原始数据 `hanziDB.csv` / `hanziDB.json`，hanziDB.org 的[《通用规范汉字表》列表](http://hanzidb.org/character-list/general-standard)和[按字频列表](http://hanzidb.org/character-list/by-frequency)（原始抓取），用来补齐空字段的 Unihan 18.0.0 和 CC-CEDICT，给 `hsk_level` 赋值的 HSK 3.0 认读字表，以及 GSC 内笔画数的来源——《通用规范汉字笔顺规范》笔顺表。

## 署名（Attribution）

使用本数据集请注明：

```
Data: chinese-typing-practice.com/data/
License: CC BY 4.0
```

署名请链接到 <https://chinese-typing-practice.com/data/>。例外见 [NOTICE.md](NOTICE.md)：`definition` 列里有 321 个值派生自 CC-CEDICT，这部分按 CC BY-SA 4.0 提供。

## 文件

`data/` 放原始数据，根目录放由它生成的成品，和上游仓库的规矩一样。

| 文件 | 行数 | 说明 |
|---|---|---|
| `gsc_db.csv` / `gsc_db.json` | 11,062 | **成品**。先是 GSC 内的 8,105 字，按序号 0001–8105 排列；其后是 GSC 外的 2,957 字，按字频名次排列。由下面八项生成 |
| `data/hanziDB.csv` / `data/hanziDB.json` | 9,900 | 上游仓库 ruddfawcett/hanziDB.csv 的原始数据，原样保留，是 GSC 外各字的来源；第 1 页重复抓了一次，列名有笔误 |
| `data/hanzidb_general_standard.csv` | 8,105 | 原始抓取：hanziDB.org 的 GSC 列表，由 `fetch_general_standard.py` 抓取（2026-12-11） |
| `data/hanzidb_by_frequency.csv` | 9,933 | 原始抓取：hanziDB.org 的按字频列表，即 Jun Da 字频表的全量，由 `fetch_by_frequency.py` 抓取（2026-12-11） |
| `data/unihan/unihan-18.0.0.tsv` | 11,062 | Unihan 18.0.0 的抽取：每个字的读音、释义、笔画数、部首号、异体关系，由 `fetch_unihan.py` 生成；见 [data/unihan/README.md](data/unihan/README.md) |
| `data/cedict/cedict-2026-12-11.tsv` | 9,737 | CC-CEDICT 的抽取：每个字的英文释义，由 `fetch_cccedict.py` 生成；见 [data/cedict/README.md](data/cedict/README.md) |
| `data/hsk30/hsk30-chars.json` | 3,088 | HSK 3.0 认读字表：每个字所在的级别；见 [data/hsk30/README.md](data/hsk30/README.md) |
| `data/stroke-order/汉字笔顺表_通用规范汉字8105.tsv` | 8,105 | 《通用规范汉字笔顺规范》（GF 0023-2020）的笔顺表，GSC 内笔画数的来源；见 [data/stroke-order/README.md](data/stroke-order/README.md) |
| `data/gsc/gsc_level_{1,2,3}.txt` | 8,105 | 官方三份字表，用来逐字校验；见 [data/gsc/README.md](data/gsc/README.md) |
| `data/cedict/cedict-derived-characters.txt` | 321 | 释义取自 CC-CEDICT 的字，由 `build.py` 生成，NOTICE.md 引用它 |
| `hanzidb.py`、`fetch_*.py` | | 抓取脚本；`hanzidb.py` 是两个 hanziDB.org 抓取脚本共用的解析模块 |
| `build.py` | | 不联网：校验原始数据，追加 GSC 外的字，用 Unihan 和 CC-CEDICT 补空字段，把 HSK 级别换成 3.0 版，GSC 内的笔画数改用官方笔顺规范，部首改用 Unihan 的 kRSUnicode，编配合成的字频名次，写出成品 |
| `LICENSE`、`NOTICE.md`、`licenses/` | | 许可：CC BY 4.0 全文；CC-CEDICT 派生部分的声明；上游的 MIT 声明 |

## 数据

- **行**：11,062 行，分两段。
  - **GSC 内，8,105 行。** 每个序号上的字与官方三份字表一致，按序号 0001–8105 排列。
  - **GSC 外，2,957 行。** hanziDB.org 按字频列表里不在 GSC 内的字，多是繁体字形、异体字和生僻字，按字频名次 2,131–9,933 排列。
- **`general_standard_num`**：GSC 内是官方序号，0001–3500 一级，3501–6500 二级，6501–8105 三级。GSC 外是编配的序号 10000–12956，按字频名次递增，不代表在规范表里的位置。
- **`frequency_rank`**：1–9,933 是 Jun Da 现代汉语字频名次（字频表共 9,933 字，本表全部收录）。其中不在 GSC 内的 1,129 字没有真实名次，按 GSC 序号从 10000 起顺次编了合成名次（10000–11128），只用于排序，不代表字频。
- **各列的来源**：

| 列 | 成品非空 | 成品为空 | 值从哪来 |
|---|---|---|---|
| `pinyin` | 11,060 | 2 | 原始抓取 10,910，Unihan 补 150；裏、秊 两个字两处都没有 |
| `definition` | 10,109 | 953 | 原始数据 9,233，Unihan 补 554，CC-CEDICT 补 321，按异体关系补 1；其余各处都没有（GSC 内 180，GSC 外 773） |
| `radical`、`radical_code` | 11,062 | 0 | 整列取自 Unihan 18.0.0 的 kRSUnicode |
| `stroke_count` | 11,062 | 0 | GSC 内整列取自《通用规范汉字笔顺规范》笔顺表；GSC 外是 hanziDB.org 的原值 |
| `hsk_level` | 3,088 | 7,974 | 整列取自 HSK 3.0 认读字表；GSC 外的字都不在字表里 |
| `frequency_rank` | 11,062 | 0 | 9,933 个真实名次（GSC 内 6,976，GSC 外 2,957），1,129 个合成名次 |
| `general_standard_num` | 11,062 | 0 | GSC 内是官方序号，GSC 外从 10000 起按字频名次递增 |

| GSC 内 | 字数 | Jun Da 名次 | 合成名次 |
|---|---|---|---|
| 一级 | 3,500 | 3,499 | 1 |
| 二级 | 3,000 | 2,876 | 124 |
| 三级 | 1,605 | 601 | 1,004 |
| 合计 | 8,105 | 6,976 | 1,129 |

### 空字段是怎么补的

`build.py` 只给空着的单元格补值，原始抓取里已有的值一律不动。下表各列与原始数据相比多出的值都来自 Unihan 18.0.0，另有 321 个释义来自 CC-CEDICT、1 个按 Unihan 的异体关系补；部首、笔画数和字频名次不在此列，另见下文：

| 列 | 取自 Unihan 18.0.0 的 | 规则 |
|---|---|---|
| `pinyin` | `kMandarin` | 第一个读音 |
| `definition` | `kDefinition` | 原样 |

Unihan 18.0.0 也没有释义的，用 CC-CEDICT 的单字条目补，共 321 个（GSC 内 167，GSC 外 154）：一个字的释义来自以它为繁体或简体的全部单字词条，按顺序用「; 」连接，去掉量词信息，「繁|简[拼音]」写成「简[拼音]」，详见 [data/cedict/README.md](data/cedict/README.md)。再没有的，按 Unihan 的异体关系记成「variant of X」或「traditional form of X」，X 必须已有释义，这样的有 1 个。其余 953 字保持为空：这一列只收英文释义，这些字在 hanziDB.org、Unihan 18.0.0、CC-CEDICT 里都没有英文释义（English Wiktionary 的词条也基本没有释义），不用其他语种的释义代替。

### GSC 外的字：追加在后面，序号从 10000 起

hanziDB.org 的按字频列表共 9,933 字，其中 6,976 个在 GSC 内，2,957 个不在。后者主要是繁体字形（後、醫、藥、這…）、异体字和生僻字，站点的键盘、复制粘贴等功能要用到它们，所以也收进成品。它们接在 GSC 内的字后面，按字频名次排列，`general_standard_num` 从 10000 起依次递增，和官方序号（最大 8105）不会混淆。

这些行的原始数据是上游仓库的 `hanziDB.csv` / `hanziDB.json`（9,900 字）。上游爬虫截断过 27 处释义，上游也漏抓了按字频列表的第 100 页（33 个字，其中 29 个在 GSC 外），这两样都用 hanziDB.org 现在的抓取补齐。`build.py` 还核对过：上游原始数据与站点现在的抓取共有的 9,900 字，除释义外 7 列完全相同。

这些行的 `frequency_rank` 都是真实名次。

- `hsk_level` 为空：这 2,957 个字没有一个出现在 HSK 3.0 认读字表、HSK 3.0 词表或 HSK 2.0 词表里，hanziDB.org 也没给它们 HSK 2.0 级别。补 HSK 3.0 级别的规则对全表生效，只是这里没有可补的。
- `stroke_count` 沿用 hanziDB.org 的值：《通用规范汉字笔顺规范》笔顺表只覆盖 GSC，这些字在规范里没有条目。hanziDB.org 的计数口径与规范一致——在 GSC 字上与规范 99.5% 一致；在这 2,957 字里与 Unihan 18.0.0 有分歧的 67 个字上，逐个核对都是 hanziDB.org 对、Unihan 18.0.0 多算（如 藥 18、這 10、過 11、與 13）——所以维持 hanziDB.org 的值，不改用 Unihan 18.0.0。
- 其余列的补值规则与 GSC 内相同。

### frequency_rank：合成名次从 10000 起

不在 Jun Da 字频表里的 1,129 个字（都在 GSC 内）没有真实名次。`build.py` 按规范表序号从 10000 起给它们顺次编号（10000–11128），所以全表都能按名次排序，这些字一定排在所有真实名次之后。名次大于等于 10000 的就是合成名次，不代表字频。如果原始抓取里出现了大于等于 10000 的真实名次，`build.py` 会报错而不是写出可能重复的名次。

### stroke_count：GSC 内以官方笔顺规范为准

GSC 内的 8,105 字，`stroke_count` 整列取自《通用规范汉字笔顺规范》（GF 0023-2020）笔顺表的「笔画数」，原始抓取里的值和 Unihan 18.0.0 都不用。原因：hanziDB.org 的原值与规范相比有 38 处不同，Unihan 18.0.0 的 `kTotalStrokes` 与规范相比有 304 处不同，后者连 及、之、巨、瓦 这样的常用字都多算 1 画。`build.py` 用笔顺表的总表序号和本表的 GSC 序号交叉校验，对不上就报错。核对记录见 [data/stroke-order/README.md](data/stroke-order/README.md)。

### radical、radical_code：统一按 Unihan 18.0.0 的 kRSUnicode

这两列整列取自 Unihan 18.0.0 的 `kRSUnicode`，原始数据里的部首不再沿用，因为那是两套口径混在一起的：

- **部首归部**是《康熙字典》的口径。与 kRSUnicode 相比有 109 个字的部首号不同（GSC 内 97 个），如 卫 是 乙（5.2），kRSUnicode 是 卩（26.1）；贞 是 卜（25.4），kRSUnicode 是 贝（154'.2）；巡 是 巛（47.4），kRSUnicode 是 辵（162.3）；亲 是 立（117.4），kRSUnicode 是 亠（8.7）。
- **部首字写的是繁体**。1,270 个字的 kRSUnicode 带撇号（表示用的是部首的中国简化字形），如 红、贝，原始数据写成 糸、貝，`radical_code` 也不带撇号。

规则：

- `radical_code` 是 kRSUnicode 的主值（有多个值时取第一个），原样保留撇号，如 红 是 `120'.3`、门 是 `169'.0`。剩余笔画数也保留原值，负数不改动（王 是 `96.-1`，肀 是 `129.-2`）。
- `radical` 是对应的部首字。带一个撇号的写简化的部首字（纟、讠、钅、贝、页……共 23 个），如 红 是 `纟`、贝 是 `贝`；没有撇号的写康熙部首字（一、白、日……），如 的 是 `白`。
- 两个及以上撇号表示非中国的简化字形（只有 齢 一个，`211''.5`），也写康熙部首字 `齒`。

简化的部首字 Unihan 不直接给，是一张 23 项的对照表（`build.py` 的 `SIMPLIFIED_RADICALS`），每个字在 Unihan 里的 kRSUnicode 都带着对应的「号′」，已逐一核对。康熙部首字由 Unicode 的康熙部首区经兼容分解得到，174 号分解出的是异体「靑」，写作通行的「青」。

### hsk_level：HSK 3.0

`hsk_level` 整列取自 HSK 3.0 认读字表（`data/hsk30/hsk30-chars.json`），不用原始抓取里的 HSK 2.0 级别。值是该字所在的级别：`1`–`6`；七—九级在大纲里是一档，记作 `7-9`。不在字表里的字留空。

| 级别 | 1 | 2 | 3 | 4 | 5 | 6 | 7-9 | 合计 |
|---|---|---|---|---|---|---|---|---|
| 字数 | 246 | 125 | 284 | 441 | 431 | 413 | 1,148 | 3,088 |

原始抓取里的 HSK 2.0 级别覆盖 2,663 字。换成 3.0 之后：两边都有的 2,654 字里，级别不变 1,545、变高 900、变低 209；HSK 2.0 有而 3.0 认读字表没有的 9 字（伶咋俐桔啥斯儒甭嗨）变为空；3.0 另新增 434 字。

### 站点已有的值与 Unihan 18.0.0 不同的地方

原始数据里站点已经给出的值，有一部分和 Unihan 18.0.0 不一样（以 GSC 内的字统计）：拼音 194 处、笔画数 269 处、部首号 147 处、释义 572 处。拼音、释义两列，成品保留站点的值，没有用 Unihan 覆盖；GSC 内的笔画数不用站点的值，整列取自《通用规范汉字笔顺规范》笔顺表；部首两列也不用站点的值，整列取自 Unihan 18.0.0 的 kRSUnicode（见上）。

### 与上游 `hanzi_db` 的关系

上游仓库的 `hanzi_db`（9,900 字）由它的原始数据 `hanziDB.csv` / `hanziDB.json` 整理而来；原始数据原样保存在本仓库的 `data/`，是 GSC 外各字的来源。这 9,900 字现在都在本表里：6,972 个在 GSC 段，2,928 个在 GSC 外段。按字频列表的第 100 页另有 33 个字（上游的抓取脚本漏掉了这一页），其中 4 个在 GSC 段、29 个在 GSC 外段。本表另外多出 1,133 个 hanziDB.org 没有的 GSC 字。

上游原始数据与 hanziDB.org 现在的抓取逐格核对：字频、拼音、部首、部首号、笔画数、HSK、序号 7 列完全相同（成品的 `hsk_level` 和 GSC 内的笔画数已换，见上）；释义有 50 处不同，都是上游爬虫把释义截断了（如 后 的释义停在 `(simp. for `），本表是完整句。

## 列

`frequency_rank, character, pinyin, definition, radical, radical_code, stroke_count, hsk_level, general_standard_num`

- `general_standard_num`：GSC 内是 GSC 全表序号，0001–3500 一级，3501–6500 二级，6501–8105 三级。10000 及以上是 GSC 外的字，按字频名次递增。
- `frequency_rank`：小于 10000 是 Jun Da 字频名次，10000 及以上是合成名次（见上文）。
- `radical`、`radical_code`：部首字与 Unihan 的 kRSUnicode，形如「康熙部首号.除部首外的笔画数」，如 的 是 `白`、`106.3`。部首号后带一个撇号表示用的是部首的中国简化字形，如 红 是 `纟`、`120'.3`，这时 `radical` 写简化的部首字。
- `definition`：英文释义。以 hanziDB.org 给出的为主，空缺依次用 Unihan 18.0.0、CC-CEDICT 补。
- `stroke_count`：笔画数。GSC 内取自《通用规范汉字笔顺规范》GF 0023-2020 的笔顺表，GSC 外取自 hanziDB.org。
- `hsk_level`：HSK 3.0 认读字表的等级，`1`–`6`，七—九级记 `7-9`。

格式：CSV 为 UTF-8、LF 换行，只在字段含逗号或引号时加引号；JSON 为 JSON Lines，一行一个对象，键序同上，非 ASCII 字符写成 `\uXXXX`，空值写 `null`。

## 重新生成

```
python3 fetch_general_standard.py  # 抓 hanziDB.org 的 GSC 列表 → data/hanzidb_general_standard.csv
python3 fetch_by_frequency.py      # 抓 hanziDB.org 的按字频列表 → data/hanzidb_by_frequency.csv
python3 fetch_unihan.py            # 下载 Unihan 18.0.0 并抽取 → data/unihan/unihan-18.0.0.tsv
python3 fetch_cccedict.py          # 下载 CC-CEDICT 并抽取 → data/cedict/cedict-<日期>.tsv
python3 build.py                   # 校验原始抓取、追加 GSC 外的字、补空字段 → gsc_db.csv、gsc_db.json
python3 build.py --check           # 不写文件，确认成品与输入一致；不一致时退出码为 1
```

脚本都只依赖 Python 3 标准库。Unihan、CC-CEDICT 的抽取范围是成品里的全部字（两份 hanziDB.org 原始抓取加 GSC 列表），所以要先抓完这两份。

- hanziDB.org 只能走 http（https 证书不属于这个域名）。两个抓取脚本都要求序号或名次从 1 起连续，否则不写文件；写完后再按 `build.py` 的规则校验，不通过时文件照写、留作凭证，退出码为 1。
- `build.py` 的校验规则：GSC 内的行 8,105 行、序号 0001–8105 按序排列、每个序号上的字与官方字表一致；GSC 外的行按字频名次排列、都有真实名次、序号从 10000 起连续；以及字频名次与部首号的格式。原始抓取不通过就不写成品。
- 上游原始数据（`data/hanziDB.*`）、笔顺表（`data/stroke-order/`）、HSK 3.0 认读字表（`data/hsk30/`）、官方字表（`data/gsc/`）没有抓取脚本：文件是原样拷入的，来源见各自的说明。
- `data/cedict/cedict-derived-characters.txt` 由 `build.py` 生成，`--check` 会一并校验，不需要手工同步。

## 来源与许可

- 许可：本仓库的整理、脚本和派生数据以 [CC BY 4.0](LICENSE) 发布，署名方式见上文。
- `definition` 列里有 321 个值（字表见 `data/cedict/cedict-derived-characters.txt`），连同 `data/cedict/` 的抽取结果，派生自 [CC-CEDICT](https://cc-cedict.org)，按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 提供。再分发时保留 NOTICE.md、署名 CC-CEDICT，并为这部分内容保留 CC BY-SA 4.0。来源与改动说明见 [data/cedict/README.md](data/cedict/README.md)。
- 上游仓库的原始数据 `hanziDB.csv` / `hanziDB.json` 与两份 hanziDB.org 抓取来自同一来源，字频基于 Jun Da 的 Modern Chinese Character Frequency List（MTSU）。上游仓库 [ruddfawcett/hanziDB.csv](https://github.com/ruddfawcett/hanziDB.csv) 为 MIT（Rudd Fawcett 2017），声明保留在 [licenses/hanziDB-MIT.txt](licenses/hanziDB-MIT.txt)。
- Unihan 18.0.0：Unicode, Inc.，Unicode License V3，全文见 [data/unihan/LICENSE](data/unihan/LICENSE)。
- 《通用规范汉字表》和《HSK 考试大纲》都是官方文件，见 [data/hsk30/README.md](data/hsk30/README.md)。
- 笔画数：《通用规范汉字笔顺规范》GF 0023-2020（教育部国家语委语言文字规范）的笔顺表。转录文件取自 chinese-typing-practice.com 仓库，自身没有明确的开源许可；见 [data/stroke-order/README.md](data/stroke-order/README.md)。
- 校验用的官方字表：[ben-hua/general_standard_chinese](https://github.com/ben-hua/general_standard_chinese)，Apache-2.0，整理自《通用规范汉字表》，许可证全文见 [data/gsc/LICENSE](data/gsc/LICENSE)。

## 网站

本项目由 [chinese-typing-practice.com](https://chinese-typing-practice.com/) 维护。
