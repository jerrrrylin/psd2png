"""psd2png - 批量 PSD 转 PNG 工具"""

import re
import sys
from pathlib import Path


def extract_base_name(filename: str) -> str:
    """
    从文件名提取基础名（品类+编号），去掉颜色/变体后缀。

    规则：匹配 "中文字符 + 数字-数字" 前缀，后面部分忽略。

    >>> extract_base_name("豹纹68919-47 南美色.psd")
    '豹纹68919-47'
    >>> extract_base_name("豹纹81912-47(非洲色).psd")
    '豹纹81912-47'
    >>> extract_base_name("蛋糕71967-47单支庄按图纸.psd")
    '蛋糕71967-47'
    """
    name = filename.rsplit(".psd", 1)[0]
    m = re.match(r"^([一-鿿]+\d+-\d+)", name)
    if m:
        return m.group(1)
    return name


def group_psd_files(files: list[Path]) -> dict[str, list[Path]]:
    """按基础名对 PSD 文件分组。"""
    groups: dict[str, list[Path]] = {}
    for f in sorted(files):
        base = extract_base_name(f.name)
        groups.setdefault(base, []).append(f)
    return groups