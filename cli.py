import sys
import io
import argparse
import json
import yaml
from pathlib import Path
from core.tree_generator import TreeGenerator
from core.performance_settings import PerformanceSettings

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def get_data(path, args):
    fm = {"all": 0, "dir": 1, "file": 2}
    ft = fm[args.filter_type]

    ext_wl = None
    if args.ext_whitelist:
        ext_wl = [e.strip().lower() for e in args.ext_whitelist.split(",") if e.strip()]

    extra_ig = None
    if args.extra_ignore:
        extra_ig = [p.strip() for p in args.extra_ignore.split(",")]

    ps = PerformanceSettings()
    if args.max_depth is not None:
        ps.set_max_depth(args.max_depth)
    if args.limit_files is not None:
        ps.set_max_file_count(args.limit_files)

    return TreeGenerator.generate(
        path,
        filter_type=ft,
        ext_whitelist=ext_wl,
        skip_binary=args.no_binary,
        use_gitignore=not args.no_gitignore,
        extra_ignore_patterns=extra_ig,
        performance_settings=ps
    )


def main():
    p = argparse.ArgumentParser(description="DirExporter CLI")
    p.add_argument("path", help="目录路径")
    p.add_argument("-o", "--output", default="tree.txt", help="输出文件")
    p.add_argument("--format", choices=["txt", "md", "html", "json", "yaml"], default="txt")
    p.add_argument("--no-binary", action="store_true", help="跳过二进制")
    p.add_argument("--no-gitignore", action="store_true", help="不用.gitignore")
    p.add_argument("--filter-type", choices=["all", "dir", "file"], default="all")
    p.add_argument("--ext-whitelist", help="扩展名白名单，逗号分隔")
    p.add_argument("--extra-ignore", help="额外忽略规则，逗号分隔")
    p.add_argument("--max-depth", type=int, default=None)
    p.add_argument("--limit-files", type=int, default=None)

    args = p.parse_args()

    target = Path(args.path).resolve()
    if not target.is_dir():
        print(f"错误：{args.path} 不是目录", file=sys.stderr)
        sys.exit(1)

    try:
        print(f"扫描: {target}")
        tree, stats = get_data(str(target), args)
        print(f"完成: {stats.total_files} 个文件, {stats.total_dirs} 个目录")

        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)

        with open(out, 'w', encoding='utf-8') as f:
            if args.format == "md":
                f.write(f"# {target.name}\n\n")
                f.write("## 统计\n\n")
                f.write(f"- 目录: {stats.total_dirs}\n")
                f.write(f"- 文件: {stats.total_files}\n")
                f.write(f"- 代码行: {stats.total_code_lines}\n")
                f.write(f"- 大小: {stats.total_size / (1024*1024):.2f} MB\n")
                f.write("- 语言:\n")
                for ext, cnt in sorted(stats.language_counts.items()):
                    lines = stats.language_lines.get(ext, 0)
                    f.write(f"  - `{ext}`: {cnt} 个, {lines} 行\n")
                f.write("\n## 目录树\n\n```\n")
                f.write(tree)
                f.write("\n```\n")
            elif args.format == "html":
                f.write(f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>{target.name}</title>
<style>body{{font-family:monospace;padding:20px;}}pre{{background:#f5f5f5;padding:12px;}}</style>
</head><body>
<h1>{target.name}</h1>
<h3>统计</h3><ul>
<li>目录: {stats.total_dirs}</li>
<li>文件: {stats.total_files}</li>
<li>代码行: {stats.total_code_lines}</li>
<li>大小: {stats.total_size/(1024*1024):.2f} MB</li>
</ul>
<pre>{tree}</pre>
</body></html>""")
            elif args.format == "json":
                json.dump({"root": str(target), "statistics": stats.to_dict(), "tree": tree}, f, indent=2, ensure_ascii=False)
            elif args.format == "yaml":
                yaml.dump({"root": str(target), "statistics": stats.to_dict(), "tree": tree}, f, allow_unicode=True, sort_keys=False)
            else:
                f.write(tree)

        print(f"保存: {out.absolute()}")

    except KeyboardInterrupt:
        print("\n中断", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"失败: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()