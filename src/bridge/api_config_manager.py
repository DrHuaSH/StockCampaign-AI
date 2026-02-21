"""
API配置管理器
支持多提供商API配置的加密存储和管理
"""

import json
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from cryptography.fernet import Fernet
import base64
import hashlib

from src.utils.log_manager import LogManager
from src.utils.database_manager import DatabaseManager

logger = LogManager().get_logger(__name__)


@dataclass
class APIConfig:
    """API配置数据模型"""
    
    provider: str  # 'openai', 'azure', 'deepseek', 'qwen', 'kimi'
    api_key: str
    api_endpoint: str
    model_name: str
    max_tokens: int = 2000
    temperature: float = 0.7
    timeout: int = 30
    daily_limit: Optional[int] = None
    monthly_limit: Optional[int] = None
    
    def to_dict(self, encrypt_key: bool = False) -> Dict[str, Any]:
        """
        转换为字典
        
        Args:
            encrypt_key: 是否加密API密钥
        
        Returns:
            配置字典
        """
        return {
            'provider': self.provider,
            'api_key': '***' if encrypt_key else self.api_key,
            'api_endpoint': self.api_endpoint,
            'model_name': self.model_name,
            'max_tokens': self.max_tokens,
            'temperature': self.temperature,
            'timeout': self.timeout,
            'daily_limit': self.daily_limit,
            'monthly_limit': self.monthly_limit
        }


