from pathlib import Path
from PySide6.QtWidgets import QTreeWidget, QTreeWidgetItem
from PySide6.QtCore import Qt
from core.statistics import TreeStatistics


class HTMLExporter:
    @staticmethod
    def export(tree_text: str, stats: TreeStatistics, output_path: str, root_path: str):
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>目录结构 - {Path(root_path).name}</title>
    <style>
        body {{
            font-family: 'Segoe UI', 'SF Pro Text', monospace;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: auto;
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        .stats {{
            background-color: #eef;
            padding: 12px;
            border-radius: 6px;
            margin-bottom: 20px;
        }}
        pre {{
            background-color: #f8f8f8;
            padding: 12px;
            border-radius: 6px;
            overflow-x: auto;
            font-size: 13px;
        }}
    </style>
</head>
<body>
<div class="container">
    <h1>📁 目录结构: {Path(root_path).name}</h1>
    <div class="stats">
        <strong>📊 统计信息</strong><br>
        总目录数: {stats.total_dirs}<br>
        总文件数: {stats.total_files}<br>
        总代码行数: {stats.total_code_lines}<br>
        语言构成:<br>
        <ul>
        {''.join(f'<li>{ext}: {cnt} 个文件, {stats.language_lines.get(ext, 0)} 行代码</li>' for ext, cnt in sorted(stats.language_counts.items()))}
        </ul>
    </div>
    <pre>{tree_text}</pre>
</div>
</body>
</html>"""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)

    @staticmethod
    def export_from_tree_widget(widget: QTreeWidget, stats: TreeStatistics, output_path: str, root_path: str):
        lines = []

        def collect(item, prefix):
            name = item.text(0)
            parent = item.parent()
            is_root = (parent is None or parent == widget.invisibleRootItem())

            if is_root:
                lines.append(prefix + name + "/")
            else:
                lines.append(prefix + name)

            child_count = item.childCount()
            for i in range(child_count):
                child = item.child(i)
                if i == child_count - 1:
                    child_prefix = prefix + "    "
                else:
                    child_prefix = prefix + "│   "
                collect(child, child_prefix)

        root = widget.invisibleRootItem()
        for i in range(root.childCount()):
            collect(root.child(i), "")

        tree_text = "\n".join(lines)

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>目录结构 - {Path(root_path).name}</title>
    <style>
        body {{
            font-family: 'Segoe UI', 'SF Pro Text', monospace;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: auto;
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        .stats {{
            background-color: #eef;
            padding: 12px;
            border-radius: 6px;
            margin-bottom: 20px;
        }}
        pre {{
            background-color: #f8f8f8;
            padding: 12px;
            border-radius: 6px;
            overflow-x: auto;
            font-size: 13px;
        }}
    </style>
</head>
<body>
<div class="container">
    <h1>📁 目录结构: {Path(root_path).name}</h1>
    <div class="stats">
        <strong>📊 统计信息</strong><br>
        总目录数: {stats.total_dirs}<br>
        总文件数: {stats.total_files}<br>
        总代码行数: {stats.total_code_lines}<br>
        语言构成:<br>
        <ul>
        {''.join(f'<li>{ext}: {cnt} 个文件, {stats.language_lines.get(ext, 0)} 行代码</li>' for ext, cnt in sorted(stats.language_counts.items()))}
        </ul>
    </div>
    <pre>{tree_text}</pre>
</div>
</body>
</html>"""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)