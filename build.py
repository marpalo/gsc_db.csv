#!/usr/bin/env python3
"""由原始抓取生成 gsc_db.csv 与 gsc_db.json：校验，用 Unihan 18.0.0 和 CC-CEDICT 补齐空字段，HSK 级别换成 3.0 版。

输入
- data/hanzidb_general_standard.csv：fetch_general_standard.py 抓取的 hanziDB.org《通用规范汉字表》列表，
  8,105 行，按 GSC 序号排列，列与上游仓库的 hanzi_db 相同（见 FIELDS）。
- data/unihan/unihan-18.0.0.tsv：fetch_unihan.py 从 Unihan 18.0.0 抽出的 4 个字段。
- data/hsk30/hsk30-chars.json：HSK 3.0 认读字表，每个字所在的级别。
- data/cedict/cedict-<日期>.tsv：fetch_cccedict.py 从 CC-CEDICT 抽出的单字释义。
- data/stroke-order/汉字笔顺表_通用规范汉字8105.tsv：《通用规范汉字笔顺规范》（GF 0023-2020）的笔顺表，笔画数的来源。
- data/gsc/gsc_level_{1,2,3}.txt：官方三份字表。

处理
- 校验原始抓取：列名与列序、8,105 行、序号 0001–8105 按序排列、每个序号上的字与官方字表一致，
  以及字频名次、部首号、笔画数、HSK 级别的格式。
- 只给空着的单元格补值，原始抓取里已有的值一律不动：
    pinyin        ← kMandarin 的第一个读音
    definition    ← kDefinition
    radical_code  ← kRSUnicode 的主值：去掉表示简化字形的撇号，剩余笔画数为负时记 0
    radical       ← 部首号对应的部首字，沿用原始数据里「部首号 → 部首字」的对应关系
  之后 definition 还空着的，用 CC-CEDICT 的单字释义补（合并规则见 fetch_cccedict.py）。
- stroke_count 整列改用《通用规范汉字笔顺规范》笔顺表的笔画数；笔顺表的总表序号就是 GSC 序号，
  两者对不上则报错。笔顺表里没有的字才沿用 Unihan 的 kTotalStrokes 或原始抓取的值。
- frequency_rank：不在 Jun Da 字频表里的字没有真实名次，按 GSC 序号从 10000 起顺次编配合成名次。
  合成名次只为让使用者能完整排序，排在全部真实名次（最大 9,933）之后。
- hsk_level 整列换成 HSK 3.0 认读字表的等级：1–6，七—九级记 7-9，不在字表里的字留空。
  原始抓取里的 HSK 2.0 级别不进成品。
- 写出根目录的 gsc_db.csv 与 gsc_db.json（JSON Lines，空值写 null）。

用法
- python3 build.py：生成两个文件并打印统计。
- python3 build.py --check：只比对，已提交的产物与应有内容不一致时退出码为 1。
"""

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW_CSV = ROOT / 'data' / 'hanzidb_general_standard.csv'
UNIHAN_TSV = ROOT / 'data' / 'unihan' / 'unihan-18.0.0.tsv'
GSC_DIR = ROOT / 'data' / 'gsc'
HSK30_JSON = ROOT / 'data' / 'hsk30' / 'hsk30-chars.json'
CEDICT_DIR = ROOT / 'data' / 'cedict'
STROKE_TSV = ROOT / 'data' / 'stroke-order' / '汉字笔顺表_通用规范汉字8105.tsv'
OUT_CSV = ROOT / 'gsc_db.csv'
OUT_JSON = ROOT / 'gsc_db.json'

FIELDS = [
  'frequency_rank',
  'character',
  'pinyin',
  'definition',
  'radical',
  'radical_code',
  'stroke_count',
  'hsk_level',
  'general_standard_num',
]
UNIHAN_FIELDS = ('kMandarin', 'kDefinition', 'kTotalStrokes', 'kRSUnicode')
RANK_FIELD = 'frequency_rank'
CHAR_FIELD = 'character'
GSC_FIELD = 'general_standard_num'
TIER_SIZES = ((1, 3500), (2, 3000), (3, 1605))
TIER_NAMES = {1: '一级', 2: '二级', 3: '三级'}
TOTAL = sum(size for _, size in TIER_SIZES)
SYNTHETIC_RANK_BASE = 10000
HSK_LEVELS = ('1', '2', '3', '4', '5', '6', '7-9')
PINYIN = re.compile(r'[a-züāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜńňǹḿ]+')


class BuildError(Exception):
  """输入数据不符合预期。"""


