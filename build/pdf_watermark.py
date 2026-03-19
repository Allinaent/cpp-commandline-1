#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import glob
import os
import sys
from io import BytesIO
from typing import List, Tuple

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def check_alpha(value):
    """验证透明度参数"""
    try:
        alpha = float(value)
        if alpha < 0.0 or alpha > 1.0:
            raise argparse.ArgumentTypeError(f"透明度必须在 0.0 到 1.0 之间，当前值: {alpha}")
        return alpha
    except ValueError:
        raise argparse.ArgumentTypeError(f"无效的透明度值: {value}")


def register_chinese_font():
    """注册中文字体支持"""
    font_paths = [
        '/System/Library/Fonts/PingFang.ttc',
        '/System/Library/Fonts/STHeiti Light.ttc',
        '/System/Library/Fonts/Hiragino Sans GB.ttc',
        '/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf',
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                return 'ChineseFont'
            except Exception:
                continue
    
    return 'Helvetica'


def create_watermark(
    text: str,
    position: str,
    opacity: float,
    page_width: float,
    page_height: float,
    font_name: str = 'Helvetica'
) -> BytesIO:
    """
    创建水印PDF页面
    
    Args:
        text: 水印文字
        position: 水印位置
        opacity: 透明度 (0.0-1.0)
        page_width: 页面宽度
        page_height: 页面高度
        font_name: 字体名称
    
    Returns:
        BytesIO: 包含水印的PDF流
    """
    packet = BytesIO()
    can = canvas.Canvas(packet, pagesize=(page_width, page_height))
    
    can.setFillColor(colors.grey, alpha=opacity)
    
    font_size = 60
    can.setFont(font_name, font_size)
    
    text_width = can.stringWidth(text, font_name, font_size)
    
    positions = {
        'center': (page_width / 2 - text_width / 2, page_height / 2),
        'top-left': (50, page_height - 100),
        'top-right': (page_width - text_width - 50, page_height - 100),
        'bottom-left': (50, 50),
        'bottom-right': (page_width - text_width - 50, 50),
    }
    
    x, y = positions.get(position, positions['center'])
    
    can.saveState()
    can.translate(x, y)
    can.rotate(45)
    can.drawString(0, 0, text)
    can.restoreState()
    
    can.save()
    packet.seek(0)
    return packet


def add_watermark_to_pdf(
    input_path: str,
    output_path: str,
    text: str,
    position: str = 'center',
    opacity: float = 0.5
) -> bool:
    """
    为PDF添加水印
    
    Args:
        input_path: 输入PDF路径
        output_path: 输出PDF路径
        text: 水印文字
        position: 水印位置
        opacity: 透明度
    
    Returns:
        bool: 是否成功
    """
    try:
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        font_name = register_chinese_font()
        
        for page_num in range(len(reader.pages)):
            page = reader.pages[page_num]
            
            page_width = float(page.mediabox.width)
            page_height = float(page.mediabox.height)
            
            watermark_packet = create_watermark(
                text, position, opacity, page_width, page_height, font_name
            )
            watermark_reader = PdfReader(watermark_packet)
            watermark_page = watermark_reader.pages[0]
            
            page.merge_page(watermark_page)
            writer.add_page(page)
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
        
        return True
    
    except Exception as e:
        print(f"错误: 处理文件 '{input_path}' 时出错: {str(e)}", file=sys.stderr)
        return False


def get_output_path(input_path: str, output_path: str = None) -> str:
    """
    获取输出文件路径
    
    Args:
        input_path: 输入文件路径
        output_path: 指定的输出路径
    
    Returns:
        str: 输出文件路径
    """
    if output_path:
        return output_path
    
    base, ext = os.path.splitext(input_path)
    return f"{base}_watermarked{ext}"


def process_files(
    input_pattern: str,
    output_path: str,
    text: str,
    position: str,
    opacity: float,
    batch_mode: bool
) -> Tuple[int, int]:
    """
    处理PDF文件
    
    Args:
        input_pattern: 输入文件模式
        output_path: 输出路径
        text: 水印文字
        position: 水印位置
        opacity: 透明度
        batch_mode: 是否批量模式
    
    Returns:
        Tuple[int, int]: (成功数量, 失败数量)
    """
    success_count = 0
    fail_count = 0
    
    if batch_mode:
        files = glob.glob(input_pattern)
        if not files:
            print(f"错误: 未找到匹配 '{input_pattern}' 的文件", file=sys.stderr)
            return 0, 0
        
        print(f"找到 {len(files)} 个文件待处理...")
        
        for input_file in files:
            if not input_file.lower().endswith('.pdf'):
                print(f"跳过非PDF文件: {input_file}")
                continue
            
            output_file = get_output_path(input_file)
            print(f"处理: {input_file} -> {output_file}")
            
            if add_watermark_to_pdf(input_file, output_file, text, position, opacity):
                success_count += 1
                print(f"✓ 成功: {input_file}")
            else:
                fail_count += 1
                print(f"✗ 失败: {input_file}")
    else:
        if not os.path.exists(input_pattern):
            print(f"错误: 文件 '{input_pattern}' 不存在", file=sys.stderr)
            return 0, 1
        
        output_file = get_output_path(input_pattern, output_path)
        print(f"处理: {input_pattern} -> {output_file}")
        
        if add_watermark_to_pdf(input_pattern, output_file, text, position, opacity):
            success_count += 1
            print(f"✓ 成功: {input_pattern}")
        else:
            fail_count += 1
            print(f"✗ 失败: {input_pattern}")
    
    return success_count, fail_count


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='PDF水印工具 - 为PDF文件添加文字水印',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用示例:
  # 单个文件，默认居中
  %(prog)s -i document.pdf -t "机密"
  
  # 指定位置和透明度
  %(prog)s -i report.pdf -t "内部资料" -p bottom-right -a 0.3
  
  # 批量处理
  %(prog)s -b -i "./*.pdf" -t "草稿" -p top-left
        '''
    )
    
    parser.add_argument(
        '-i', '--input',
        required=True,
        help='输入PDF文件路径（批量模式下支持通配符）'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='输出PDF文件路径（可选，默认在原文件名后加_watermarked）'
    )
    
    parser.add_argument(
        '-t', '--text',
        required=True,
        help='水印文字内容'
    )
    
    parser.add_argument(
        '-p', '--position',
        choices=['center', 'top-left', 'top-right', 'bottom-left', 'bottom-right'],
        default='center',
        help='水印位置（默认: center）'
    )
    
    parser.add_argument(
        '-a', '--alpha',
        type=check_alpha,
        default=0.5,
        help='透明度（0.0完全透明-1.0完全不透明，默认: 0.5）'
    )
    
    parser.add_argument(
        '-b', '--batch',
        action='store_true',
        help='批量模式，支持通配符如 ./*.pdf'
    )
    
    args = parser.parse_args()
    
    if args.output and args.batch:
        print("警告: 批量模式下输出路径参数将被忽略", file=sys.stderr)
    
    success, fail = process_files(
        args.input,
        args.output,
        args.text,
        args.position,
        args.alpha,
        args.batch
    )
    
    print(f"\n处理完成: 成功 {success} 个，失败 {fail} 个")
    
    if fail > 0:
        sys.exit(1)


if __name__ == '__main__':
    main()
