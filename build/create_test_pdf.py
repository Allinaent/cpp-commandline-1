#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def create_test_pdf(output_path):
    """创建测试PDF文件"""
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    c.setFont("Helvetica", 20)
    c.drawString(100, height - 100, "This is a test PDF document.")
    c.drawString(100, height - 130, "Page 1")
    
    c.showPage()
    
    c.setFont("Helvetica", 20)
    c.drawString(100, height - 100, "This is page 2 of the test document.")
    c.drawString(100, height - 130, "Page 2")
    
    c.save()
    print(f"测试PDF文件已创建: {output_path}")


if __name__ == '__main__':
    create_test_pdf("test_document.pdf")
