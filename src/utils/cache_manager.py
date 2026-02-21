"""
缓存管理器
实现特征计算缓存、内存管理和性能优化
"""

import hashlib
import pickle
import psutil
import os
from functools import lru_cache
from typing import Any, Optional, Dict
from datetime import datetime, timedelta
import numpy as np

from src.utils.log_manager import LogManager

logger = LogManager().get_logger(__name__)


class CacheManager:
    """缓存管理器 - LRU缓存策略"""
    
    def __init__(
        self,
        max_memory_gb: float = 12.0,
        cache_ttl_hours: int = 24
    ):
        """
        初始化缓存管理器
        
        Args:
            max_memory_gb: 最大内存使用（GB）
            cache_ttl_hours: 缓存过期时间（小时）
        """
        self.max_memory_bytes = max_memory_gb * 1024 * 1024 * 1024
        self.cache_ttl = timedelta(hours=cache_ttl_hours)
        
        # 缓存存储
        self._cache: Dict[str, Dict[str, Any]] = {}
        
        # 统计信息
        self._stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'total_requests': 0
        }
        
        logger.info(
            f"CacheManager initialized: max_memory={max_memory_gb}GB, "
            f"ttl={cache_ttl_hours}h"
        )
    
    def _generate_key(self, *args, **kwargs) -> str:
        """
        生成缓存键
        
        Args:
            *args: 位置参数
            **kwargs: 关键字参数
        
        Returns:
            缓存键（MD5哈希）
        """
        # 将参数转换为字符串
        key_str = str(args) + str(sorted(kwargs.items()))
        
        # 生成MD5哈希
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """
        获取缓存值
        
        Args:
            key: 缓存键
        
        Returns:
            缓存值，如果不存在或已过期返回None
        """
        self._stats['total_requests'] += 1
        
        if key not in self._cache:
            self._stats['misses'] += 1
            return None
        
        cache_entry = self._cache[key]
        
        # 检查是否过期
        if datetime.now() > cache_entry.get('expiry_time', datetime.now() + self.cache_ttl):
            del self._cache[key]
            self._stats['misses'] += 1
            self._stats['evictions'] += 1
            logger.debug(f"Cache expired: {key}")
            return None
        
        # 更新访问时间
        cache_entry['last_access'] = datetime.now()
        cache_entry['access_count'] += 1
        
        self._stats['hits'] += 1
        logger.debug(f"Cache hit: {key}")
        
        return cache_entry['value']
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """
        设置缓存值
        
        Args:
            key: 缓存键
            value: 缓存值
            ttl: 过期时间（秒），可选
        """
        # 检查内存使用
        self._check_memory_usage()
        
        # 计算过期时间
        if ttl is not None:
            expiry_time = datetime.now() + timedelta(seconds=ttl)
        else:
            expiry_time = datetime.now() + self.cache_ttl
        
        # 存储缓存
        self._cache[key] = {
            'value': value,
            'timestamp': datetime.now(),
            'last_access': datetime.now(),
            'access_count': 0,
            'size': self._estimate_size(value),
            'expiry_time': expiry_time
        }
        
        logger.debug(f"Cache set: {key}")
    
    def delete(self, key: str) -> bool:
        """
        删除缓存
        
        Args:
            key: 缓存键
        
        Returns:
            是否删除成功
        """
        if key in self._cache:
            del self._cache[key]
            logger.debug(f"Cache deleted: {key}")
            return True
        return False
    
    def clear(self):
        """清空所有缓存"""
        self._cache.clear()
        self._stats['evictions'] += len(self._cache)
        logger.info("Cache cleared")
    
    def _estimate_size(self, obj: Any) -> int:
        """
        估算对象大小
        
        Args:
            obj: 对象
        
        Returns:
            估算大小（字节）
        """
        try:
            if isinstance(obj, np.ndarray):
                return obj.nbytes
            else:
                return len(pickle.dumps(obj))
        except:
            return 0
    
    def _check_memory_usage(self):
        """检查内存使用，必要时清理缓存"""
        # 获取当前进程内存使用
        process = psutil.Process()
        memory_info = process.memory_info()
        current_memory = memory_info.rss  # 实际物理内存使用
        
        # 只有当内存使用超过限制的120%时才清理(给一些缓冲)
        if current_memory > self.max_memory_bytes * 1.2:
            logger.warning(
                f"Memory usage exceeded: {current_memory / (1024**3):.2f}GB / "
                f"{self.max_memory_bytes / (1024**3):.2f}GB"
            )
            self._evict_lru()
    
    def _evict_lru(self):
        """驱逐最少使用的缓存项"""
        if not self._cache:
            return
        
        # 按最后访问时间排序
        sorted_items = sorted(
            self._cache.items(),
            key=lambda x: x[1]['last_access']
        )
        
        # 删除最旧的20%
        evict_count = max(1, len(sorted_items) // 5)
        
        for i in range(evict_count):
            key = sorted_items[i][0]
            del self._cache[key]
            self._stats['evictions'] += 1
        
        logger.info(f"Evicted {evict_count} cache entries (LRU)")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计信息
        
        Returns:
            统计信息字典
        """
        total_size = sum(entry['size'] for entry in self._cache.values())
        hit_rate = (
            self._stats['hits'] / self._stats['total_requests']
            if self._stats['total_requests'] > 0
            else 0
        )
        
        # 获取系统内存信息
        process = psutil.Process()
        memory_info = process.memory_info()
        
        return {
            'cache_entries': len(self._cache),
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'hits': self._stats['hits'],
            'misses': self._stats['misses'],
            'evictions': self._stats['evictions'],
            'total_requests': self._stats['total_requests'],
            'hit_rate': round(hit_rate * 100, 2),
            'memory_usage_mb': round(memory_info.rss / (1024 * 1024), 2),
            'memory_limit_mb': round(self.max_memory_bytes / (1024 * 1024), 2)
        }
    
    def cache_feature_matrix(
        self,
        stock_code: str,
        start_date: str,
        end_date: str
    ):
        """
        特征矩阵缓存装饰器
        
        Args:
            stock_code: 股票代码
            start_date: 开始日期
            end_date: 结束日期
        """
        def decorator(func):
            def wrapper(*args, **kwargs):
                # 生成缓存键
                cache_key = self._generate_key(
                    func.__name__,
                    stock_code,
                    start_date,
                    end_date
                )
                
                # 尝试从缓存获取
                cached_value = self.get(cache_key)
                if cached_value is not None:
                    logger.debug(f"Feature matrix cache hit: {stock_code}")
                    return cached_value
                
                # 计算特征矩阵
                result = func(*args, **kwargs)
                
                # 存入缓存
                self.set(cache_key, result)
                logger.debug(f"Feature matrix cached: {stock_code}")
                
                return result
            
            return wrapper
        return decorator
    
    def has_key(self, key: str) -> bool:
        """
        检查键是否存在
        
        Args:
            key: 缓存键
        
        Returns:
            键是否存在
        """
        return key in self._cache
    
    def get_memory_usage(self) -> int:
        """
        获取当前内存使用量（字节）
        
        Returns:
            内存使用量（字节）
        """
        try:
            process = psutil.Process()
            memory_info = process.memory_info()
            return memory_info.rss
        except Exception as e:
            logger.error(f"Error getting memory usage: {str(e)}")
            return 0
    
    def cleanup_expired(self) -> int:
        """
        清理过期的缓存条目
        
        Returns:
            清理的条目数量
        """
        try:
            now = datetime.now()
            expired_keys = []
            
            for key, entry in self._cache.items():
                expiry_time = entry.get('expiry_time', entry['timestamp'] + self.cache_ttl)
                if now > expiry_time:
                    expired_keys.append(key)
            
            for key in expired_keys:
                del self._cache[key]
                self._stats['evictions'] += 1
            
            if expired_keys:
                logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
            
            return len(expired_keys)
            
        except Exception as e:
            logger.error(f"Error cleaning up expired entries: {str(e)}")
            return 0
    
    def save(self, path: str) -> bool:
        """
        保存缓存到磁盘
        
        Args:
            path: 保存路径
        
        Returns:
            是否保存成功
        """
        try:
            import pickle
            
            with open(path, 'wb') as f:
                pickle.dump(self._cache, f)
            
            logger.info(f"Cache saved to {path}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving cache: {str(e)}")
            return False
    
    def load(self, path: str) -> bool:
        """
        从磁盘加载缓存
        
        Args:
            path: 加载路径
        
        Returns:
            是否加载成功
        """
        try:
            import pickle
            
            if not os.path.exists(path):
                logger.warning(f"Cache file not found: {path}")
                return False
            
            with open(path, 'rb') as f:
                self._cache = pickle.load(f)
            
            logger.info(f"Cache loaded from {path}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading cache: {str(e)}")
            return False
    
    def warm(self, data_dict: Dict[str, Any]) -> bool:
        """
        预热缓存
        
        Args:
            data_dict: 要预热的数据字典
        
        Returns:
            是否预热成功
        """
        try:
            for key, value in data_dict.items():
                self.set(key, value)
            
            logger.info(f"Cache warmed with {len(data_dict)} entries")
            return True
            
        except Exception as e:
            logger.error(f"Error warming cache: {str(e)}")
            return False


# 全局缓存实例
_global_cache = None


def get_cache_manager() -> CacheManager:
    """获取全局缓存管理器实例"""
    global _global_cache
    if _global_cache is None:
        _global_cache = CacheManager()
    return _global_cache


# LRU缓存装饰器（用于简单函数）
def cached_function(maxsize=128):
    """
    LRU缓存装饰器
    
    Args:
        maxsize: 最大缓存数量
    """
    return lru_cache(maxsize=maxsize)
