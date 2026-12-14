"""DOCX → PDF 변환 (fpdf2 기반, 텍스트+테이블 중심)"""
from docx import Document
from fpdf import FPDF
import os
import sys

class DocxPDF(FPDF):
    def __init__(self):
        super().__init__('P', 'mm', 'A4')
        self.add_font('Malgun', '', r'C:\Windows\Fonts\malgun.ttf')
        self.add_font('Malgun', 'B', r'C:\Windows\Fonts\malgunbd.ttf')
        self.add_font('Malgun', 'I', r'C:\Windows\Fonts\malgunsl.ttf')
        self.set_auto_page_break(True, 20)
        
    def header(self):
        pass
    
    def footer(self):
        self.set_y(-15)
        self.set_font('Malgun', 'I', 8)
        self.set_text_color(128,128,128)
        self.cell(0, 10, str(self.page_no()), align='C')

    def add_docx_heading(self, text, level):
        sizes = {1: 15, 2: 12.5, 3: 11}
        bold_levels = {1: 'B', 2: 'B', 3: 'B'}
        size = sizes.get(level, 11)
        style = bold_levels.get(level, 'B')
        self.set_font('Malgun', style, size)
        self.set_text_color(0, 0, 0)
        if level == 1:
            self.ln(4)
            self.set_fill_color(245, 245, 245)
            self.cell(0, size * 0.6, text, fill=True)
            self.ln(size * 0.6 + 2)
        else:
            self.ln(2)
            self.multi_cell(0, size * 0.5, text)
            self.ln(1.5)
        self.set_text_color(0, 0, 0)

    def add_docx_paragraph(self, text):
        self.set_font('Malgun', '', 10.5)
        self.set_text_color(0, 0, 0)
        text = text.strip()
        if not text:
            self.ln(1.5)
            return
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def add_docx_bullet(self, text):
        self.set_font('Malgun', '', 10.5)
        self.set_text_color(0, 0, 0)
        x0 = self.l_margin
        self.set_x(x0)
        self.cell(6, 5.5, '•')
        self.set_x(x0 + 6)
        self.multi_cell(self.w - self.r_margin - x0 - 6, 5.5, text.strip())
        self.ln(0.5)

    def add_docx_table(self, headers, rows):
        usable_w = self.w - self.l_margin - self.r_margin
        col_w = usable_w / len(headers)
        
        # 헤더
        self.set_font('Malgun', 'B', 8.5)
        self.set_fill_color(31, 78, 121)
        self.set_text_color(255, 255, 255)
        self.set_draw_color(31, 78, 121)
        for i, h in enumerate(headers):
            self.cell(col_w, 7, str(h), border=1, fill=True, align='C')
        self.ln()
        
        # 데이터
        self.set_font('Malgun', '', 8.5)
        self.set_text_color(0, 0, 0)
        self.set_draw_color(180, 180, 180)
        
        for ri, row in enumerate(rows):
            if ri % 2 == 0:
                self.set_fill_color(235, 241, 249)
            else:
                self.set_fill_color(255, 255, 255)
            
            # 셀별 줄 수 계산
            max_lines = 1
            cell_lines = []
            for cell_text in row:
                lines = self.multi_cell(col_w - 1.5, 4.5, str(cell_text), dry_run=True, output='LINES')
                cell_lines.append(lines)
                max_lines = max(max_lines, len(lines))
            
            row_h = max(7, max_lines * 4.5 + 2)
            
            # 페이지 넘김 확인
            if self.get_y() + row_h > self.h - self.b_margin:
                self.add_page()
                # 헤더 재출력
                self.set_font('Malgun', 'B', 8.5)
                self.set_fill_color(31, 78, 121)
                self.set_text_color(255, 255, 255)
                for i, h in enumerate(headers):
                    self.cell(col_w, 7, str(h), border=1, fill=True, align='C')
                self.ln()
                self.set_font('Malgun', '', 8.5)
                self.set_text_color(0, 0, 0)
                if ri % 2 == 0:
                    self.set_fill_color(235, 241, 249)
                else:
                    self.set_fill_color(255, 255, 255)
            
            y_start = self.get_y()
            x_start = self.get_x()
            
            # 셀 출력
            for ci, cell_text in enumerate(row):
                self.set_xy(x_start + ci * col_w, y_start)
                self.multi_cell(col_w, 4.5, str(cell_text), border='LR', fill=True, align='C')
            
            # 행 마무리
            self.set_y(y_start + row_h)
            self.set_x(x_start)
            for i in range(len(headers)):
                self.cell(col_w, 0, '', border='T')
            self.ln()
        self.ln(3)


def convert(docx_path, pdf_path):
    doc = Document(docx_path)
    pdf = DocxPDF()
    pdf.set_left_margin(18)
    pdf.set_right_margin(18)
    pdf.set_top_margin(15)
    pdf.add_page()
    
    for para in doc.paragraphs:
        style = para.style.name if para.style else ''
        text = para.text.strip()
        
        if not text:
            pdf.ln(1)
            continue
        
        # 제목
        if style.startswith('Heading'):
            level = int(style.replace('Heading ', '')) if 'Heading ' in style else 1
            pdf.add_docx_heading(text, level)
        # 불릿
        elif 'List Bullet' in style:
            pdf.add_docx_bullet(text)
        # 번호
        elif 'List Number' in style:
            pdf.add_docx_bullet(text)
        else:
            pdf.add_docx_paragraph(text)
    
    # 테이블
    for table in doc.tables:
        headers = []
        rows = []
        for i, row in enumerate(table.rows):
            cells = [cell.text.strip() for cell in row.cells]
            if i == 0:
                headers = cells
            else:
                rows.append(cells)
        if headers and rows:
            pdf.add_docx_table(headers, rows)
    
    pdf.output(pdf_path)
    return pdf_path


if __name__ == '__main__':
    src = r'D:\deep_learning\기말고사\DPP4_스크리닝_보고서.docx'
    dst = r'D:\deep_learning\기말고사\DPP4_스크리닝_보고서.pdf'
    convert(src, dst)
    print(f'완료: {os.path.getsize(dst):,} bytes, {os.path.getsize(dst)//1024} KB')
