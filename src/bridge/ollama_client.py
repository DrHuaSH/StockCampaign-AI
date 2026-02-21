"""
Ollama客户端和本地LLM处理器
用于与本地Ollama服务通信，处理股票分析任务
"""

import requests
import json
from typing import Dict, List, Optional, Any, Tuple
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class OllamaClient:
    """Ollama客户端"""
    
    def __init__(self, host: str = "http://localhost:11434"):
        """
        初始化Ollama客户端
        
        Args:
            host: Ollama服务地址
        """
        self.host = host.rstrip('/')
        self.api_base = f"{self.host}/api"
        
        logger.info(f"OllamaClient initialized with host: {self.host}")
    
    def is_available(self) -> bool:
        """检查Ollama服务是否可用"""
        try:
            response = requests.get(f"{self.api_base}/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.warning(f"Ollama service not available: {e}")
            return False
    
    def list_models(self) -> List[str]:
        """列出可用模型"""
        try:
            response = requests.get(f"{self.api_base}/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return [model['name'] for model in data.get('models', [])]
            return []
        except Exception as e:
            logger.error(f"Failed to list models: {e}")
            return []
    
    def has_model(self, model_name: str) -> bool:
        """检查指定模型是否存在"""
        models = self.list_models()
        return any(model_name.lower() in model.lower() for model in models)
    
    def generate(
        self,
        model: str,
        prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 1500,
        timeout: int = 60
    ) -> Optional[str]:
        """
        生成文本
        
        Args:
            model: 模型名称
            prompt: 提示词
            temperature: 温度参数
            max_tokens: 最大token数
            timeout: 超时时间（秒）
        
        Returns:
            生成的文本，失败返回None
        """
        try:
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
            
            response = requests.post(
                f"{self.api_base}/generate",
                json=payload,
                timeout=timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('response', '')
            else:
                logger.error(f"Generate failed: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Generate error: {e}")
            return None
    
    def chat(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.3,
        max_tokens: int = 1500,
        timeout: int = 60
    ) -> Optional[str]:
        """
        对话模式
        
        Args:
            model: 模型名称
            messages: 消息列表 [{"role": "user", "content": "..."}]
            temperature: 温度参数
            max_tokens: 最大token数
            timeout: 超时时间（秒）
        
        Returns:
            生成的回复，失败返回None
        """
        try:
            payload = {
                "model": model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
            
            response = requests.post(
                f"{self.api_base}/chat",
                json=payload,
                timeout=timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                message = data.get('message', {})
                return message.get('content', '')
            else:
                logger.error(f"Chat failed: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return None



class LocalLLMProcessor:
    """本地LLM处理器 - 使用Ollama生成股票分析文本"""
    
    def __init__(
        self,
        model: str = "qwen3:8b",
        host: str = "http://localhost:11434",
        temperature: float = 0.3,
        max_tokens: int = 1500
    ):
        """
        初始化本地LLM处理器
        
        Args:
            model: 模型名称
            host: Ollama服务地址
            temperature: 温度参数
            max_tokens: 最大token数
        """
        self.model = model
        self.client = OllamaClient(host)
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # 检查服务可用性
        self.is_available = self.client.is_available()
        if self.is_available:
            logger.info(f"LocalLLMProcessor initialized with model: {model}")
        else:
            logger.warning("Ollama service not available, will use fallback responses")
    
    def generate_stage_description(
        self,
        stage: str,
        confidence: float,
        features: Dict[str, Any],
        price_data: Optional[Dict[str, float]] = None
    ) -> str:
        """
        生成战役阶段描述
        
        Args:
            stage: 战役阶段 (accumulation/markup/distribution/markdown)
            confidence: 置信度 (0-100)
            features: 特征数据
            price_data: 价格数据（可选）
        
        Returns:
            阶段描述文本
        """
        # 构建提示词
        stage_names = {
            'accumulation': '吸筹期',
            'markup': '拉升期',
            'distribution': '派发期',
            'markdown': '下跌期'
        }
        
        stage_cn = stage_names.get(stage, stage)
        
        # 提取关键特征
        price_position = features.get('PRICE_POSITION', 0.5)
        volume_trend = features.get('VOLUME_TREND', 0)
        volatility = features.get('VOLATILITY', 0)
        
        # 价格信息
        price_info = ""
        if price_data:
            price_info = f"""
当前价格: {price_data.get('current', 0):.2f}
20日均线: {price_data.get('ma20', 0):.2f}
60日均线: {price_data.get('ma60', 0):.2f}
"""
        
        prompt = f"""你是一位专业的股票分析师。请根据以下技术指标，用简洁专业的语言描述当前股票的战役阶段特征。

【阶段判断】
当前阶段: {stage_cn}
置信度: {confidence:.1f}%

【技术指标】
价格位置: {price_position:.2%} (相对历史区间)
成交量趋势: {self._describe_volume(volume_trend)}
波动率: {volatility:.2%}
{price_info}

请用2-3句话描述：
1. 当前阶段的典型特征
2. 主力可能的操作意图
3. 关键观察信号

要求：专业、简洁、客观，不超过150字。"""
        
        # 如果Ollama可用，使用LLM生成
        if self.is_available:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            if response:
                return response.strip()
        
        # 备用响应
        return self._fallback_stage_description(stage, confidence, features)
    
    def generate_similar_cases_analysis(
        self,
        current_symbol: str,
        similar_cases: List[Dict[str, Any]],
        top_n: int = 3
    ) -> str:
        """
        生成相似案例对比分析
        
        Args:
            current_symbol: 当前股票代码
            similar_cases: 相似案例列表
            top_n: 显示前N个案例
        
        Returns:
            相似案例分析文本
        """
        if not similar_cases:
            return "暂无相似历史案例可供参考。"
        
        # 取前N个案例
        top_cases = similar_cases[:top_n]
        
        # 构建案例描述
        cases_desc = []
        for i, case in enumerate(top_cases, 1):
            symbol = case.get('symbol', 'Unknown')
            similarity = case.get('similarity', 0)
            stage = case.get('stage', 'Unknown')
            outcome = case.get('outcome', 'Unknown')
            
            cases_desc.append(f"""
案例{i}: {symbol}
相似度: {similarity:.1%}
当时阶段: {stage}
后续走势: {outcome}
""")
        
        cases_text = "\n".join(cases_desc)
        
        prompt = f"""你是一位经验丰富的股票分析师。请分析当前股票 {current_symbol} 与历史相似案例的对比。

【相似案例】
{cases_text}

请用3-4句话总结：
1. 这些案例的共同特征
2. 当前股票与案例的相似之处
3. 历史案例的后续走势规律
4. 对当前股票的参考意义

要求：客观、专业，不超过200字。"""
        
        # 如果Ollama可用，使用LLM生成
        if self.is_available:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            if response:
                return response.strip()
        
        # 备用响应
        return self._fallback_similar_cases(current_symbol, top_cases)
    
    def generate_investment_advice(
        self,
        symbol: str,
        stage: str,
        confidence: float,
        technical_summary: Dict[str, Any],
        risk_level: str = "medium"
    ) -> str:
        """
        生成投资建议
        
        Args:
            symbol: 股票代码
            stage: 战役阶段
            confidence: 置信度
            technical_summary: 技术指标摘要
            risk_level: 风险等级 (low/medium/high)
        
        Returns:
            投资建议文本
        """
        stage_names = {
            'accumulation': '吸筹期',
            'markup': '拉升期',
            'distribution': '派发期',
            'markdown': '下跌期'
        }
        
        stage_cn = stage_names.get(stage, stage)
        
        # 构建技术摘要
        tech_text = self._summarize_technical(technical_summary)
        
        prompt = f"""你是一位专业的投资顾问。请根据技术分析结果，为股票 {symbol} 提供投资建议。

【分析结果】
战役阶段: {stage_cn}
置信度: {confidence:.1f}%
风险等级: {risk_level.upper()}

【技术指标】
{tech_text}

请提供：
1. 操作建议（买入/持有/观望/减仓）及理由
2. 关键价格位（支撑位/压力位）
3. 风险提示（2-3条）
4. 观察信号（何时调整策略）

要求：
- 客观理性，不做绝对预测
- 强调风险控制
- 不超过250字"""
        
        # 如果Ollama可用，使用LLM生成
        if self.is_available:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            if response:
                return response.strip()
        
        # 备用响应
        return self._fallback_investment_advice(symbol, stage, confidence, risk_level)
    
    # ========== 辅助方法 ==========
    
    def _describe_volume(self, volume_trend: float) -> str:
        """描述成交量趋势"""
        if volume_trend > 0.2:
            return "显著放量"
        elif volume_trend > 0.05:
            return "温和放量"
        elif volume_trend > -0.05:
            return "平稳"
        elif volume_trend > -0.2:
            return "温和缩量"
        else:
            return "显著缩量"
    
    def _summarize_technical(self, technical_summary: Dict[str, Any]) -> str:
        """总结技术指标"""
        lines = []
        
        if 'price_position' in technical_summary:
            lines.append(f"价格位置: {technical_summary['price_position']:.1%}")
        
        if 'trend' in technical_summary:
            lines.append(f"趋势: {technical_summary['trend']}")
        
        if 'rsi' in technical_summary:
            rsi = technical_summary['rsi']
            rsi_desc = "超买" if rsi > 70 else "超卖" if rsi < 30 else "中性"
            lines.append(f"RSI: {rsi:.1f} ({rsi_desc})")
        
        if 'macd' in technical_summary:
            macd = technical_summary['macd']
            macd_desc = "多头" if macd > 0 else "空头"
            lines.append(f"MACD: {macd_desc}")
        
        return "\n".join(lines) if lines else "技术指标数据不足"
    
    def _get_operation_advice(self, stage: str, confidence: float) -> str:
        """获取操作建议"""
        if stage == 'accumulation' and confidence > 70:
            return "建议：逢低关注，可小仓位试探"
        elif stage == 'markup' and confidence > 70:
            return "建议：持有为主，注意止盈位"
        elif stage == 'distribution' and confidence >= 70:
            return "建议：逐步减仓，保护利润"
        elif stage == 'markdown':
            return "建议：观望为主，等待企稳信号"
        else:
            return "建议：观望，等待更明确信号"
    
    def _get_risk_warnings(self, stage: str, risk_level: str) -> List[str]:
        """获取风险提示"""
        warnings = []
        
        if risk_level == "high":
            warnings.append("⚠️ 当前风险等级较高，建议控制仓位")
        
        if stage == 'distribution':
            warnings.append("⚠️ 派发期风险：主力可能出货，注意量价背离")
        elif stage == 'markdown':
            warnings.append("⚠️ 下跌期风险：趋势向下，不宜抄底")
        
        warnings.append("⚠️ 技术分析仅供参考，需结合基本面和市场环境")
        
        return warnings
    
    # ========== 备用响应（Ollama不可用时） ==========
    
    def _fallback_stage_description(
        self,
        stage: str,
        confidence: float,
        features: Dict[str, Any]
    ) -> str:
        """备用阶段描述"""
        stage_descriptions = {
            'accumulation': f"当前处于吸筹期（置信度{confidence:.1f}%）。特征：价格在低位震荡，成交量{self._describe_volume(features.get('VOLUME_TREND', 0))}，主力可能在低位收集筹码。关键观察：是否出现放量突破信号。",
            'markup': f"当前处于拉升期（置信度{confidence:.1f}%）。特征：价格持续上涨，成交量{self._describe_volume(features.get('VOLUME_TREND', 0))}，主力推动价格上行。关键观察：是否出现量价背离或滞涨信号。",
            'distribution': f"当前处于派发期（置信度{confidence:.1f}%）。特征：价格在高位震荡，成交量{self._describe_volume(features.get('VOLUME_TREND', 0))}，主力可能在高位派发筹码。关键观察：是否出现放量下跌信号。",
            'markdown': f"当前处于下跌期（置信度{confidence:.1f}%）。特征：价格持续下跌，成交量{self._describe_volume(features.get('VOLUME_TREND', 0))}，市场情绪悲观。关键观察：是否出现企稳信号。"
        }
        
        return stage_descriptions.get(stage, f"当前阶段：{stage}（置信度{confidence:.1f}%）")
    
    def _fallback_similar_cases(
        self,
        current_symbol: str,
        top_cases: List[Dict[str, Any]]
    ) -> str:
        """备用相似案例分析"""
        if not top_cases:
            return "暂无相似历史案例可供参考。"
        
        avg_similarity = sum(c.get('similarity', 0) for c in top_cases) / len(top_cases)
        
        return f"""找到 {len(top_cases)} 个相似案例，平均相似度 {avg_similarity:.1%}。

这些案例显示相似的技术形态和市场环境。历史经验表明，在类似情况下，股票走势具有一定的参考价值。

建议：结合当前市场环境和个股基本面，谨慎参考历史案例，不可机械套用。"""
    
    def _fallback_investment_advice(
        self,
        symbol: str,
        stage: str,
        confidence: float,
        risk_level: str
    ) -> str:
        """备用投资建议"""
        operation = self._get_operation_advice(stage, confidence)
        warnings = self._get_risk_warnings(stage, risk_level)
        
        advice = f"""【投资建议】{symbol}

{operation}

【风险提示】
{chr(10).join(warnings)}

【观察信号】
- 关注成交量变化
- 关注关键价格位突破
- 关注市场整体环境变化

注：以上建议仅供参考，投资需谨慎。"""
        
        return advice
