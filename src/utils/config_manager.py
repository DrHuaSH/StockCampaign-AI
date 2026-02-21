"""
配置管理器模块

负责加载、验证和管理系统配置。
"""

import os
import yaml
import logging
from typing import Any, Dict, Optional
from pathlib import Path


logger = logging.getLogger(__name__)


class ConfigManager:
    """配置管理器类"""
    
    DEFAULT_CONFIG = {
        'system': {
            'version': '1.0.0',
            'debug': False,
            'log_level': 'INFO'
        },
        'task_classifier': {
            'threshold': 0.7,
            'weights': {
                'data_completeness': 0.25,
                'historical_experience': 0.20,
                'signal_consistency': 0.20,
                'model_capability': 0.20,
                'task_complexity': 0.15
            }
        },
        'hmm': {
            'n_states': 4,
            'n_iter': 200,
            'covariance_type': 'full',
            'min_campaign_duration': 20
        },
        'cache': {
            'expire_days': 7,
            'max_memory_gb': 12
        },
        'similarity': {
            'top_k': 10,
            'min_similarity': 0.6
        },
        'ollama': {
            'host': 'localhost',
            'port': 11434,
            'model': 'qwen3:8b',
            'timeout': 10
        },
        'database': {
            'sqlite_path': './data/stock_campaign.db',
            'chromadb_path': './data/chromadb',
            'parquet_path': './data/parquet'
        },
        'logging': {
            'file_path': './logs/app.log',
            'max_days': 30,
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
        'performance': {
            'max_workers': 4,
            'batch_size': 20
        },
        'bridge': {
            'default_mode': 'manual',
            'api_call_limit': {
                'daily_max_calls': 100,
                'monthly_max_tokens': 1000000
            }
        }
    }
    
    REQUIRED_FIELDS = [
        'system.version',
        'task_classifier.threshold',
        'hmm.n_states',
        'ollama.host',
        'database.sqlite_path'
    ]
    
    def __init__(self, config_path: str = 'config/config.yaml'):
        """
        初始化配置管理器
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}
        self._load_config()
    
    def _load_config(self) -> None:
        """从配置文件加载配置"""
        if not self.config_path.exists():
            logger.warning(f"配置文件不存在: {self.config_path}，使用默认配置")
            self._create_default_config()
            self.config = self.DEFAULT_CONFIG.copy()
        else:
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = yaml.safe_load(f)
                logger.info(f"成功加载配置文件: {self.config_path}")
            except Exception as e:
                logger.error(f"加载配置文件失败: {e}，使用默认配置")
                self.config = self.DEFAULT_CONFIG.copy()
        
        # 验证配置
        self._validate_config()
    
    def _create_default_config(self) -> None:
        """创建默认配置文件"""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.DEFAULT_CONFIG, f, default_flow_style=False, allow_unicode=True)
            logger.info(f"已创建默认配置文件: {self.config_path}")
        except Exception as e:
            logger.error(f"创建默认配置文件失败: {e}")
    
    def _validate_config(self) -> None:
        """验证配置完整性和有效性"""
        # 检查必填字段
        for field_path in self.REQUIRED_FIELDS:
            if not self._get_nested_value(field_path):
                logger.warning(f"缺少必填配置项: {field_path}，使用默认值")
                self._set_default_value(field_path)
        
        # 验证数据类型
        self._validate_types()
        
        logger.info("配置验证完成")
    
    def _get_nested_value(self, field_path: str) -> Optional[Any]:
        """获取嵌套字段的值"""
        keys = field_path.split('.')
        value = self.config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return None
        return value
    
    def _set_default_value(self, field_path: str) -> None:
        """设置默认值"""
        keys = field_path.split('.')
        default_value = self.DEFAULT_CONFIG
        config_value = self.config
        
        # 获取默认值
        for key in keys:
            if isinstance(default_value, dict) and key in default_value:
                default_value = default_value[key]
            else:
                return
        
        # 设置到配置中
        for i, key in enumerate(keys[:-1]):
            if key not in config_value:
                config_value[key] = {}
            config_value = config_value[key]
        
        config_value[keys[-1]] = default_value
    
    def _validate_types(self) -> None:
        """验证配置项的数据类型"""
        # 验证阈值范围
        threshold = self.get('task_classifier.threshold')
        if not isinstance(threshold, (int, float)) or not 0 <= threshold <= 1:
            logger.warning(f"task_classifier.threshold 值无效: {threshold}，使用默认值 0.7")
            self.config['task_classifier']['threshold'] = 0.7
        
        # 验证HMM状态数
        n_states = self.get('hmm.n_states')
        if not isinstance(n_states, int) or n_states < 2:
            logger.warning(f"hmm.n_states 值无效: {n_states}，使用默认值 4")
            self.config['hmm']['n_states'] = 4
        
        # 验证缓存过期天数
        expire_days = self.get('cache.expire_days')
        if not isinstance(expire_days, int) or expire_days < 1:
            logger.warning(f"cache.expire_days 值无效: {expire_days}，使用默认值 7")
            self.config['cache']['expire_days'] = 7
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key: 配置键（支持点号分隔的嵌套键，如 'system.version'）
            default: 默认值
        
        Returns:
            配置值
        """
        value = self._get_nested_value(key)
        return value if value is not None else default
    
    def set(self, key: str, value: Any) -> None:
        """
        设置配置值（运行时）
        
        Args:
            key: 配置键
            value: 配置值
        """
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        logger.debug(f"配置已更新: {key} = {value}")
    
    def reload(self) -> None:
        """重新加载配置文件（热更新）"""
        logger.info("重新加载配置文件...")
        self._load_config()
    
    def save(self) -> None:
        """保存当前配置到文件"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
            logger.info(f"配置已保存到: {self.config_path}")
        except Exception as e:
            logger.error(f"保存配置文件失败: {e}")
    
    def get_all(self) -> Dict[str, Any]:
        """获取所有配置"""
        return self.config.copy()
    
    def __repr__(self) -> str:
        return f"ConfigManager(config_path='{self.config_path}')"


# 全局配置管理器实例
_config_manager: Optional[ConfigManager] = None


def get_config_manager(config_path: str = 'config/config.yaml') -> ConfigManager:
    """
    获取全局配置管理器实例（单例模式）
    
    Args:
        config_path: 配置文件路径
    
    Returns:
        ConfigManager实例
    """
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager(config_path)
    return _config_manager