def read_gsc():
  """读三份官方字表，返回 字 → 序号。行数、编号、跨级重复有任何不对都直接报错。"""
  numbers = {}
  expected = 1
  for tier, size in TIER_SIZES:
    path = GSC_DIR / f'gsc_level_{tier}.txt'
    count = 0
    for lineno, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
      if not line.strip():
        continue
      parts = line.split()
      if len(parts) != 2 or len(parts[1]) != 1:
        raise BuildError(f'{path.name} 第 {lineno} 行应为「序号 字」，实际是 {line!r}')
      number, char = parts
      if not number.isdigit() or int(number) != expected:
        raise BuildError(f'{path.name} 第 {lineno} 行的序号是 {number}，应为 {expected:04d}（全表连续编号）')
      if char in numbers:
        raise BuildError(f'{path.name} 第 {lineno} 行的 {char} 已在序号 {numbers[char]:04d} 出现')
      numbers[char] = expected
      expected += 1
      count += 1
    if count != size:
      raise BuildError(f'{path.name} 应有 {size} 字，实际 {count} 字')
  return numbers


def read_raw(path=RAW_CSV):
  """读原始抓取，返回行。列名与列序必须与 FIELDS 一致。"""
  if not path.is_file():
    raise BuildError(f'缺少 {path.relative_to(ROOT)}，先运行 python3 fetch_general_standard.py')
  with path.open(encoding='utf-8', newline='') as handle:
    reader = csv.DictReader(handle)
    if reader.fieldnames != FIELDS:
      raise BuildError(f'{path.name} 的列名或列序不对，应为 {", ".join(FIELDS)}')
    return list(reader)


def validate(rows, gsc):
  """按官方字表校验行，返回错误列表；空列表表示通过。"""
  errors = []
  if len(rows) != len(gsc):
    errors.append(f'应有 {len(gsc)} 行，实际 {len(rows)} 行')

  official = {number: char for char, number in gsc.items()}
  ranks = set()
  numbers = []
  for row in rows:
    if None in row or None in row.values():
      errors.append(f'有一行的列数不是 {len(FIELDS)}：{row.get(CHAR_FIELD)!r}')
      continue
    char = row[CHAR_FIELD]
    number = row[GSC_FIELD]
    if not re.fullmatch(r'\d{4}', number) or int(number) not in official:
      errors.append(f'{char} 的 GSC 序号是 {number!r}，应在 0001–{TOTAL:04d} 之间')
      continue
    numbers.append(int(number))
    if official[int(number)] != char:
      errors.append(f'序号 {number} 上的字是 {char}，官方字表是 {official[int(number)]}')

    rank = row[RANK_FIELD]
    if rank:
      if not rank.isdigit():
        errors.append(f'{char} 的字频名次是 {rank!r}，不是数字')
      elif rank in ranks:
        errors.append(f'{char} 的字频名次 {rank} 与别的字重复')
      ranks.add(rank)
    code = row['radical_code']
    if bool(row['radical']) != bool(code) or (code and not re.fullmatch(r'\d+\.\d+', code)):
      errors.append(f'{char} 的部首、部首号是 {row["radical"]!r}、{code!r}，应同时为空，或形如「白」「106.3」')
    strokes = row['stroke_count']
    if strokes and not re.fullmatch(r'\d+( \d+)*', strokes):
      errors.append(f'{char} 的笔画数是 {strokes!r}，不是数字')
    if row['hsk_level'] and row['hsk_level'] not in HSK_LEVELS:
      errors.append(f'{char} 的 HSK 级别是 {row["hsk_level"]!r}，应为 1–6、7-9 或空')

  if len(numbers) == len(gsc) and numbers != list(range(1, len(gsc) + 1)):
    errors.append(f'行没有按 GSC 序号 0001–{TOTAL:04d} 排列')
  return errors


def read_unihan():
  """读 Unihan 抽取结果，返回 字 → {字段: 值}；没有的值是空串。"""
  if not UNIHAN_TSV.is_file():
    raise BuildError(f'缺少 {UNIHAN_TSV.relative_to(ROOT)}，先运行 python3 fetch_unihan.py')
  table = {}
  with UNIHAN_TSV.open(encoding='utf-8', newline='') as handle:
    header = handle.readline().rstrip('\n').split('\t')
    if header != [CHAR_FIELD, *UNIHAN_FIELDS]:
      raise BuildError(f'{UNIHAN_TSV.name} 的表头不对')
    for line in handle:
      char, *values = line.rstrip('\n').split('\t')
      if len(char) != 1 or len(values) != len(UNIHAN_FIELDS):
        raise BuildError(f'{UNIHAN_TSV.name} 有一行格式不对：{line.rstrip()!r}')
      table[char] = dict(zip(UNIHAN_FIELDS, values))
  return table


