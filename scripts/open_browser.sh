#!/bin/bash
# 腾讯云文档测试 - 快速打开浏览器脚本
# 使用方式: ./open_browser.sh [写写链接]

TOOL_URL="https://aladin.woa.com/CPEO/agent/document-integrity"

echo "🚀 正在打开腾讯云文档测试工具..."
echo "   工具地址: $TOOL_URL"

# 检测操作系统并打开浏览器
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    open "$TOOL_URL"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    xdg-open "$TOOL_URL" 2>/dev/null || sensible-browser "$TOOL_URL" 2>/dev/null || echo "❌ 无法打开浏览器，请手动访问: $TOOL_URL"
elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
    # Windows (Git Bash / Cygwin)
    start "$TOOL_URL"
else
    echo "❌ 不支持的操作系统: $OSTYPE"
    echo "   请手动访问: $TOOL_URL"
    exit 1
fi

echo "✅ 浏览器已打开"

# 如果提供了写写链接，显示操作指引
if [ -n "$1" ]; then
    echo ""
    echo "📋 操作指引:"
    echo "   1. 选择提示词「文档测试4.0」并点击「确认」"
    echo "   2. 选择模型: DeepSeek-V3.1"
    echo "   3. 在输入框中粘贴以下链接:"
    echo "      $1"
    
    # 如果有额外参数
    if [ -n "$2" ]; then
        echo "      $2"
    fi
    if [ -n "$3" ]; then
        echo "      $3"
    fi
    
    echo "   4. 点击发送按钮"
    echo "   5. 等待测试结果输出（约 1-5 分钟）"
fi
