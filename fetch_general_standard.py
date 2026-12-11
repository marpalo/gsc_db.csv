#!/usr/bin/env python3
"""抓取 hanziDB.org 的《通用规范汉字表》列表，把原始抓取写到 data/hanzidb_general_standard.csv。

站点这份列表按 GSC 序号排列，共 8,105 字，列与上游仓库的 hanzi_db 相同；字频一列在最后，不在 Jun Da 字频表（9,933 字）里的字为空。
根目录的 gsc_db.csv、gsc_db.json 由 build.py 从这份原始抓取和 data/hanzidb_by_frequency.csv 生成。

- 每页 100 行，逐页抓取，遇到 404 或没有数据的页为止；序号必须从 0001 起连续，否则不写文件。
- 写完后按 build.py 的规则校验（8,105 行、每个序号上的字与 data/gsc/ 三份官方字表一致等）。
  校验不通过时文件照写、留作凭证，退出码为 1；build.py 不会用它生成产物。

用法：python3 fetch_general_standard.py
"""

import sys

import build
import hanzidb


def collect():
  """从第 1 页抓起，序号必须从 0001 起连续排列。"""
  rows = []
  for page, page_rows in hanzidb.iter_pages('general-standard'):
    for row in page_rows:
      if int(row['general_standard_num']) != len(rows) + 1:
        raise hanzidb.FetchError(
          f'第 {page} 页序号 {row["general_standard_num"]} 应为 {len(rows) + 1:04d}：站点的序号不连续'
        )
      rows.append(row)
    print(f'第 {page} 页：{len(page_rows)} 行，序号 {page_rows[0]["general_standard_num"]}–{page_rows[-1]["general_standard_num"]}')
  return rows


def main():
  try:
    rows = collect()
    if not rows:
      raise hanzidb.FetchError('站点没有返回任何数据行')
  except (hanzidb.FetchError, OSError, UnicodeError) as error:
    print(f'抓取失败：{error}', file=sys.stderr)
    return 1

  build.RAW_CSV.parent.mkdir(parents=True, exist_ok=True)
  with build.RAW_CSV.open('w', encoding='utf-8', newline='') as handle:
    handle.write(build.render_csv(rows))
  print(f'已写出 {build.RAW_CSV.relative_to(build.ROOT)}，{len(rows):,} 行')

  try:
    errors = build.validate(rows, build.read_gsc())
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
