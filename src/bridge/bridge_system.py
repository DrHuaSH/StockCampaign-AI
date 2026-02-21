"""
桥接系统核心类
管理手动和自动桥接模式
"""

import uuid
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from src.data.database_manager import DatabaseManager
from .bridge_types import (
    BridgeMode, BridgeRequest, BridgeResponse,
    QueryType, BridgeSource
)
from .prompt_generator import BridgePromptGenerator
from .response_parser import BridgeResponseParser

logger = logging.getLogger(__name__)


class BridgeSystem:
    """桥接系统"""
    
    def __init__(
        self,
        db_manager: DatabaseManager,
        default_mode: BridgeMode = BridgeMode.MANUAL
    ):
        """
        初始化桥接系统
        
        Args:
            db_manager: 数据库管理器
            default_mode: 默认桥接模式
        """
        self.db_manager = db_manager
        self.current_mode = default_mode
        
        # 初始化组件
        self.prompt_generator = BridgePromptGenerator()
        self.response_parser = BridgeResponseParser()
        
        # 请求缓存
        self.pending_requests: Dict[str, BridgeRequest] = {}
        
        logger.info(f"BridgeSystem initialized with mode: {default_mode.value}")
    
    def set_mode(self, mode: BridgeMode):
        """设置桥接模式"""
        self.current_mode = mode
        logger.info(f"Bridge mode changed to: {mode.value}")
    
    def get_mode(self) -> BridgeMode:
        """获取当前桥接模式"""
        return self.current_mode
    
    def create_request(
        self,
        task_type: str,
        stock_code: str,
        stock_name: str,
        query_type: QueryType,
        context: Dict[str, Any],
        local_preprocessing: Dict[str, Any]
    ) -> BridgeRequest:
        """
        创建桥接请求
        
        Args:
            task_type: 任务类型
            stock_code: 股票代码
            stock_name: 股票名称
            query_type: 查询类型
            context: 上下文数据
            local_preprocessing: 本地预处理结果
        
        Returns:
            桥接请求对象
        """
        request_id = str(uuid.uuid4())
        
        request = BridgeRequest(
            request_id=request_id,
            task_type=task_type,
            stock_code=stock_code,
            stock_name=stock_name,
            query_type=query_type,
            context=context,
            local_preprocessing=local_preprocessing,
            mode=self.current_mode
        )
        
        # 缓存请求
        self.pending_requests[request_id] = request
        
        logger.info(f"Created bridge request: {request_id} for {stock_code}")
        
        return request
    
    def manual_bridge(self, request: BridgeRequest) -> Dict[str, Any]:
        """
        手动桥接模式
        
        Args:
            request: 桥接请求
        
        Returns:
            包含to_ai_text的字典
        """
        try:
            # 生成提示词
            to_ai_text = self.prompt_generator.generate(
                query_type=request.query_type,
                stock_code=request.stock_code,
                stock_name=request.stock_name,
                context=request.context,
                local_preprocessing=request.local_preprocessing
            )
            
            logger.info(f"Generated manual bridge prompt for {request.request_id}")
            
            return {
                'success': True,
                'request_id': request.request_id,
                'to_ai_text': to_ai_text,
                'instructions': self._get_manual_instructions()
            }
            
        except Exception as e:
            logger.error(f"Error in manual_bridge: {e}")
            return {
                'success': False,
                'error_message': str(e)
            }
    
    def process_manual_response(
        self,
        request_id: str,
        from_ai_text: str,
        source_hint: Optional[str] = None
    ) -> BridgeResponse:
        """
        处理手动桥接响应
        
        Args:
            request_id: 请求ID
            from_ai_text: AI响应文本
            source_hint: 来源提示
        
        Returns:
            桥接响应对象
        """
        try:
            # 获取请求
            request = self.pending_requests.get(request_id)
            if not request:
                logger.error(f"Request not found: {request_id}")
                return BridgeResponse(
                    request_id=request_id,
                    success=False,
                    raw_response=from_ai_text,
                    error_message="请求不存在"
                )
            
            # 解析响应
            parse_result = self.response_parser.parse(
                raw_response=from_ai_text,
                query_type=request.query_type.value,
                source_hint=source_hint
            )
            
            # 创建响应对象
            response = BridgeResponse(
                request_id=request_id,
                success=parse_result['success'],
                raw_response=from_ai_text,
                parsed_data=parse_result['parsed_data'],
                source=parse_result['source'],
                parse_method=parse_result['parse_method'],
                confidence=parse_result['confidence'],
                quality_score=parse_result['quality_score'],
                alerts=parse_result['alerts']
            )
            
            # 移除已处理的请求
            if response.success:
                del self.pending_requests[request_id]
            
            logger.info(
                f"Processed manual response for {request_id}: "
                f"success={response.success}, confidence={response.confidence:.2f}"
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing manual response: {e}")
            return BridgeResponse(
                request_id=request_id,
                success=False,
                raw_response=from_ai_text,
                error_message=str(e)
            )
    
    def get_pending_requests(self) -> Dict[str, BridgeRequest]:
        """获取待处理请求"""
        return self.pending_requests.copy()
    
    def clear_pending_requests(self):
        """清空待处理请求"""
        count = len(self.pending_requests)
        self.pending_requests.clear()
        logger.info(f"Cleared {count} pending requests")
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            'current_mode': self.current_mode.value,
            'pending_requests': len(self.pending_requests),
            'total_requests': 0,  # TODO: 从数据库获取
            'success_rate': 0.0   # TODO: 从数据库计算
        }
    
    def _get_manual_instructions(self) -> str:
        """获取手动桥接使用说明"""
        return """
【使用说明】
1. 复制上方"TO AI"文本框中的内容
2. 打开以下任一AI服务：
   - Kimi (https://kimi.moonshot.cn) - 推荐
   - 通义千问 (https://tongyi.aliyun.com)
   - DeepSeek (https://chat.deepseek.com)
3. 将复制的内容粘贴到AI对话框
4. 等待AI响应
5. 将AI的完整回答复制到下方"FROM AI"文本框
6. 点击"解析响应"按钮

【注意事项】
- 请复制AI的完整回答，包括所有数据和来源标注
- 如果AI回答包含代码块（```json），请一并复制
- 系统会自动检测AI来源并解析数据
"""
