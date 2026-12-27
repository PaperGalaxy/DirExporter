import unittest
import tempfile
import os
import platform
from pathlib import Path
from core.tree_generator import TreeGenerator


class TestTreeGenerator(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "dir1").mkdir()
        (self.root / "dir2").mkdir()
        (self.root / "file1.txt").write_text("hello\nworld\n")
        (self.root / "file2.py").write_text("print('hello')\n")
        (self.root / "binary.bin").write_bytes(b'\x00\x01\x02')
        (self.root / ".hidden").write_text("hidden")
        (self.root / "dir1" / "subfile.md").write_text("# Title\n\ncontent")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_generate_basic(self):
        tree_text, stats = TreeGenerator.generate(str(self.root), skip_binary=False)
        self.assertIn("file1.txt", tree_text)
        self.assertIn("file2.py", tree_text)
        self.assertIn("binary.bin", tree_text)
        self.assertNotIn(".hidden", tree_text)
        self.assertEqual(stats.total_files, 3)
        self.assertEqual(stats.total_dirs, 2)
        self.assertEqual(stats.total_code_lines, 3)

    def test_skip_binary(self):
        tree_text, stats = TreeGenerator.generate(str(self.root), skip_binary=True)
        self.assertNotIn("binary.bin", tree_text)
        self.assertEqual(stats.total_files, 2)

    def test_filter_type_dirs_only(self):
        tree_text, stats = TreeGenerator.generate(str(self.root), filter_type=1)
        self.assertIn("dir1", tree_text)
        self.assertIn("dir2", tree_text)
        self.assertNotIn("file1.txt", tree_text)
        self.assertEqual(stats.total_files, 0)

    def test_ext_whitelist(self):
        tree_text, stats = TreeGenerator.generate(str(self.root), ext_whitelist=['.txt'])
        self.assertIn("file1.txt", tree_text)
        self.assertNotIn("file2.py", tree_text)
        self.assertEqual(stats.total_files, 1)

    def test_gitignore(self):
        (self.root / ".gitignore").write_text("dir2/\nfile1.txt\n")
        tree_text, stats = TreeGenerator.generate(str(self.root), use_gitignore=True)
        self.assertNotIn("dir2", tree_text)
        self.assertNotIn("file1.txt", tree_text)
        self.assertIn("file2.py", tree_text)

    def test_iterative_no_recursion_error(self):
        if platform.system() == "Windows":
            self.skipTest("Windows 路径长度限制导致无法创建超深目录")
        deep = self.root
        max_depth = 100
        for i in range(max_depth):
            deep = deep / f"level{i}"
            deep.mkdir()
        tree_text, stats = TreeGenerator.generate(str(self.root), filter_type=1)
        self.assertIn(f"level{max_depth-1}", tree_text)


if __name__ == "__main__":
    unittest.main()