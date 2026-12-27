from pathlib import Path
import platform
import logging
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


class PDFExporter:
    @staticmethod
    def export(tree_text: str, stats, output_path: str, root_path: str):
        font_name = "Helvetica"
        font_path = None

        if platform.system() == "Darwin":
            candidate_paths = [
                "/System/Library/Fonts/Arial Unicode.ttf",
                "/System/Library/Fonts/PingFang.ttc",
                "/System/Library/Fonts/STHeiti Light.ttc"
            ]
        elif platform.system() == "Windows":
            candidate_paths = [
                "C:/Windows/Fonts/msyh.ttc",
                "C:/Windows/Fonts/simhei.ttf",
                "C:/Windows/Fonts/arial.ttf"
            ]
        else:
            candidate_paths = [
                "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
            ]

        for path in candidate_paths:
            if Path(path).exists():
                font_path = path
                break

        if font_path:
            try:
                pdfmetrics.registerFont(TTFont('CustomMultilingual', font_path))
                font_name = 'CustomMultilingual'
            except Exception as e:
                logging.warning(f"加载字体失败: {e}")

        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(name='ChineseBody', fontName=font_name, fontSize=10, leading=14))
        styles.add(ParagraphStyle(name='ChineseHeading', fontName=font_name, fontSize=16, leading=20, spaceAfter=12))

        doc = SimpleDocTemplate(output_path, pagesize=letter,
                                leftMargin=0.5*inch, rightMargin=0.5*inch,
                                topMargin=0.5*inch, bottomMargin=0.5*inch)
        story = []

        title = Paragraph(f"目录结构: {Path(root_path).name}", styles['ChineseHeading'])
        story.append(title)
        story.append(Spacer(1, 0.2*inch))

        stats_text = f"""
        <b>统计信息</b><br/>
        总目录数: {stats.total_dirs}<br/>
        总文件数: {stats.total_files}<br/>
        总代码行数: {stats.total_code_lines}<br/>
        总大小: {stats.total_size / (1024*1024):.2f} MB<br/>
        语言构成:<br/>
        """
        for ext, count in sorted(stats.language_counts.items()):
            lines = stats.language_lines.get(ext, 0)
            stats_text += f"&nbsp;&nbsp;- {ext}: {count} 个文件, {lines} 行<br/>"
        stats_para = Paragraph(stats_text, styles['ChineseBody'])
        story.append(stats_para)
        story.append(Spacer(1, 0.2*inch))

        tree_para = Preformatted(tree_text, styles['ChineseBody'])
        story.append(tree_para)

        doc.build(story)