# NOTICE

This dataset is maintained by chinese-typing-practice.com (https://chinese-typing-practice.com/).
Except for the parts listed below, everything in this repository is licensed CC BY 4.0 (see LICENSE).

## CC-CEDICT derivatives — CC BY-SA 4.0

This dataset incorporates material derived from CC-CEDICT (https://cc-cedict.org),
licensed CC BY-SA 4.0. The following are CC-CEDICT derivatives:

- `data/cedict/cedict-2026-12-09.tsv`, an extract of CC-CEDICT
- 167 `definition` values in `gsc_db.csv` and `gsc_db.json`: the characters whose
  definition is empty both in the hanziDB.org scrape (`data/hanzidb_general_standard.csv`)
  and in Unihan 18.0.0 (`data/unihan/unihan-18.0.0.tsv`) and was filled from the extract above

The characters whose `definition` is a CC-CEDICT derivative in this release:

拤𠳐涫塆椐嘚箢撸踺𥻗熜螠嚯𠙶冮圫屾癿𬇕𬣞玒芴旵坽忞炌泇陑陎妭姈珇𬍛珋玿垙垎垏茽柃栐砄昣虸哃𬬭俍炣炟洢扂姶珛珒珝垾垺垿哱蚄蚆𬬿𬭁倓舭烶涄涐浰浲悢𬒈𬳿珵琈堐埫䓬萣梾梣蚲𫟼偡㿠鄅庱痓焆淏𫘦堼靬葴蒄棤鹀椆𬷕牚晪崶𬭊筀脿𫛭瑃瑔瑂塥碃碈暕蜐骱锳𬭛艉鲉𬶋煋煓滧愭𫘬瑧蔊榰圙僔㙦鲘𬶐漹暶蝲嶟𬭩鲪澛潽𫍽𬴊磜濋璱璬璮磹𬭳𬭶𬸪鲾𬶨𬟁鹲簝鹱𬶭麖欂瀱瀵鼱鳠鳡灈

When you redistribute these files or derivatives of them, you must retain this
notice, credit CC-CEDICT (https://cc-cedict.org), and keep the CC BY-SA 4.0
license terms for the derived content: https://creativecommons.org/licenses/by-sa/4.0/

## hanziDB.csv

Derived from ruddfawcett/hanziDB.csv (https://github.com/ruddfawcett/hanziDB.csv),
Copyright (c) 2017 Rudd Fawcett, MIT License. The column layout and `.gitignore`
come from it. Its MIT notice is retained in `licenses/hanziDB-MIT.txt`.

## Unihan

`data/unihan/unihan-18.0.0.tsv`, and the values filled from it, are derived from
the Unicode Character Database (Unihan 18.0.0). Copyright © 1991-2026 Unicode, Inc.
Unicode License V3 — see `data/unihan/LICENSE`.

## Table of General Standard Chinese Characters

`data/gsc/gsc_level_{1,2,3}.txt` are copied from ben-hua/general_standard_chinese
(Apache-2.0) — see `data/gsc/LICENSE`. The character table itself is a 2013 State
Council gazette, an official document.

## Standard Stroke-Order Table

`data/stroke-order/汉字笔顺表_通用规范汉字8105.tsv`, and the `stroke_count` values taken
from it, derive from 《通用规范汉字笔顺规范》 (GF 0023-2020), the official stroke-order
standard issued by China's Ministry of Education and State Language Commission — a
government document. The transcription was obtained from the chinese-typing-practice.com
repository and carries no explicit open-source license of its own; see
`data/stroke-order/README.md`.
