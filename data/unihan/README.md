# Unihan 18.0.0 抽取

`unihan-18.0.0.tsv` 由 `fetch_unihan.py` 从 [Unihan.zip](https://www.unicode.org/Public/18.0.0/ucd/Unihan.zip)（Unicode 18.0.0，数据日期 2026-07-31）抽取，不是完整的 Unihan：

- 只含成品里的 11,062 个字（`data/hanzidb_general_standard.csv` 的 8,105 字，加上不在 GSC 内的 2,957 字），每个字一行，先是 GSC 列表的字，再是不在 GSC 内的字。
- 只含 7 个字段，没有的留空：
  - `kMandarin`：普通话读音；多个读音按常用度以空格分隔。
  - `kDefinition`：英文释义。
  - `kTotalStrokes`：笔画数。
  - `kRSUnicode`：部首号.剩余笔画数。多个值以空格分隔，第一个是主值；部首号后的撇号表示该字用的是部首的简化字形。写法见 [UAX #38](https://www.unicode.org/reports/tr38/)。
  - `kSemanticVariant`、`kZVariant`：语义异体；`kSimplifiedVariant`：对应的简化字。值是空格分隔的 U+XXXX，可能带 `<…>` 注记。
- 原始压缩包的 SHA-256 是 `4c93ea9c1f636451729a840978f1667a53886af37ba854fdcce109721c63d43e`。`fetch_unihan.py` 每次下载后都核对哈希和压缩包里声明的版本，不符就不写文件。

许可：Unicode License V3，Unicode, Inc.，全文见同目录的 `LICENSE`。再分发本文件或由它派生的数据时，须附上这份版权与许可声明。

`build.py` 怎样用这些字段，见根目录的 [README](../../README.md)。`kRSUnicode` 决定成品全部行的 `radical_code`、`radical`：主值原样保留撇号。`kTotalStrokes` 只在笔顺表缺字时作兜底：GSC 内的笔画数以《通用规范汉字笔顺规范》笔顺表为准。三个异体关系字段只用来给没有释义的字标注「variant of X」或「traditional form of X」。