class APIConfigManager:
    """API配置管理器"""
    
    # 支持的提供商
    SUPPORTED_PROVIDERS = {
        'openai': {
            'name': 'OpenAI',
            'default_endpoint': 'https://api.openai.com/v1',
            'default_model': 'gpt-4'
        },
        'azure': {
            'name': 'Azure OpenAI',
            'default_endpoint': 'https://YOUR_RESOURCE.openai.azure.com',
            'default_model': 'gpt-4'
        },
        'deepseek': {
            'name': 'DeepSeek',
            'default_endpoint': 'https://api.deepseek.com/v1',
            'default_model': 'deepseek-chat'
        },
        'qwen': {
            'name': '通义千问',
            'default_endpoint': 'https://dashscope.aliyuncs.com/api/v1',
            'default_model': 'qwen-max'
        },
        'kimi': {
            'name': 'Kimi',
            'default_endpoint': 'https://api.moonshot.cn/v1',
            'default_model': 'moonshot-v1-8k'
        }
    }
    
    def __init__(
        self,
        db_manager: DatabaseManager,
        encryption_key: Optional[str] = None
    ):
        """
        初始化API配置管理器
        
        Args:
            db_manager: 数据库管理器
            encryption_key: 加密密钥（如果不提供，将自动生成）
        """
        self.db_manager = db_manager
        
        # 初始化加密器
        if encryption_key:
            # 使用提供的密钥
            key = self._derive_key(encryption_key)
        else:
            # 从数据库加载或生成新密钥
            key = self._load_or_generate_key()
        
        self.cipher = Fernet(key)
        
        # 初始化数据库表
        self._init_database()
        
        logger.info("APIConfigManager initialized")
    
    def _derive_key(self, password: str) -> bytes:
        """
        从密码派生加密密钥
        
        Args:
            password: 密码字符串
        
        Returns:
            32字节密钥
        """
        # 使用SHA256生成32字节密钥
        key = hashlib.sha256(password.encode()).digest()
        # Fernet需要base64编码的32字节密钥
        return base64.urlsafe_b64encode(key)
    
    def _load_or_generate_key(self) -> bytes:
        """
        从数据库加载或生成新的加密密钥
        
        Returns:
            加密密钥
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            # 尝试加载现有密钥
            cursor.execute("""
                SELECT value FROM bridge_config
                WHERE key = 'encryption_key'
            """)
            
            row = cursor.fetchone()
            
            if row:
                # 使用现有密钥
                return row[0].encode()
            else:
                # 生成新密钥
                key = Fernet.generate_key()
                
                # 保存到数据库
                cursor.execute("""
                    INSERT INTO bridge_config (key, value)
                    VALUES ('encryption_key', ?)
                """, (key.decode(),))
                
                conn.commit()
                
                logger.info("Generated new encryption key")
                return key
                
        except Exception as e:
            logger.error(f"Error loading/generating encryption key: {str(e)}")
            # 如果出错，生成临时密钥（不保存）
            return Fernet.generate_key()
    
    def _init_database(self):
        """初始化数据库表"""
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            # API配置表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS api_configs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    provider TEXT UNIQUE NOT NULL,
                    api_key_encrypted TEXT NOT NULL,
                    api_endpoint TEXT NOT NULL,
                    model_name TEXT NOT NULL,
                    max_tokens INTEGER DEFAULT 2000,
                    temperature REAL DEFAULT 0.7,
                    timeout INTEGER DEFAULT 30,
                    daily_limit INTEGER,
                    monthly_limit INTEGER,
                    is_active INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # API使用统计表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS api_usage_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    provider TEXT NOT NULL,
                    date TEXT NOT NULL,
                    call_count INTEGER DEFAULT 0,
                    success_count INTEGER DEFAULT 0,
                    total_tokens INTEGER DEFAULT 0,
                    total_cost REAL DEFAULT 0.0,
                    avg_response_time REAL DEFAULT 0.0,
                    UNIQUE(provider, date)
                )
            """)
            
            conn.commit()
            logger.info("API config database tables initialized")
            
        except Exception as e:
            logger.error(f"Error initializing API config database: {str(e)}")
            raise
    
    def _encrypt_api_key(self, api_key: str) -> str:
        """
        加密API密钥
        
        Args:
            api_key: 原始API密钥
        
        Returns:
            加密后的密钥
        """
        try:
            encrypted = self.cipher.encrypt(api_key.encode())
            return encrypted.decode()
        except Exception as e:
            logger.error(f"Error encrypting API key: {str(e)}")
            raise
    
    def _decrypt_api_key(self, encrypted_key: str) -> str:
        """
        解密API密钥
        
        Args:
            encrypted_key: 加密的API密钥
        
        Returns:
            原始API密钥
        """
        try:
            decrypted = self.cipher.decrypt(encrypted_key.encode())
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Error decrypting API key: {str(e)}")
            raise
    
    def save_config(self, config: APIConfig) -> bool:
        """
        保存API配置
        
        Args:
            config: API配置对象
        
        Returns:
            是否保存成功
        """
        try:
            # 加密API密钥
            encrypted_key = self._encrypt_api_key(config.api_key)
            
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO api_configs 
                (provider, api_key_encrypted, api_endpoint, model_name, 
                 max_tokens, temperature, timeout, daily_limit, monthly_limit, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (
                config.provider,
                encrypted_key,
                config.api_endpoint,
                config.model_name,
                config.max_tokens,
                config.temperature,
                config.timeout,
                config.daily_limit,
                config.monthly_limit
            ))
            
            conn.commit()
            
            logger.info(f"API config saved for provider: {config.provider}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving API config: {str(e)}")
            return False
    
    def get_config(self, provider: str) -> Optional[APIConfig]:
        """
        获取API配置
        
        Args:
            provider: 提供商名称
        
        Returns:
            API配置对象，如果不存在返回None
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT provider, api_key_encrypted, api_endpoint, model_name,
                       max_tokens, temperature, timeout, daily_limit, monthly_limit
                FROM api_configs
                WHERE provider = ? AND is_active = 1
            """, (provider,))
            
            row = cursor.fetchone()
            
            if not row:
                return None
            
            # 解密API密钥
            decrypted_key = self._decrypt_api_key(row[1])
            
            return APIConfig(
                provider=row[0],
                api_key=decrypted_key,
                api_endpoint=row[2],
                model_name=row[3],
                max_tokens=row[4],
                temperature=row[5],
                timeout=row[6],
                daily_limit=row[7],
                monthly_limit=row[8]
            )
            
        except Exception as e:
            logger.error(f"Error getting API config: {str(e)}")
            return None
    
    def list_configs(self) -> List[Dict[str, Any]]:
        """
        列出所有API配置（不包含密钥）
        
        Returns:
            配置列表
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT provider, api_endpoint, model_name, is_active
                FROM api_configs
                ORDER BY provider
            """)
            
            rows = cursor.fetchall()
            
            configs = []
            for row in rows:
                configs.append({
                    'provider': row[0],
                    'api_endpoint': row[1],
                    'model_name': row[2],
                    'is_active': bool(row[3])
                })
            
            return configs
            
        except Exception as e:
            logger.error(f"Error listing API configs: {str(e)}")
            return []
    
    def delete_config(self, provider: str) -> bool:
        """
        删除API配置
        
        Args:
            provider: 提供商名称
        
        Returns:
            是否删除成功
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                DELETE FROM api_configs
                WHERE provider = ?
            """, (provider,))
            
            conn.commit()
            
            logger.info(f"API config deleted for provider: {provider}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting API config: {str(e)}")
            return False
    
    def test_connection(self, provider: str) -> Dict[str, Any]:
        """
        测试API连接
        
        Args:
            provider: 提供商名称
        
        Returns:
            测试结果字典
        """
        try:
            config = self.get_config(provider)
            
            if not config:
                return {
                    'success': False,
                    'error': f'No config found for provider: {provider}'
                }
            
            # 这里将在任务11.4中实现实际的API调用测试
            # 现在只是返回配置验证结果
            return {
                'success': True,
                'message': 'Config loaded successfully (API call test not implemented yet)',
                'provider': config.provider,
                'endpoint': config.api_endpoint,
                'model': config.model_name
            }
            
        except Exception as e:
            logger.error(f"Error testing connection: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_supported_providers(self) -> Dict[str, Dict[str, str]]:
        """
        获取支持的提供商列表
        
        Returns:
            提供商信息字典
        """
        return self.SUPPORTED_PROVIDERS