def radical_chars(rows):
  """从行里读出「部首号 → 部首字」的对应关系。"""
  chars = {}
  for row in rows:
    if row['radical_code']:
      number = int(row['radical_code'].split('.')[0])
      if chars.setdefault(number, row['radical']) != row['radical']:
        raise BuildError(f'部首号 {number} 对应了多个部首字')
  return chars


def unihan_radical_code(value):
  """kRSUnicode 的值转成成品的部首号：取主值，去掉表示简化字形的撇号，剩余笔画数为负时记 0。"""
  found = re.fullmatch(r"(\d+)'+\.(-?\d+)", value.split()[0]) if value else None
  if not found:
    return ''
  return f'{int(found.group(1))}.{max(0, int(found.group(2)))}'


def fill_unihan(rows, unihan):
  """用 Unihan 给空着的单元格补值，返回新的行。传入的行不改。

  stroke_count 在这里只是兜底：成品最终以《通用规范汉字笔顺规范》笔顺表为准（见 apply_stroke_counts），
  笔顺表里没有的字才用得上这里的值。
  """
  radical_of = radical_chars(rows)
  filled = [dict(row) for row in rows]
  for row in filled:
    entry = unihan.get(row[CHAR_FIELD], {})

    reading = entry.get('kMandarin', '').split()[:1]
    if not row['pinyin'] and reading and PINYIN.fullmatch(reading[0]):
      row['pinyin'] = reading[0]

    definition = entry.get('kDefinition', '').strip()
    if not row['definition'] and definition:
      row['definition'] = definition

    strokes = entry.get('kTotalStrokes', '').split()[:1]
    if not row['stroke_count'] and strokes and strokes[0].isdigit():
      row['stroke_count'] = strokes[0]

    code = unihan_radical_code(entry.get('kRSUnicode', ''))
    radical = radical_of.get(int(code.split('.')[0])) if code else None
    if not row['radical_code'] and not row['radical'] and radical:
      row['radical_code'] = code
      row['radical'] = radical
  return filled


def read_cedict():
  """读 CC-CEDICT 抽取结果，返回 字 → 释义。目录里只能有一份抽取结果。"""
  if not CEDICT_DIR.is_dir():
    raise BuildError(f'缺少 {CEDICT_DIR.relative_to(ROOT)}，先运行 python3 fetch_cccedict.py')
  found = sorted(CEDICT_DIR.glob('cedict-*.tsv'))
  if not found:
    raise BuildError(f'{CEDICT_DIR.relative_to(ROOT)} 里没有 cedict-*.tsv，先运行 python3 fetch_cccedict.py')
  if len(found) > 1:
    raise BuildError(f'{CEDICT_DIR.relative_to(ROOT)} 里有多份抽取结果，只留一份：' + '、'.join(path.name for path in found))
  path = found[0]
  definitions = {}
  with path.open(encoding='utf-8', newline='') as handle:
    if handle.readline().rstrip('\n') != 'character\tdefinition':
      raise BuildError(f'{path.name} 的表头不对')
    for line in handle:
      char, _, definition = line.rstrip('\n').partition('\t')
      if len(char) != 1 or not definition or '\t' in definition:
        raise BuildError(f'{path.name} 有一行格式不对：{line.rstrip()!r}')
      if char in definitions:
        raise BuildError(f'{path.name} 里 {char} 出现了多次')
      definitions[char] = definition
  return definitions


def fill_cedict(rows, definitions):
  """给 definition 还空着的单元格补 CC-CEDICT 的释义。传入的行不改。"""
  filled = [dict(row) for row in rows]
  for row in filled:
    if not row['definition'] and row[CHAR_FIELD] in definitions:
      row['definition'] = definitions[row[CHAR_FIELD]]
  return filled


