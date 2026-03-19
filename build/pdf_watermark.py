#!/usr/bin/env python3
"""
PDF加水印命令行工具
支持添加文字水印、自定义位置、透明度和批量处理
"""
import argparse
import os
import glob
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from io import BytesIO

# 注册中文字体
pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
CHINESE_FONT = 'STSong-Light'

def get_position_coordinates(page_width, page_height, text_width, text_height, position):
    """根据位置参数获取水印坐标"""
    margin = 50  # 边距
    
    if position == 'center':
        x = (page_width - text_width) / 2
        y = (page_height - text_height) / 2
    elif position == 'top-left':
        x = margin
        y = page_height - margin - text_height
    elif position == 'top-right':
        x = page_width - margin - text_width
        y = page_height - margin - text_height
    elif position == 'bottom-left':
        x = margin
        y = margin
    elif position == 'bottom-right':
        x = page_width - margin - text_width
        y = margin
    else:
        # 默认居中
        x = (page_width - text_width) / 2
        y = (page_height - text_height) / 2
    
    return x, y

def create_watermark(watermark_text, page_width, page_height, position, alpha):
    """创建水印PDF页面"""
    packet = BytesIO()
    can = canvas.Canvas(packet, pagesize=(page_width, page_height))
    
    # 设置字体和大小（使用支持中文的字体）
    font_size = min(page_width, page_height) / 10
    can.setFont(CHINESE_FONT, font_size)
    
    # 计算文字宽度和高度
    text_width = can.stringWidth(watermark_text, CHINESE_FONT, font_size)
    text_height = font_size * 1.2  # 行高
    
    # 获取位置坐标
    x, y = get_position_coordinates(page_width, page_height, text_width, text_height, position)
    
    # 设置水印颜色和透明度
    watermark_color = Color(0.5, 0.5, 0.5, alpha=alpha)
    can.setFillColor(watermark_color)
    
    # 绘制水印文字
    can.saveState()
    can.translate(x + text_width / 2, y + text_height / 2)
    can.rotate(45)  # 旋转45度
    can.drawCentredString(0, 0, watermark_text)
    can.restoreState()
    
    can.save()
    packet.seek(0)
    return PdfReader(packet)

def add_watermark_to_pdf(input_path, output_path, watermark_text, position, alpha):
    """为单个PDF文件添加水印"""
    try:
        # 读取源PDF
        with open(input_path, 'rb') as input_file:
            pdf_reader = PdfReader(input_file)
            pdf_writer = PdfWriter()
            
            # 为每一页添加水印
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                
                # 获取页面尺寸
                if '/MediaBox' in page:
                    media_box = page['/MediaBox']
                    page_width = float(media_box[2])
                    page_height = float(media_box[3])
                else:
                    page_width = 595  # A4宽度
                    page_height = 842  # A4高度
                
                # 创建水印
                watermark = create_watermark(watermark_text, page_width, page_height, position, alpha)
                
                # 合并水印和页面
                page.merge_page(watermark.pages[0])
                pdf_writer.add_page(page)
            
            # 写入输出文件
            with open(output_path, 'wb') as output_file:
                pdf_writer.write(output_file)
        
        print(f"成功添加水印: {output_path}")
        return True
    except Exception as e:
        print(f"处理文件 {input_path} 时出错: {str(e)}")
        return False

def get_output_path(input_path, output_dir=None):
    """生成输出文件路径"""
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        filename = os.path.basename(input_path)
        name, ext = os.path.splitext(filename)
        return os.path.join(output_dir, f"{name}_watermarked{ext}")
    else:
        name, ext = os.path.splitext(input_path)
        return f"{name}_watermarked{ext}"

def main():
    parser = argparse.ArgumentParser(description='PDF加水印命令行工具')
    
    # 必需参数
    parser.add_argument('-i', required=True, help='输入PDF文件路径（批量模式下支持通配符）')
    parser.add_argument('-t', required=True, help='水印文字内容')
    
    # 可选参数
    parser.add_argument('-o', help='输出PDF文件路径（可选，默认在原文件名后加_watermarked）')
    parser.add_argument('-p', default='center', 
                        choices=['center', 'top-left', 'top-right', 'bottom-left', 'bottom-right'],
                        help='水印位置（默认: center）')
    parser.add_argument('-a', type=float, default=0.5, 
                        help='透明度（0.0完全透明-1.0完全不透明，默认: 0.5）')
    parser.add_argument('-b', action='store_true', help='批量模式，支持通配符如 ./*.pdf')
    
    args = parser.parse_args()
    
    # 验证透明度参数
    if args.a < 0.0 or args.a > 1.0:
        print("错误: 透明度参数必须在0.0到1.0之间")
        return
    
    # 处理批量模式
    if args.b:
        # 使用glob匹配文件
        input_files = glob.glob(args.i)
        if not input_files:
            print(f"错误: 没有找到匹配 {args.i} 的文件")
            return
        
        print(f"找到 {len(input_files)} 个PDF文件")
        
        # 批量处理
        success_count = 0
        for input_file in input_files:
            if not input_file.lower().endswith('.pdf'):
                print(f"跳过非PDF文件: {input_file}")
                continue
            
            output_file = get_output_path(input_file)
            if add_watermark_to_pdf(input_file, output_file, args.t, args.p, args.a):
                success_count += 1
        
        print(f"\n批量处理完成: 成功 {success_count}/{len([f for f in input_files if f.lower().endswith('.pdf')])} 个文件")
    else:
        # 单个文件处理
        if not os.path.exists(args.i):
            print(f"错误: 文件 {args.i} 不存在")
            return
        
        if not args.i.lower().endswith('.pdf'):
            print("错误: 输入文件必须是PDF格式")
            return
        
        # 确定输出路径
        if args.o:
            output_file = args.o
        else:
            output_file = get_output_path(args.i)
        
        # 添加水印
        if add_watermark_to_pdf(args.i, output_file, args.t, args.p, args.a):
            print("处理完成!")
        else:
            print("处理失败!")

if __name__ == '__main__':
    main()
