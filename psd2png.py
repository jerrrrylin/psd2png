"""psd2png - 批量 PSD 转 PNG 工具"""

import re
import shutil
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


def convert_psd_to_png(psd_path: Path, png_path: Path) -> None:
    """将单个 PSD 文件转为 PNG。"""
    from psd_tools import PSDImage

    psd = PSDImage.open(psd_path)
    img = psd.composite()
    img.save(str(png_path))


def process_group(
    base: str,
    files: list[Path],
    src_dir: Path,
    output_dir: Path,
    dry_run: bool = False,
) -> None:
    """处理一个分组：移动源文件 + 转换 PNG。"""
    folder = output_dir / base
    src_folder = folder / "源文件"
    png_folder = folder / "PNG"

    if dry_run:
        return

    src_folder.mkdir(parents=True, exist_ok=True)
    png_folder.mkdir(parents=True, exist_ok=True)

    total = len(files)
    for i, psd_path in enumerate(files, 1):
        png_name = psd_path.stem + ".png"
        png_path = png_folder / png_name

        print(f"  [{i}/{total}] {psd_path.name}")

        # 移动源文件
        dst_src = src_folder / psd_path.name
        if not dst_src.exists():
            shutil.move(str(psd_path), str(dst_src))

        # 转换 PNG
        if not png_path.exists():
            try:
                actual_src = src_folder / psd_path.name
                convert_psd_to_png(actual_src, png_path)
                size_kb = png_path.stat().st_size // 1024
                print(f"    ✅ PNG ({size_kb} KB)")
            except Exception as e:
                print(f"    ❌ 转换失败: {e}")
        else:
            print(f"    ⚠ PNG 已存在，跳过")


def main():
    import argparse

    # 修复 Windows 控制台编码
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="批量 PSD 转 PNG 工具，自动按款式归类",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("path", type=str, help="包含 PSD 文件的目录")
    parser.add_argument("--dry-run", action="store_true", help="仅预览归类结果，不执行转换")
    parser.add_argument("--output", type=str, default=None, help="输出根目录（默认在原目录下创建子文件夹）")
    args = parser.parse_args()

    src_dir = Path(args.path)
    if not src_dir.is_dir():
        print(f"❌ 目录不存在: {src_dir}")
        sys.exit(1)

    output_dir = Path(args.output) if args.output else src_dir

    # 扫描 PSD 文件
    psd_files = sorted(src_dir.glob("*.psd"))
    if not psd_files:
        print("❌ 未找到 PSD 文件")
        sys.exit(1)

    # 分组
    groups = group_psd_files(psd_files)

    # 显示归类结果
    print(f"📂 找到 {len(psd_files)} 个 PSD 文件，归为 {len(groups)} 个款式：\n")
    for base, files in groups.items():
        names = [f.name for f in files]
        print(f"  【{base}】→ {', '.join(names)}")
    print()

    if args.dry_run:
        print("🔍 预览模式，未执行任何操作")
        return

    # 执行转换
    for base, files in groups.items():
        print(f"📦 处理: {base}/")
        process_group(base, files, src_dir, output_dir, dry_run=False)
        print()

    print("🎉 全部完成！")


if __name__ == "__main__":
    main()