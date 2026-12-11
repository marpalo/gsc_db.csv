# 《通用规范汉字表》三级字表

- 来源：[ben-hua/general_standard_chinese](https://github.com/ben-hua/general_standard_chinese)（Apache-2.0）仓库根目录的 `gsc_level_1.txt`、`gsc_level_2.txt`、`gsc_level_3.txt`，commit `ec5f981`（2024-06-29），逐字节拷贝。
- 格式：UTF-8，无表头，每行「序号 空格 字」，文件末尾没有换行。
- 序号是全表连续编号：一级 0001–3500（3,500 字），二级 3501–6500（3,000 字），三级 6501–8105（1,605 字），合计 8,105 字，跨级不重复。`gsc_db.csv` 的 `general_standard_num` 用的是同一套编号；`build.py` 用这三份字表逐个序号校验原始抓取 `data/hanzidb_general_standard.csv` 里的字。
- 许可证全文见同目录的 `LICENSE`。

| 文件 | 字数 | SHA-256 |
|---|---|---|
| `gsc_level_1.txt` | 3,500 | `3903895bba63859c0f2e08c1d217419fad49987009538417574d360d4682141c` |
| `gsc_level_2.txt` | 3,000 | `5bc3d7905d754b454ae5870e0c6ea40121691fbca07e50b358bddfc73dff209b` |
| `gsc_level_3.txt` | 1,605 | `28b30016d96a7196b0f18861c3b0b26d05eb4cdb1408a49f18674f5be110fe8b` |
