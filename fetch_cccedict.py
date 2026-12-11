#!/usr/bin/env python3
"""下载 CC-CEDICT，为 data/hanzidb_general_standard.csv 里的字抽出单字条目的英文释义，写入 data/cedict/cedict-<日期>.tsv。

build.py 用它给成品里仍然空着的 definition 补值。

- 来源：https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz。官方只提供最新一版，
  文件名用发布包头部声明的日期（#! date=…），下载时的 SHA-256 记在同目录的 README 里。
- 只收单字条目（繁体、简体都是一个字），按简体字归并；一个字的多个词条按文件顺序合并。
- 每个字的释义是它全部词条的全部释义，用「; 」连接，只做两处处理：去掉量词信息（CL:…）；
  把「繁|简[拼音]」写成「简[拼音]」。
- 输出两列：character、definition。原始抓取里没有的字不输出。
- data/cedict/ 下只保留这一次的抽取结果，旧日期的文件会被删掉。
- 许可：CC BY-SA 4.0，署名与许可见同目录的 README。

用法：python3 fetch_cccedict.py
"""

import csv
import gzip
import hashlib
import re
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW_CSV = ROOT / 'data' / 'hanzidb_general_standard.csv'
OUT_DIR = ROOT / 'data' / 'cedict'
OUT_PATTERN = 'cedict-{date}.tsv'

CEDICT_URL = 'https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz'
USER_AGENT = 'gsc_db.csv fetch_cccedict.py (https://github.com/marpalo/gsc_db.csv)'
ENTRY = re.compile(r'^(\S+)\s+(\S+)\s+\[([^\]]*)\]\s+(/.*)$')
TRAD_SIMP = re.compile(r'[^|\[\]\s]+\|([^|\[\]\s]+)(\[[^\]]*\])')


class FetchError(Exception):
  """下载的内容与预期不符。"""


def read_characters():
  """原始抓取里的字，保持顺序。"""
  if not RAW_CSV.is_file():
    raise FetchError(f'缺少 {RAW_CSV.relative_to(ROOT)}，先运行 python3 fetch_general_standard.py')
  with RAW_CSV.open(encoding='utf-8', newline='') as handle:
    reader = csv.DictReader(handle)
    if reader.fieldnames is None or 'character' not in reader.fieldnames:
      raise FetchError(f'{RAW_CSV.relative_to(ROOT)} 没有 character 列')
    return [row['character'] for row in reader]


def download():
  """下载发布包，返回 (解压后的文本, 头部声明的日期)。"""
  request = urllib.request.Request(CEDICT_URL, headers={'User-Agent': USER_AGENT})
  with urllib.request.urlopen(request, timeout=300) as response:
    data = response.read()
  text = gzip.decompress(data).decode('utf-8')
  found = re.search(r'^#! date=(\d{4}-\d{2}-\d{2})T', text, re.M)
  if not found:
    raise FetchError('发布包头部没有声明日期（#! date=…）')
  print(f'下载了 {len(data):,} 字节，SHA-256 {hashlib.sha256(data).hexdigest()}')
  return text, found.group(1)


def clean_gloss(gloss):
  """去掉量词信息，把「繁|简[拼音]」写成「简[拼音]」。返回空串表示这条不要。"""
  if gloss.startswith('CL:'):
    return ''
  return TRAD_SIMP.sub(r'\1\2', gloss)


def extract(text, characters):
  """返回 字 → 释义。"""
  wanted = set(characters)
  glosses = defaultdict(list)
  for line in text.splitlines():
    if line.startswith('#') or not line.strip():
      continue
    found = ENTRY.match(line)
    if not found:
      raise FetchError(f'有一行无法解析：{line[:80]!r}')
    trad, simp = found.group(1), found.group(2)
    if len(trad) != 1 or len(simp) != 1 or simp not in wanted:
      continue
    for gloss in found.group(4).strip('/').split('/'):
      gloss = clean_gloss(gloss.strip())
      if gloss and gloss not in glosses[simp]:
        glosses[simp].append(gloss)
  return {char: '; '.join(parts) for char, parts in glosses.items()}


def main():
  try:
    characters = read_characters()
    text, date = download()
    definitions = extract(text, characters)
  except (FetchError, OSError, UnicodeError) as error:
    print(f'抓取失败：{error}', file=sys.stderr)
    return 1

  OUT_DIR.mkdir(parents=True, exist_ok=True)
  for stale in OUT_DIR.glob('cedict-*.tsv'):
    stale.unlink()
  out = OUT_DIR / OUT_PATTERN.format(date=date)
  with out.open('w', encoding='utf-8', newline='') as handle:
    handle.write('character\tdefinition\n')
    for char in characters:
      if char in definitions:
        handle.write(f'{char}\t{definitions[char]}\n')
  print(f'已写出 {out.relative_to(ROOT)}：{len(definitions):,} 个字有释义（原始抓取共 {len(characters):,} 字）')
  return 0


if __name__ == '__main__':
  sys.exit(main())
