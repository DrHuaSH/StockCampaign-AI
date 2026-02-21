"""
股票战役周期AI分析系统 - 主程序入口
"""

import sys
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from utils.config_manager import get_config_manager
from utils.log_manager import setup_logging
from utils.exception_handler import install_exception_handler


def main():
    """主函数"""
    print("\n" + "="*60)
    print("股票战役周期AI分析系统 v1.0.0")
    print("Campaign Cycle Analyzer")
    print("="*60 + "\n")
    
    try:
        # 加载配置
        print("正在加载配置...")
        config = get_config_manager('config/config.yaml')
        print(f"✓ 配置加载成功")
        
        # 设置日志
        print("正在初始化日志系统...")
        log_config = config.get_all().get('logging', {})
        setup_logging(
            log_file=log_config.get('file_path', './logs/app.log'),
            log_level=config.get('system.log_level', 'INFO'),
            max_days=log_config.get('max_days', 30)
        )
        print(f"✓ 日志系统初始化成功")
        
        # 安装异常处理器
        install_exception_handler()
        print(f"✓ 异常处理器已安装")
        
        print("\n系统初始化完成！")
        print("\n提示: 请安装所有依赖包后启动Web界面")
        print("命令: pip install -r requirements.txt")
        print("\n" + "="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ 系统初始化失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
