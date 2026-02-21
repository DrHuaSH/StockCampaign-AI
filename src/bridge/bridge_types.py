"""
桥接系统类型定义
定义桥接模式、请求、响应等数据结构
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime


class BridgeMode(Enum):
    """桥接模式"""
    MANUAL = "manual"  # 手动桥接模式
    AUTO = "auto"      # 自动桥接模式


class BridgeSource(Enum):
    """桥接来源（AI提供商）"""
    KIMI = "kimi"
    TONGYI = "tongyi"
    DEEPSEEK = "deepseek"
    CLAUDE = "claude"
    CHATGPT = "chatgpt"
    UNKNOWN = "unknown"


class QueryType(Enum):
    """查询类型"""
    REALTIME_QUOTE = "realtime_quote"        # 实时行情
    FUND_FLOW = "fund_flow"                  # 资金流向
    CHIP_STRUCTURE = "chip_structure"        # 筹码结构
    FINANCIAL_QUICK = "financial_quick"      # 快速财务
    COMPREHENSIVE = "comprehensive"          # 综合判断


@dataclass
class BridgeRequest:
    """桥接请求"""
    request_id: str
    task_type: str
    stock_code: str
    stock_name: str
    query_type: QueryType
    context: Dict[str, Any]
    local_preprocessing: Dict[str, Any]
    created_at: datetime = field(default_factory=datetime.now)
    mode: BridgeMode = BridgeMode.MANUAL
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'request_id': self.request_id,
            'task_type': self.task_type,
            'stock_code': self.stock_code,
            'stock_name': self.stock_name,
            'query_type': self.query_type.value,
            'context': self.context,
            'local_preprocessing': self.local_preprocessing,
            'created_at': self.created_at.isoformat(),
            'mode': self.mode.value
        }


@dataclass
class BridgeResponse:
    """桥接响应"""
    request_id: str
    success: bool
    raw_response: str
    parsed_data: Optional[Dict[str, Any]] = None
    source: BridgeSource = BridgeSource.UNKNOWN
    parse_method: Optional[str] = None
    confidence: float = 0.0
    quality_score: float = 0.0
    alerts: List[str] = field(default_factory=list)
    error_message: Optional[str] = None
    completed_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'request_id': self.request_id,
            'success': self.success,
            'raw_response': self.raw_response,
            'parsed_data': self.parsed_data,
            'source': self.source.value,
            'parse_method': self.parse_method,
            'confidence': self.confidence,
            'quality_score': self.quality_score,
            'alerts': self.alerts,
            'error_message': self.error_message,
            'completed_at': self.completed_at.isoformat()
        }


@dataclass
class APIConfig:
    """API配置"""
    provider: str
    api_key: str
    api_endpoint: str
    model_name: str
    max_tokens: int = 2000
    temperature: float = 0.7
    timeout: int = 30
    daily_limit: Optional[int] = None
    monthly_limit: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'provider': self.provider,
            'api_key': self.api_key,  # 注意：实际存储时应加密
            'api_endpoint': self.api_endpoint,
            'model_name': self.model_name,
            'max_tokens': self.max_tokens,
            'temperature': self.temperature,
            'timeout': self.timeout,
            'daily_limit': self.daily_limit,
            'monthly_limit': self.monthly_limit
        }
