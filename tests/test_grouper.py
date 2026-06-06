"""psd2png 归类逻辑单元测试"""
import pytest
from psd2png import extract_base_name, group_psd_files


class TestExtractBaseName:
    """测试基础名提取"""

    def test_simple_name(self):
        assert extract_base_name("蛋糕2381-47.psd") == "蛋糕2381-47"

    def test_with_color_suffix(self):
        assert extract_base_name("豹纹68919-47 南美色.psd") == "豹纹68919-47"

    def test_with_parenthesized_color(self):
        assert extract_base_name("豹纹81912-47(非洲色).psd") == "豹纹81912-47"

    def test_with_note_suffix(self):
        assert extract_base_name("蛋糕71967-47单支庄按图纸.psd") == "蛋糕71967-47"

    def test_multiple_variants_same_base(self):
        """不同变体应提取出相同基础名"""
        assert extract_base_name("豹纹68919-47 南美色.psd") == extract_base_name("豹纹68919-47 浅色.psd")

    def test_plain_number(self):
        assert extract_base_name("豹纹22199-47.psd") == "豹纹22199-47"

    def test_no_psd_extension(self):
        """非 .psd 文件名也应正常工作"""
        assert extract_base_name("豹纹68919-47 南美色") == "豹纹68919-47"


class TestGroupPsdFiles:
    """测试文件分组"""

    def test_group_variants_together(self):
        from pathlib import Path
        files = [
            Path("豹纹68919-47 南美色.psd"),
            Path("豹纹68919-47 浅色.psd"),
            Path("蛋糕2381-47.psd"),
        ]
        groups = group_psd_files(files)
        assert len(groups) == 2
        assert len(groups["豹纹68919-47"]) == 2
        assert len(groups["蛋糕2381-47"]) == 1

    def test_empty_list(self):
        groups = group_psd_files([])
        assert groups == {}
