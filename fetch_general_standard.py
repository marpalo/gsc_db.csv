#!/usr/bin/env python3
"""抓取 hanziDB.org 的《通用规范汉字表》列表，把原始抓取写到 data/hanzidb_general_standard.csv。

站点这份列表按 GSC 序号排列，共 8,105 字，列与上游仓库的 hanzi_db 相同；字频一列在最后，不在 Jun Da 字频表（9,933 字）里的字为空。
根目录的 gsc_db.csv、gsc_db.json 由 build.py 从这份原始抓取生成，并补齐空字段。

- 站点只能走 http：https 证书不属于 hanzidb.org。
- 每页 100 行，逐页抓取，遇到 404 或没有数据的页为止；序号必须从 0001 起连续，否则不写文件。
- 写完后按 build.py 的规则校验（8,105 行、每个序号上的字与 data/gsc/ 三份官方字表一致等）。
  校验不通过时文件照写、留作凭证，退出码为 1；build.py 不会用它生成产物。

用法：python3 fetch_general_standard.py
"""

import re
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser

import build

PAGE_URL = 'http://hanzidb.org/character-list/general-standard?page={}'
USER_AGENT = 'gsc_db.csv fetch_general_standard.py (https://github.com/marpalo/gsc_db.csv)'
REQUEST_INTERVAL_SECONDS = 1


class FetchError(Exception):
  """站点返回的内容与预期不符。"""


class TableParser(HTMLParser):
  """把每个 <tr> 收成一组单元格，每个单元格保留全部文本节点。"""

  def __init__(self):
    super().__init__(convert_charrefs=True)
    self.rows = []
    self.cells = None
    self.chunks = None

  def handle_starttag(self, tag, attrs):
    if tag == 'tr':
      self.cells = []
    elif tag in ('td', 'th') and self.cells is not None:
      self.chunks = []

  def handle_endtag(self, tag):
    if tag in ('td', 'th') and self.chunks is not None:
      self.cells.append(self.chunks)
      self.chunks = None
    elif tag == 'tr' and self.cells is not None:
      self.rows.append(self.cells)
      self.cells = None

  def handle_data(self, data):
    if self.chunks is not None:
      self.chunks.append(data)


def cell_text(chunks):
  """单元格的全部文本节点拼起来，多余空白压成一个空格。"""
  return ' '.join(''.join(chunks).split())


def split_radical(chunks, number):
  """部首单元格是「部首字」和「部首号」两段文本；整格为空时部首与部首号都为空。"""
  parts = [chunk.strip() for chunk in chunks if chunk.strip()]
  if not parts:
    return '', ''
  if len(parts) == 2 and re.fullmatch(r'\d+\.\d+', parts[1]):
    return parts[0], parts[1]
  raise FetchError(f'序号 {number} 的部首单元格无法拆成「部首 部首号」：{parts!r}')


def parse_rows(html, page):
  """解析一页的列表，返回按页内顺序排列的行。表头和空行跳过。"""
  parser = TableParser()
  parser.feed(html)
  rows = []
  for cells in parser.rows:
    if len(cells) != 8 or not cell_text(cells[6]).isdigit():
      continue
    number = cell_text(cells[6]).zfill(4)
    row = {
      'frequency_rank': cell_text(cells[7]),
      'character': cell_text(cells[0]),
      'pinyin': cell_text(cells[1]),
      'definition': cell_text(cells[2]),
      'radical': '',
      'radical_code': '',
      'stroke_count': cell_text(cells[4]),
      'hsk_level': cell_text(cells[5]),
      'general_standard_num': number,
    }
    row['radical'], row['radical_code'] = split_radical(cells[3], number)
    if len(row['character']) != 1:
      raise FetchError(f'第 {page} 页序号 {number} 的字不是单个字符：{row["character"]!r}')
    if row['frequency_rank'] and not row['frequency_rank'].isdigit():
      raise FetchError(f'第 {page} 页序号 {number} 的字频名次不是数字：{row["frequency_rank"]!r}')
    rows.append(row)
  return rows


def fetch_page(page):
  request = urllib.request.Request(PAGE_URL.format(page), headers={'User-Agent': USER_AGENT})
  with urllib.request.urlopen(request, timeout=30) as response:
    charset = response.headers.get_content_charset() or 'utf-8'
    return response.read().decode(charset)


def collect():
  """从第 1 页抓起，序号必须从 0001 起连续排列。"""
  rows = []
  page = 1
  while True:
    try:
      html = fetch_page(page)
    except urllib.error.HTTPError as error:
      if error.code == 404:
        break
      raise FetchError(f'第 {page} 页返回 HTTP {error.code}') from error
    page_rows = parse_rows(html, page)
    if not page_rows:
      break
    for row in page_rows:
      if int(row['general_standard_num']) != len(rows) + 1:
        raise FetchError(
          f'第 {page} 页序号 {row["general_standard_num"]} 应为 {len(rows) + 1:04d}：站点的序号不连续'
        )
      rows.append(row)
    print(f'第 {page} 页：{len(page_rows)} 行，序号 {page_rows[0]["general_standard_num"]}–{page_rows[-1]["general_standard_num"]}')
    page += 1
    time.sleep(REQUEST_INTERVAL_SECONDS)
  return rows


def main():
  try:
    rows = collect()
    if not rows:
      raise FetchError('站点没有返回任何数据行')
  except (FetchError, OSError, UnicodeError) as error:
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