def read_stroke_table():
  """读《通用规范汉字笔顺规范》笔顺表，返回 字 → (笔画数, 总表序号)。"""
  if not STROKE_TSV.is_file():
    raise BuildError(f'缺少 {STROKE_TSV.relative_to(ROOT)}')
  table = {}
  with STROKE_TSV.open(encoding='utf-8-sig', newline='') as handle:
    reader = csv.DictReader(handle, delimiter='\t')
    missing = [name for name in ('汉字', '总表序号', '笔画数') if name not in (reader.fieldnames or [])]
    if missing:
      raise BuildError(f'{STROKE_TSV.name} 缺少列：{"、".join(missing)}')
    for row in reader:
      char, number, strokes = row['汉字'], row['总表序号'], row['笔画数']
      if len(char) != 1 or not number.isdigit() or not strokes.isdigit():
        raise BuildError(
          f'{STROKE_TSV.name} 有一行格式不对：汉字 {char!r}、总表序号 {number!r}、笔画数 {strokes!r}'
        )
      if char in table:
        raise BuildError(f'{STROKE_TSV.name} 里 {char} 出现了多次')
      table[char] = (strokes, int(number))
  return table


def apply_stroke_counts(rows, table):
  """stroke_count 整列改用笔顺表的值，表里没有的字保留原值。传入的行不改。

  笔顺表的总表序号就是 GSC 序号，对不上说明两份数据有问题，直接报错。
  """
  filled = [dict(row) for row in rows]
  for row in filled:
    entry = table.get(row[CHAR_FIELD])
    if not entry:
      continue
    if entry[1] != int(row[GSC_FIELD]):
      raise BuildError(f'{row[CHAR_FIELD]} 在笔顺表里的序号是 {entry[1]}，这里是 {row[GSC_FIELD]}')
    row['stroke_count'] = entry[0]
  return filled


def read_hsk30():
  """读 HSK 3.0 认读字表，返回 字 → 级别：'1'–'6'，七—九级是 '7-9'。"""
  if not HSK30_JSON.is_file():
    raise BuildError(f'缺少 {HSK30_JSON.relative_to(ROOT)}')
  try:
    data = json.loads(HSK30_JSON.read_text(encoding='utf-8'))
  except ValueError as error:
    raise BuildError(f'{HSK30_JSON.name} 不是合法的 JSON：{error}') from error
  items = data.get('items') if isinstance(data, dict) else None
  if not isinstance(items, dict) or not items:
    raise BuildError(f'{HSK30_JSON.name} 里没有 items')
  levels = {}
  for char, entry in items.items():
    level = entry.get('level') if isinstance(entry, dict) else None
    if len(char) != 1 or type(level) is not int or not 1 <= level <= len(HSK_LEVELS):
      raise BuildError(f'{HSK30_JSON.name} 里 {char!r} 的条目不对：{entry!r}')
    levels[char] = HSK_LEVELS[level - 1]
  return levels


def apply_hsk30(rows, levels):
  """把 hsk_level 整列换成 HSK 3.0 认读字表的级别，不在字表里的字留空。传入的行不改。"""
  return [{**row, 'hsk_level': levels.get(row[CHAR_FIELD], '')} for row in rows]


def rank_unranked(rows):
  """给没有字频名次的字编配合成名次：按 GSC 序号从 SYNTHETIC_RANK_BASE 起递增。传入的行不改。

  这些字不在 Jun Da 字频表里。合成名次只为让使用者能完整排序，必须排在全部真实名次之后。
  调用前行必须已通过 validate（行按 GSC 序号排列）。
  """
  real = [int(row[RANK_FIELD]) for row in rows if row[RANK_FIELD]]
  if real and max(real) >= SYNTHETIC_RANK_BASE:
    raise BuildError(f'真实字频名次最大是 {max(real):,}，不小于合成名次的起点 {SYNTHETIC_RANK_BASE:,}')
  filled = [dict(row) for row in rows]
  for offset, row in enumerate(row for row in filled if not row[RANK_FIELD]):
    row[RANK_FIELD] = str(SYNTHETIC_RANK_BASE + offset)
  return filled


def render_csv(rows):
  buffer = io.StringIO(newline='')
  writer = csv.DictWriter(buffer, fieldnames=FIELDS, lineterminator='\n')
  writer.writeheader()
  writer.writerows(rows)
  return buffer.getvalue()


def render_json(rows):
  records = ({field: None if row[field] == '' else row[field] for field in FIELDS} for row in rows)
  return ''.join(json.dumps(record, ensure_ascii=True, separators=(',', ':')) + '\n' for record in records)


def products(rows):
  """返回 [(路径, 应有内容)]。"""
  return [(OUT_CSV, render_csv(rows)), (OUT_JSON, render_json(rows))]


def tier_of(number):
  """序号 → 级别：一级 0001–3500，二级 3501–6500，三级 6501–8105。"""
  low = 1
  for tier, size in TIER_SIZES:
    if number < low + size:
      return tier
    low += size
  raise BuildError(f'序号 {number} 超出 {TOTAL}')


