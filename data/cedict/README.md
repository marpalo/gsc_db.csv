# CC-CEDICT 抽取

`cedict-2026-12-11.tsv` 由 `fetch_cccedict.py` 从 [CC-CEDICT](https://www.mdbg.net/chinese/dictionary?page=cc-cedict) 的官方发布包抽取，`build.py` 用它给成品里 Unihan 也补不上的 `definition` 空值补值。

## 来源

- 下载地址：<https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz>，官方只提供最新一版。
- 发布包头部声明：`date=2026-12-11T09:06:54Z`，`entries=125571`。文件名里的日期取自这里。
- 发布包的 SHA-256：`9ae19d23c0e0012c3657218236d2cad0486a46f5a4b76b23934b0a8cf4402755`。
- 下载日期：2026-12-11。

## 相对原数据的改动

这是派生数据，不是 CC-CEDICT 的原样拷贝：

- 只含成品里的字（11,062 个）里有单字条目的字（9,737 个），每个字一行，顺序同 Unihan 抽取文件；不含读音。
- 只收单字条目（繁体、简体都是一个字）。一个字的释义来自以它为繁体或简体的全部单字词条，按文件顺序合并，所以繁体字也能从「繁 簡」形式的词条里得到释义。
- 每个字的释义是它全部词条的全部释义，用「; 」连接。去掉了量词信息（`CL:…`），把「繁|简[拼音]」写成「简[拼音]」，其余原样。

## 许可

CC-CEDICT 以 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 发布，本文件是它的派生数据，同样按 CC BY-SA 4.0 提供。

- CC-CEDICT：Community maintained free Chinese-English dictionary，发布者 MDBG。
- CEDICT：Copyright (C) 1997, 1998 Paul Andrew Denisowski。

成品 `gsc_db.csv`、`gsc_db.json` 的 `definition` 列里有 321 个值取自本文件（GSC 内 167，GSC 外 154），字表见同目录的 `cedict-derived-characters.txt`，由 `build.py` 生成。再分发成品时，这部分内容的署名和相同许可（ShareAlike）要求同样适用。
