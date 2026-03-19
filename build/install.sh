#!/bin/bash
# PDF加水印工具安装脚本

# 获取当前目录
CURRENT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

# 创建虚拟环境（如果不存在）
if [ ! -d "$CURRENT_DIR/venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv "$CURRENT_DIR/venv"
fi

# 激活虚拟环境并安装依赖
echo "安装依赖..."
source "$CURRENT_DIR/venv/bin/activate"
pip install -q PyPDF2 reportlab

# 创建可执行脚本
echo "创建命令行工具..."
cat > "$CURRENT_DIR/pdf-watermark" << EOF
#!/bin/bash
source "$CURRENT_DIR/venv/bin/activate"
python "$CURRENT_DIR/pdf_watermark.py" "\$@"
EOF

chmod +x "$CURRENT_DIR/pdf-watermark"

# 建议添加到PATH
echo ""
echo "安装完成!"
echo "工具路径: $CURRENT_DIR/pdf-watermark"
echo ""
echo "建议将以下内容添加到 ~/.bashrc 或 ~/.zshrc 中:"
echo "export PATH=\$PATH:$CURRENT_DIR"
echo ""
echo "然后可以直接使用: pdf-watermark --help"
