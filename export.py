"""
导出模块 - 支持Word格式导出
"""
import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from datetime import datetime

class ExportManager:
    @staticmethod
    def export_to_word(book_name, chapters, characters=None, outlines=None, save_path=None):
        """
        导出作品到Word文档
        :param book_name: 作品名
        :param chapters: 章节列表 [(标题, 内容), ...]
        :param characters: 人物列表（可选）
        :param outlines: 大纲列表（可选）
        :param save_path: 保存路径（None则自动生成）
        :return: 保存的文件路径
        """
        # 创建文档
        doc = Document()
        
        # 设置页面边距
        sections = doc.sections
        for section in sections:
            section.top_margin = Inches(1)
            section.bottom_margin = Inches(1)
            section.left_margin = Inches(1.2)
            section.right_margin = Inches(1.2)
        
        # ========== 封面 ==========
        title = doc.add_heading(book_name, 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 添加日期
        doc.add_paragraph()
        date_para = doc.add_paragraph(f"导出时间：{datetime.now().strftime('%Y年%m月%d日 %H:%M')}")
        date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        doc.add_page_break()
        
        # ========== 目录 ==========
        doc.add_heading('目录', level=1)
        for i, (chapter_title, _) in enumerate(chapters, 1):
            doc.add_paragraph(f"第{i}章  {chapter_title}", style='List Number')
        
        doc.add_page_break()
        
        # ========== 人物设定（如果有）==========
        if characters:
            doc.add_heading('人物设定', level=1)
            for char in characters:
                doc.add_heading(char['name'], level=2)
                if char.get('role'):
                    doc.add_paragraph(f"角色定位：{char['role']}")
                if char.get('age'):
                    doc.add_paragraph(f"年龄：{char['age']}")
                if char.get('gender'):
                    doc.add_paragraph(f"性别：{char['gender']}")
                if char.get('personality'):
                    doc.add_paragraph(f"性格：{char['personality']}")
                if char.get('appearance'):
                    doc.add_paragraph(f"外貌：{char['appearance']}")
                if char.get('background'):
                    doc.add_paragraph(f"背景：{char['background']}")
                if char.get('relationships'):
                    doc.add_paragraph(f"关系：{char['relationships']}")
                if char.get('notes'):
                    doc.add_paragraph(f"备注：{char['notes']}")
                doc.add_paragraph()
            doc.add_page_break()
        
        # ========== 大纲（如果有）==========
        if outlines:
            doc.add_heading('故事大纲', level=1)
            for outline in outlines:
                doc.add_heading(outline['title'], level=2)
                doc.add_paragraph(outline['content'])
                doc.add_paragraph()
            doc.add_page_break()
        
        # ========== 正文 ==========
        doc.add_heading('正文', level=1)
        
        for i, (chapter_title, chapter_content) in enumerate(chapters, 1):
            # 章节标题
            doc.add_heading(f'第{i}章  {chapter_title}', level=2)
            
            # 章节内容（保持原有段落格式）
            paragraphs = chapter_content.split('\n')
            for para in paragraphs:
                if para.strip():
                    p = doc.add_paragraph(para)
                    p.paragraph_format.first_line_indent = Pt(28)  # 首行缩进
                    p.paragraph_format.space_after = Pt(0)
            
            # 章节之间的分隔
            doc.add_page_break()
        
        # 保存文件
        if not save_path:
            save_path = f"{book_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        
        doc.save(save_path)
        return save_path
    
    @staticmethod
    def export_to_txt(book_name, chapters, save_path=None):
        """导出为TXT文件（简单格式）"""
        if not save_path:
            save_path = f"{book_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        with open(save_path, 'w', encoding='utf-8') as f:
            f.write(f"【{book_name}】\n")
            f.write(f"导出时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n\n")
            
            for i, (title, content) in enumerate(chapters, 1):
                f.write(f"第{i}章 {title}\n")
                f.write("-" * 30 + "\n")
                f.write(content)
                f.write("\n\n" + "=" * 50 + "\n\n")
        
        return save_path