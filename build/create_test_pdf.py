#!/usr/bin/env python3
"""创建测试用的PDF文件"""
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

# 注册中文字体
pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
CHINESE_FONT = 'STSong-Light'

def create_test_pdf(filename, content):
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4
    
    # 设置字体（支持中文）
    c.setFont(CHINESE_FONT, 12)
    
    # 写入内容
    y_position = height - 50
    for line in content:
        c.drawString(50, y_position, line)
        y_position -= 20
    
    c.save()
    print(f"测试PDF已创建: {filename}")

if __name__ == '__main__':
    # 创建第一个测试PDF
    content1 = [
        "测试文档 1",
        "",
        "这是一个用于测试PDF加水印工具的文档。",
        "",
        "第一页内容：",
        "1. 项目介绍",
        "2. 功能说明",
        "3. 使用方法",
    ]
    create_test_pdf("test_document1.pdf", content1)
    
    # 创建第二个测试PDF
    content2 = [
        "测试文档 2",
        "",
        "这是第二个测试文档，用于验证批量处理功能。",
        "",
        "文档内容：",
        "- 批量处理测试",
        "- 水印位置测试",
        "- 透明度测试",
    ]
    create_test_pdf("test_document2.pdf", content2)
