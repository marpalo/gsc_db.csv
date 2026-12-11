#!/usr/bin/env python3
"""抓取 hanziDB.org 按字频排列的列表，把原始抓取写到 data/hanzidb_by_frequency.csv。

这份列表是 Jun Da 现代汉语字频表的全量（9,933 字），build.py 从中取不在 GSC 内的字，接在成品里 GSC 字的后面。
列与 GSC 列表相同，解析代码共用（见 hanzidb.py）。

- 每页 100 行，逐页抓取，遇到 404 或没有数据的页为止；名次必须从 1 起连续，否则不写文件。
- 写完后核对 GSC 序号：在 GSC 内的字，站点给的序号必须与 data/gsc/ 官方字表一致；不在 GSC 内的字不应有序号。
  不通过时文件照写、留作凭证，退出码为 1；build.py 不会用它生成产物。

用法：python3 fetch_by_frequency.py
"""

import sys

import build
import hanzidb

OUT_CSV = build.ROOT / 'data' / 'hanzidb_by_frequency.csv'


def collect():
  """从第 1 页抓起，名次必须从 1 起连续排列。"""
  rows = []
  for page, page_rows in hanzidb.iter_pages('by-frequency'):
    for row in page_rows:
      if int(row['frequency_rank']) != len(rows) + 1:
        raise hanzidb.FetchError(
          f'第 {page} 页名次 {row["frequency_rank"]} 应为 {len(rows) + 1}：站点的名次不连续'
        )
      rows.append(row)
    print(f'第 {page} 页：{len(page_rows)} 行，名次 {page_rows[0]["frequency_rank"]}–{page_rows[-1]["frequency_rank"]}')
  return rows


def check_gsc_numbers(rows, gsc):
  """返回错误列表，空列表表示通过。gsc 是官方字表的 字 → 序号。"""
  errors = []
  for row in rows:
    char, number = row['character'], row['general_standard_num']
    if char in gsc and int(number) != gsc[char]:
      errors.append(f'{char} 站点记的 GSC 序号是 {number}，官方字表是 {gsc[char]:04d}')
    if char not in gsc and number:
      errors.append(f'{char} 不在 GSC 内，站点却记了序号 {number}')
  return errors


def main():
  try:
    rows = collect()
    if not rows:
      raise hanzidb.FetchError('站点没有返回任何数据行')
  except (hanzidb.FetchError, OSError, UnicodeError) as error:
    print(f'抓取失败：{error}', file=sys.stderr)
    return 1

  OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
  with OUT_CSV.open('w', encoding='utf-8', newline='') as handle:
    handle.write(build.render_csv(rows))
  print(f'已写出 {OUT_CSV.relative_to(build.ROOT)}，{len(rows):,} 行')

  try:
    errors = check_gsc_numbers(rows, build.read_gsc())
  except (build.BuildError, FileNotFoundError) as error:
    errors = [str(error)]
  if errors:
    print(f'抓到的数据有 {len(errors)} 处与预期不符，build.py 不会用它生成产物：', file=sys.stderr)
    for error in errors[:30]:
      print(f'  {error}', file=sys.stderr)
    return 1
  print(f'接着运行 python3 build.py 生成 {build.OUT_CSV.name} 与 {build.OUT_JSON.name}')
  return 0


if __name__ == '__main__':
  sys.exit(main())