def print_summary(raw, rows, definition_fills):
  """调用前行必须已通过 validate。definition_fills 是 (Unihan 补的个数, CC-CEDICT 补的个数)。"""
  synthetic = [row for row in rows if int(row[RANK_FIELD]) >= SYNTHETIC_RANK_BASE]
  print(f"{'':<6}{'GSC 字数':>12}{'Jun Da 名次':>15}{'合成名次':>11}")
  totals = [0, 0, 0]
  for tier, _ in TIER_SIZES:
    in_tier = [row for row in rows if tier_of(int(row[GSC_FIELD])) == tier]
    have = sum(1 for row in in_tier if int(row[RANK_FIELD]) < SYNTHETIC_RANK_BASE)
    totals = [totals[0] + len(in_tier), totals[1] + have, totals[2] + len(in_tier) - have]
    print(f'{TIER_NAMES[tier]:<6}{len(in_tier):>12,}{have:>15,}{len(in_tier) - have:>11,}')
  print(f"{'合计':<6}{totals[0]:>12,}{totals[1]:>15,}{totals[2]:>11,}")
  if synthetic:
    last = max(int(row[RANK_FIELD]) for row in synthetic)
    print(f'合成名次 {SYNTHETIC_RANK_BASE:,}–{last:,}（{len(synthetic):,} 字，按 GSC 序号递增，不是字频）')

  print(f"{'列':<20}{'原始抓取非空':>14}{'成品非空':>11}{'成品为空':>11}")
  for field in FIELDS[1:]:
    before = sum(1 for row in raw if row[field])
    after = sum(1 for row in rows if row[field])
    print(f'  {field:<18}{before:>14,}{after:>11,}{len(rows) - after:>11,}')
  print('成品里 hsk_level 各级字数：' + ' / '.join(
    f'{level} {sum(1 for row in rows if row["hsk_level"] == level):,}' for level in HSK_LEVELS
  ))
  print(f'definition 的补值：Unihan 18.0.0 补 {definition_fills[0]:,}，CC-CEDICT 补 {definition_fills[1]:,}')
  print(
    'stroke_count 取自《通用规范汉字笔顺规范》笔顺表：与原始抓取不同的 '
    f'{sum(1 for before, after in zip(raw, rows) if before["stroke_count"] != after["stroke_count"]):,} 处'
  )


def main():
  parser = argparse.ArgumentParser(description='由原始抓取生成 gsc_db.csv / gsc_db.json：用 Unihan 和 CC-CEDICT 补空字段，HSK 级别换成 3.0 版，无字频的字编配合成名次')
  parser.add_argument('--check', action='store_true', help='只比对，已提交的产物与应有内容不一致时退出码为 1')
  args = parser.parse_args()

  try:
    gsc = read_gsc()
    raw = read_raw()
  except (BuildError, FileNotFoundError) as error:
    print(f'构建失败：{error}', file=sys.stderr)
    return 1

  errors = validate(raw, gsc)
  if errors:
    print(f'构建失败，原始抓取共 {len(errors)} 处问题，未写出任何文件：', file=sys.stderr)
    for error in errors[:30]:
      print(f'  {error}', file=sys.stderr)
    return 1

  try:
    after_unihan = fill_unihan(raw, read_unihan())
    after_cedict = fill_cedict(after_unihan, read_cedict())
    rows = rank_unranked(apply_stroke_counts(apply_hsk30(after_cedict, read_hsk30()), read_stroke_table()))
    errors = validate(rows, gsc)
    if errors:
      raise BuildError('处理后的数据没有通过校验：' + '；'.join(errors[:5]))
  except (BuildError, FileNotFoundError) as error:
    print(f'构建失败：{error}', file=sys.stderr)
    return 1

  definition_fills = (
    sum(1 for before, after in zip(raw, after_unihan) if not before['definition'] and after['definition']),
    sum(1 for before, after in zip(after_unihan, after_cedict) if not before['definition'] and after['definition']),
  )
  print_summary(raw, rows, definition_fills)
  if args.check:
    stale = [path for path, text in products(rows) if not path.is_file() or path.read_bytes() != text.encode('utf-8')]
    print('产物与输入一致' if not stale else '与输入不一致、需要重新运行 python3 build.py 的文件：' + '、'.join(path.name for path in stale))
    return 1 if stale else 0

  for path, text in products(rows):
    with path.open('w', encoding='utf-8', newline='') as handle:
      handle.write(text)
  print(f'已写出 {OUT_CSV.name}、{OUT_JSON.name}，各 {len(rows):,} 行')
  return 0


if __name__ == '__main__':
  sys.exit(main())
