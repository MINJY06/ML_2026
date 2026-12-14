"""DOCX -> PDF 변환 (COM 방식)"""
import win32com.client
import os
import sys
import time

src = r'D:\deep_learning\기말고사\DPP4_스크리닝_보고서.docx'
dst = r'D:\deep_learning\기말고사\DPP4_스크리닝_보고서.pdf'

# 기존 Word 프로세스 정리
try:
    import subprocess
    subprocess.run(['taskkill', '/F', '/IM', 'WINWORD.EXE'], 
                   capture_output=True, timeout=3)
    time.sleep(2)
except:
    pass

word = None
doc = None
try:
    word = win32com.client.Dispatch('Word.Application')
    word.Visible = 0
    word.DisplayAlerts = 0
    word.Activate()
    
    doc = word.Documents.Open(
        os.path.abspath(src),
        ConfirmConversions=0,
        ReadOnly=0
    )
    
    # PDF 저장 (wdFormatPDF = 17)
    doc.SaveAs(os.path.abspath(dst), 17)
    
    doc.Close()
    print(f'PDF 생성 완료: {os.path.getsize(dst):,} bytes', file=sys.stderr)
except Exception as e:
    print(f'오류: {e}', file=sys.stderr)
finally:
    try:
        if doc: doc.Close()
        if word: word.Quit()
    except:
        pass
