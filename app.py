"""
股票战役周期AI分析系统 - 启动脚本
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.web.gradio_app import main

if __name__ == '__main__':
    print("=" * 60)
    print("股票战役周期AI分析系统")
    print("=" * 60)
    print("\n正在启动Web界面...")
    print("启动后请访问: http://localhost:7860\n")
    
    main()
