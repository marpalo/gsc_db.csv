#!/usr/bin/env python3
"""下载 Unihan 18.0.0，为 data/hanzidb_general_standard.csv 里的字抽出 4 个字段，写入 data/unihan/unihan-18.0.0.tsv。

build.py 用这份抽取结果给成品的空字段补值。只保留用得到的字和字段，仓库里不存完整的 Unihan。

- 来源固定为 18.0.0：https://www.unicode.org/Public/18.0.0/ucd/Unihan.zip，下载后核对 SHA-256。
- 字段位置以压缩包内各文件为准，不写死：
  kMandarin（普通话读音，多个读音按常用度用空格分隔）、kDefinition（英文释义）、
  kTotalStrokes（笔画数）、kRSUnicode（部首号.剩余笔画数）。
- 原始抓取里的每个字占一行，没有的字段留空。
- 许可：Unicode License V3，全文见同目录的 LICENSE。

用法：python3 fetch_unihan.py
"""

import csv
import hashlib
import io
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW_CSV = ROOT / 'data' / 'hanzidb_general_standard.csv'
OUT_DIR = ROOT / 'data' / 'unihan'
OUT_TSV = OUT_DIR / 'unihan-18.0.0.tsv'

UNIHAN_VERSION = '18.0.0'
UNIHAN_URL = f'https://www.unicode.org/Public/{UNIHAN_VERSION}/ucd/Unihan.zip'
UNIHAN_SHA256 = '4c93ea9c1f636451729a840978f1667a53886af37ba854fdcce109721c63d43e'
FIELDS = ('kMandarin', 'kDefinition', 'kTotalStrokes', 'kRSUnicode')
USER_AGENT = 'gsc_db.csv fetch_unihan.py (https://github.com/marpalo/gsc_db.csv)'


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
  """下载 Unihan.zip，返回它的字节内容。"""
  request = urllib.request.Request(UNIHAN_URL, headers={'User-Agent': USER_AGENT})
  with urllib.request.urlopen(request, timeout=300) as response:
    return response.read()


def extract(data, characters):
  """从压缩包里抽出字段的值。返回 字 → {字段: 值}，以及压缩包里声明的版本号。"""
  wanted = set(characters)
  values = {char: {} for char in characters}
  versions = set()
  with zipfile.ZipFile(io.BytesIO(data)) as archive:
    for name in sorted(archive.namelist()):
      if not re.fullmatch(r'Unihan_\w+\.txt', name):
        continue
      with archive.open(name) as handle:
        for raw in handle:
          line = raw.decode('utf-8')
          if line.startswith('#'):
            found = re.match(r'# Unicode Version (\S+)', line)
            if found:
              versions.add(found.group(1))
            continue
          if not line.strip():
            continue
          codepoint, key, value = line.rstrip('\n').split('\t', 2)
          char = chr(int(codepoint[2:], 16))
          if key in FIELDS and char in wanted:
            values[char][key] = value
  return values, versions


def main():
  try:
    characters = read_characters()
    data = download()
    digest = hashlib.sha256(data).hexdigest()
    if digest != UNIHAN_SHA256:
      raise FetchError(f'Unihan.zip 的 SHA-256 是 {digest}，与 {UNIHAN_VERSION} 的记录值不同')
    values, versions = extract(data, characters)
    if versions != {UNIHAN_VERSION}:
      raise FetchError(f'压缩包里声明的版本是 {sorted(versions)}，不是 {UNIHAN_VERSION}')
  except (FetchError, OSError, UnicodeError, zipfile.BadZipFile) as error:
    print(f'抓取失败：{error}', file=sys.stderr)
    return 1

  OUT_DIR.mkdir(parents=True, exist_ok=True)
  with OUT_TSV.open('w', encoding='utf-8', newline='') as handle:
    handle.write('character\t' + '\t'.join(FIELDS) + '\n')
    for char in characters:
      handle.write(char + '\t' + '\t'.join(values[char].get(field, '') for field in FIELDS) + '\n')
  print(f'已写出 {OUT_TSV.relative_to(ROOT)}：{len(characters):,} 行，来自 Unihan {UNIHAN_VERSION}')
  for field in FIELDS:
    print(f'  {field:<16}{sum(1 for char in characters if values[char].get(field)):>7,} 行有值')
  return 0


if __name__ == '__main__':
  sys.exit(main())
