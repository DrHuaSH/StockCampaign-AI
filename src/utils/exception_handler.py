"""
全局异常处理器

负责捕获和处理未捕获的异常。
"""

import sys
import logging
import traceback
from typing import Optional, Callable


logger = logging.getLogger(__name__)


class ExceptionHandler:
    """全局异常处理器类"""
    
    def __init__(self):
        """初始化异常处理器"""
        self.original_excepthook = sys.excepthook
        self.custom_handler: Optional[Callable] = None
    
    def install(self) -> None:
        """安装全局异常处理器"""
        sys.excepthook = self._handle_exception
        logger.info("全局异常处理器已安装")
    
    def uninstall(self) -> None:
        """卸载全局异常处理器"""
        sys.excepthook = self.original_excepthook
        logger.info("全局异常处理器已卸载")
    
    def _handle_exception(self, exc_type, exc_value, exc_traceback):
        """
        处理未捕获的异常
        
        Args:
            exc_type: 异常类型
            exc_value: 异常值
            exc_traceback: 异常追踪
        """
        # 忽略KeyboardInterrupt
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        
        # 记录完整的堆栈跟踪
        logger.error(
            "未捕获的异常",
            exc_info=(exc_type, exc_value, exc_traceback)
        )
        
        # 生成用户友好的错误消息
        user_message = self._generate_user_message(exc_type, exc_value)
        print(f"\n❌ 错误: {user_message}\n", file=sys.stderr)
        
        # 调用自定义处理器（如果有）
        if self.custom_handler:
            try:
                self.custom_handler(exc_type, exc_value, exc_traceback)
            except Exception as e:
                logger.error(f"自定义异常处理器失败: {e}")
    
    def _generate_user_message(self, exc_type, exc_value) -> str:
        """
        生成用户友好的错误消息
        
        Args:
            exc_type: 异常类型
            exc_value: 异常值
        
        Returns:
            用户友好的错误消息
        """
        error_messages = {
            FileNotFoundError: "文件未找到",
            PermissionError: "权限不足",
            ConnectionError: "网络连接失败",
            TimeoutError: "操作超时",
            ValueError: "数据格式错误",
            KeyError: "配置项缺失",
            ImportError: "模块导入失败",
            MemoryError: "内存不足"
        }
        
        base_message = error_messages.get(exc_type, "系统错误")
        detail = str(exc_value) if exc_value else "未知错误"
        
        return f"{base_message}: {detail}"
    
    def set_custom_handler(self, handler: Callable) -> None:
        """
        设置自定义异常处理器
        
        Args:
            handler: 自定义处理函数
        """
        self.custom_handler = handler
        logger.info("自定义异常处理器已设置")


# 全局异常处理器实例
_exception_handler: Optional[ExceptionHandler] = None


def install_exception_handler() -> ExceptionHandler:
    """
    安装全局异常处理器
    
    Returns:
        ExceptionHandler实例
    """
    global _exception_handler
    if _exception_handler is None:
        _exception_handler = ExceptionHandler()
        _exception_handler.install()
    return _exception_handler


def get_exception_handler() -> Optional[ExceptionHandler]:
    """
    获取全局异常处理器实例
    
    Returns:
        ExceptionHandler实例或None
    """
    return _exception_handler
