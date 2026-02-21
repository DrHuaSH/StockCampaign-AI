"""
桥接响应解析器
自动检测来源并解析AI响应
"""

import re
import json
import logging
from typing import Dict, Any, Optional, Tuple, List

from .bridge_types import BridgeSource

logger = logging.getLogger(__name__)


class BridgeResponseParser:
    """桥接响应解析器"""
    
    def __init__(self):
        """初始化解析器"""
        self.source_signatures = {
            BridgeSource.KIMI: ['Kimi', '月之暗面', 'Moonshot', '来源：'],
            BridgeSource.TONGYI: ['通义', '阿里云', '【', '**'],
            BridgeSource.DEEPSEEK: ['DeepSeek', '深度求索', '综上所述'],
            BridgeSource.CLAUDE: ['Claude', 'Anthropic', '<field>', '###'],
            BridgeSource.CHATGPT: ['ChatGPT', 'OpenAI', '1.', '2.']
        }
    
    def parse(
        self,
        raw_response: str,
        query_type: str,
        expected_schema: Optional[Dict[str, Any]] = None,
        source_hint: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        解析响应
        
        Args:
            raw_response: 原始响应文本
            query_type: 查询类型
            expected_schema: 期望的数据结构
            source_hint: 来源提示
        
        Returns:
            解析结果字典
        """
        try:
            # 1. 检测来源
            source = self._detect_source(raw_response, source_hint)
            
            # 2. 预处理
            cleaned = self._preprocess(raw_response)
            
            # 3. 尝试多种解析方法
            parsed_data, method = self._try_parse_methods(cleaned, source)
            
            # 4. 质量评估
            quality_score = self._assess_quality(parsed_data, expected_schema)
            
            # 5. 幻觉检测
            alerts = self._detect_hallucinations(parsed_data, raw_response)
            
            # 6. 计算置信度
            confidence = self._calculate_confidence(
                parsed_data, quality_score, alerts, method
            )
            
            return {
                'success': parsed_data is not None,
                'parsed_data': parsed_data,
                'source': source,
                'parse_method': method,
                'confidence': confidence,
                'quality_score': quality_score,
                'alerts': alerts
            }
            
        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            return {
                'success': False,
                'parsed_data': None,
                'source': BridgeSource.UNKNOWN,
                'parse_method': None,
                'confidence': 0.0,
                'quality_score': 0.0,
                'alerts': [f"解析失败: {str(e)}"]
            }
    
    def _detect_source(
        self,
        raw: str,
        hint: Optional[str] = None
    ) -> BridgeSource:
        """检测响应来源"""
        if hint:
            hint_lower = hint.lower()
            for source in BridgeSource:
                if source.value in hint_lower:
                    return source
        
        # 特征匹配
        scores = {}
        for source, signatures in self.source_signatures.items():
            score = sum(1 for sig in signatures if sig in raw)
            scores[source] = score
        
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)
        
        return BridgeSource.UNKNOWN
    
    def _preprocess(self, raw: str) -> str:
        """预处理响应文本"""
        # 不要移除换行符，保留原始格式
        cleaned = raw.strip()
        return cleaned
    
    def _try_parse_methods(
        self,
        text: str,
        source: BridgeSource
    ) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
        """尝试多种解析方法"""
        
        # 方法1: JSON代码块
        data, method = self._parse_json_block(text)
        if data:
            return data, method
        
        # 方法2: 键值对
        data, method = self._parse_key_value(text)
        if data:
            return data, method
        
        # 方法3: 编号列表
        data, method = self._parse_numbered_list(text)
        if data:
            return data, method
        
        # 方法4: 表格
        data, method = self._parse_table(text)
        if data:
            return data, method
        
        return None, None
    
    def _parse_json_block(self, text: str) -> Tuple[Optional[Dict], Optional[str]]:
        """解析JSON代码块"""
        try:
            # 查找```json ... ```
            pattern = r'```json\s*(.*?)\s*```'
            matches = re.findall(pattern, text, re.DOTALL | re.IGNORECASE)
            
            if matches:
                data = json.loads(matches[0])
                return data, 'json_block'
            
            # 查找``` ... ```
            pattern = r'```\s*(.*?)\s*```'
            matches = re.findall(pattern, text, re.DOTALL)
            
            if matches:
                try:
                    data = json.loads(matches[0])
                    return data, 'code_block'
                except:
                    pass
            
            # 尝试直接解析整个文本
            try:
                data = json.loads(text)
                return data, 'direct_json'
            except:
                pass
            
        except Exception as e:
            logger.debug(f"JSON parsing failed: {e}")
        
        return None, None
    
    def _parse_key_value(self, text: str) -> Tuple[Optional[Dict], Optional[str]]:
        """解析键值对格式"""
        try:
            data = {}
            
            # 匹配 key: value 或 key = value（每行一个）
            lines = text.split('\n')
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # 尝试匹配 key: value
                match = re.match(r'^(\w+)\s*[:：]\s*(.+)$', line)
                if match:
                    key = match.group(1).strip().lower()
                    value = match.group(2).strip()
                    
                    # 跳过非数据行
                    if key in ['根据查询结果', '数据来源', 'source']:
                        continue
                    
                    # 尝试转换数值
                    try:
                        if '.' in value:
                            data[key] = float(value)
                        else:
                            data[key] = int(value)
                    except:
                        data[key] = value
            
            if data:
                return data, 'key_value'
            
        except Exception as e:
            logger.debug(f"Key-value parsing failed: {e}")
        
        return None, None
    
    def _parse_numbered_list(self, text: str) -> Tuple[Optional[Dict], Optional[str]]:
        """解析编号列表"""
        try:
            data = {}
            
            # 匹配 1. key: value
            pattern = r'\d+\.\s*(\w+)\s*[:：]\s*([^\n]+)'
            matches = re.findall(pattern, text)
            
            if matches:
                for key, value in matches:
                    key = key.strip().lower()
                    value = value.strip()
                    
                    # 尝试转换数值
                    try:
                        if '.' in value:
                            data[key] = float(value)
                        else:
                            data[key] = int(value)
                    except:
                        data[key] = value
                
                return data, 'numbered_list'
            
        except Exception as e:
            logger.debug(f"Numbered list parsing failed: {e}")
        
        return None, None
    
    def _parse_table(self, text: str) -> Tuple[Optional[Dict], Optional[str]]:
        """解析Markdown表格"""
        try:
            data = {}
            
            # 匹配表格行 | key | value |
            pattern = r'\|\s*(\w+)\s*\|\s*([^\|]+)\s*\|'
            matches = re.findall(pattern, text)
            
            if matches:
                for key, value in matches:
                    key = key.strip().lower()
                    value = value.strip()
                    
                    # 跳过表头
                    if key in ['字段', 'field', 'key', '---']:
                        continue
                    
                    # 尝试转换数值
                    try:
                        if '.' in value:
                            data[key] = float(value)
                        else:
                            data[key] = int(value)
                    except:
                        data[key] = value
                
                if data:
                    return data, 'table'
            
        except Exception as e:
            logger.debug(f"Table parsing failed: {e}")
        
        return None, None
    
    def _assess_quality(
        self,
        parsed_data: Optional[Dict],
        expected_schema: Optional[Dict]
    ) -> float:
        """评估解析质量"""
        if not parsed_data:
            return 0.0
        
        if not expected_schema:
            return 0.5  # 无法评估，给中等分
        
        # 检查必需字段
        required_fields = expected_schema.get('required', [])
        if not required_fields:
            return 0.7
        
        found_fields = sum(1 for field in required_fields if field in parsed_data)
        quality = found_fields / len(required_fields)
        
        return quality
    
    def _detect_hallucinations(
        self,
        parsed_data: Optional[Dict],
        raw_response: str
    ) -> List[str]:
        """检测幻觉"""
        alerts = []
        
        if not parsed_data:
            return alerts
        
        # 检查数值合理性
        if 'price' in parsed_data:
            price = parsed_data['price']
            if isinstance(price, (int, float)):
                if price <= 0 or price > 10000:
                    alerts.append("价格超出合理范围")
        
        if 'confidence' in parsed_data:
            conf = parsed_data['confidence']
            if isinstance(conf, (int, float)):
                if conf < 0 or conf > 1:
                    alerts.append("置信度超出0-1范围")
        
        # 检查数据来源
        if 'data_source' not in parsed_data and 'data_sources' not in parsed_data:
            if '来源' not in raw_response and 'source' not in raw_response.lower():
                alerts.append("未声明数据来源，可能为模型推测")
        
        return alerts
    
    def _calculate_confidence(
        self,
        parsed_data: Optional[Dict],
        quality_score: float,
        alerts: List[str],
        method: Optional[str]
    ) -> float:
        """计算置信度"""
        if not parsed_data:
            return 0.0
        
        # 基础分数
        confidence = quality_score
        
        # 解析方法加权
        method_weights = {
            'json_block': 1.0,
            'code_block': 0.95,
            'direct_json': 0.9,
            'table': 0.85,
            'key_value': 0.8,
            'numbered_list': 0.75
        }
        
        if method in method_weights:
            confidence *= method_weights[method]
        else:
            confidence *= 0.5
        
        # 警告惩罚
        confidence *= (1 - 0.1 * len(alerts))
        
        # 确保至少有0.6的置信度（如果成功解析）
        if confidence > 0:
            confidence = max(0.6, confidence)
        
        return max(0.0, min(1.0, confidence))
