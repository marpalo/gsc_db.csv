"""hanziDB.org 列表页的抓取与解析，fetch_general_standard.py 和 fetch_by_frequency.py 共用。

站点有两个列表：按 GSC 序号排列的《通用规范汉字表》列表、按字频排列的列表。两者的表格结构相同，
每行 8 格：字、拼音、释义、部首（部首字 + 不换行空格 + 部首号）、笔画数、HSK 级别、GSC 序号、字频名次。
最后两格都可能为空：不在 GSC 内的字没有序号，不在 Jun Da 字频表里的字没有名次。
"""

import re
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser

BASE_URL = 'http://hanzidb.org/character-list/{list_path}?page={page}'
USER_AGENT = 'gsc_db.csv (https://github.com/marpalo/gsc_db.csv)'
REQUEST_INTERVAL_SECONDS = 1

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


def split_radical(chunks, label):
  """部首单元格是「部首字」和「部首号」两段文本；整格为空时部首与部首号都为空。"""
  parts = [chunk.strip() for chunk in chunks if chunk.strip()]
  if not parts:
    return '', ''
  if len(parts) == 2 and re.fullmatch(r'\d+\.\d+', parts[1]):
    return parts[0], parts[1]
  raise FetchError(f'{label} 的部首单元格无法拆成「部首 部首号」：{parts!r}')


def parse_rows(html, page):
  """解析一页的列表，返回按页内顺序排列的行。表头和空行跳过：GSC 序号或字频名次至少一格是数字才算数据行。"""
  parser = TableParser()
  parser.feed(html)
  rows = []
  for cells in parser.rows:
    if len(cells) != 8:
      continue
    number, rank = cell_text(cells[6]), cell_text(cells[7])
    if not (number.isdigit() or rank.isdigit()):
      continue
    label = f'第 {page} 页序号 {number or "—"} 名次 {rank or "—"}'
    row = {
      'frequency_rank': rank if rank.isdigit() else '',
      'character': cell_text(cells[0]),
      'pinyin': cell_text(cells[1]),
      'definition': cell_text(cells[2]),
      'radical': '',
      'radical_code': '',
      'stroke_count': cell_text(cells[4]),
      'hsk_level': cell_text(cells[5]),
      'general_standard_num': number.zfill(4) if number.isdigit() else '',
    }
    row['radical'], row['radical_code'] = split_radical(cells[3], label)
    if len(row['character']) != 1:
      raise FetchError(f'{label} 的字不是单个字符：{row["character"]!r}')
    # 笔画数偶尔有两个值（如 范 的 "8 9"），也可能为空
    if row['stroke_count'] and not re.fullmatch(r'\d+( \d+)*', row['stroke_count']):
      raise FetchError(f'{label} 的笔画数不是数字：{row["stroke_count"]!r}')
    if row['hsk_level'] and not row['hsk_level'].isdigit():
      raise FetchError(f'{label} 的 HSK 级别不是数字：{row["hsk_level"]!r}')
    rows.append(row)
  return rows


def fetch_page(list_path, page):
  """站点只能走 http：https 证书不属于 hanzidb.org。"""
  request = urllib.request.Request(BASE_URL.format(list_path=list_path, page=page), headers={'User-Agent': USER_AGENT})
  with urllib.request.urlopen(request, timeout=30) as response:
    charset = response.headers.get_content_charset() or 'utf-8'
    return response.read().decode(charset)


def iter_pages(list_path):
  """从第 1 页起逐页抓取，每次产出一页的行；遇到 404 或没有数据的页为止。"""
  page = 1
  while True:
    try:
      html = fetch_page(list_path, page)
    except urllib.error.HTTPError as error:
      if error.code == 404:
        return
      raise FetchError(f'第 {page} 页返回 HTTP {error.code}') from error
    rows = parse_rows(html, page)
    if not rows:
      return
    yield page, rows
    page += 1
    time.sleep(REQUEST_INTERVAL_SECONDS)
