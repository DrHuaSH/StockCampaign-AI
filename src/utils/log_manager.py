"""
日志管理器

负责配置和管理系统日志。
"""

import logging
import sys
from pathlib import Path
from logging.handlers import TimedRotatingFileHandler
from typing import Optional


class LogManager:
    """日志管理器类"""
    
    def __init__(
        self,
        log_file: str = './logs/app.log',
        log_level: str = 'INFO',
        max_days: int = 30,
        log_format: Optional[str] = None
    ):
        """
        初始化日志管理器
        
        Args:
            log_file: 日志文件路径
            log_level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            max_days: 日志保留天数
            log_format: 日志格式
        """
        self.log_file = Path(log_file)
        self.log_level = getattr(logging, log_level.upper(), logging.INFO)
        self.max_days = max_days
        
        # 默认日志格式
        if log_format is None:
            log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        self.log_format = log_format
        
        # 确保日志目录存在
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # 配置日志
        self._setup_logging()
    
    def _setup_logging(self) -> None:
        """配置日志系统"""
        # 获取根日志记录器
        root_logger = logging.getLogger()
        root_logger.setLevel(self.log_level)
        
        # 清除现有的处理器
        root_logger.handlers.clear()
        
        # 创建格式化器
        formatter = logging.Formatter(self.log_format)
        
        # 文件处理器（按日期滚动）
        file_handler = TimedRotatingFileHandler(
            filename=str(self.log_file),
            when='midnight',
            interval=1,
            backupCount=self.max_days,
            encoding='utf-8'
        )
        file_handler.setLevel(self.log_level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
        
        # 控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.log_level)
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
        
        logging.info(f"日志系统初始化成功: {self.log_file}")
    
    def set_level(self, level: str) -> None:
        """
        设置日志级别
        
        Args:
            level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        new_level = getattr(logging, level.upper(), logging.INFO)
        root_logger = logging.getLogger()
        root_logger.setLevel(new_level)
        
        for handler in root_logger.handlers:
            handler.setLevel(new_level)
        
        logging.info(f"日志级别已更新: {level}")
    
    def get_logger(self, name: str) -> logging.Logger:
        """
        获取指定名称的日志记录器
        
        Args:
            name: 日志记录器名称
        
        Returns:
            Logger对象
        """
        return logging.getLogger(name)


# 全局日志管理器实例
_log_manager: Optional[LogManager] = None


def setup_logging(
    log_file: str = './logs/app.log',
    log_level: str = 'INFO',
    max_days: int = 30,
    log_format: Optional[str] = None
) -> LogManager:
    """
    设置全局日志系统
    
    Args:
        log_file: 日志文件路径
        log_level: 日志级别
        max_days: 日志保留天数
        log_format: 日志格式
    
    Returns:
        LogManager实例
    """
    global _log_manager
    if _log_manager is None:
        _log_manager = LogManager(log_file, log_level, max_days, log_format)
    return _log_manager


def get_logger(name: str) -> logging.Logger:
    """
    获取日志记录器（便捷函数）
    
    Args:
        name: 日志记录器名称
    
    Returns:
        Logger对象
    """
    if _log_manager is None:
        setup_logging()
    return logging.getLogger(name)
