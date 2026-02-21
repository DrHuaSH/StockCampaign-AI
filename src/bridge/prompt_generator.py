"""
桥接提示词生成器
根据查询类型和上下文生成针对性的提示词
"""

from typing import Dict, Any
import logging

from .bridge_types import QueryType

logger = logging.getLogger(__name__)


class BridgePromptGenerator:
    """桥接提示词生成器"""
    
    # 提示词模板
    TEMPLATES = {
        QueryType.CHIP_STRUCTURE: """查询股票 {symbol} ({stock_name}) 最新筹码分布数据：

【本地预处理结果】
价格位置: {price_position:.1%} (0=低位, 1=高位)
HMM判断: 吸筹概率{hmm_prob_accumulation:.0%}
技术形态: {technical_description}

请查询并提供以下信息（标注数据来源和日期）：
1. 最新股东人数及较上季度变化（百分比）
2. 机构持仓比例（基金/北向/社保）及季度变化
3. 人均持股金额变化趋势
4. 近期是否有重要股东增减持公告
5. 筹码集中度指标（如有）

要求：
- 每项数据标注来源（如"来自东方财富2024年三季报"）
- 如数据不可用，明确说明"未获取到"
- 基于数据判断：当前筹码趋于集中还是分散？机构在进场还是离场？

输出格式建议：
```json
{{
  "holder_count": 数值,
  "holder_change_percent": 小数,
  "institution_ratio": 小数,
  "data_sources": ["来源1", "来源2"],
  "judgment": "筹码趋于集中/分散，机构进场/离场"
}}
```""",

        QueryType.REALTIME_QUOTE: """查询股票 {symbol} ({stock_name}) 最新实时行情：

【本地预处理结果】
最后更新: {last_update}
收盘价: {close_price:.2f}
技术形态: {technical_description}

请查询并提供以下信息（标注数据来源和时间）：
1. 当前价格、涨跌幅、涨跌额
2. 今日成交量、成交额
3. 换手率
4. 市盈率（PE）、市净率（PB）
5. 总市值、流通市值

要求：
- 标注数据来源和查询时间
- 如数据不可用，明确说明"未获取到"

输出格式建议：
```json
{{
  "current_price": 数值,
  "change_percent": 小数,
  "volume": 数值,
  "pe_ratio": 数值,
  "pb_ratio": 数值,
  "data_source": "来源",
  "query_time": "时间"
}}
```""",

        QueryType.FUND_FLOW: """查询股票 {symbol} ({stock_name}) 资金流向数据：

【本地预处理结果】
价格位置: {price_position:.1%}
成交量趋势: {volume_trend}
技术形态: {technical_description}

请查询并提供以下信息（标注数据来源和日期）：
1. 主力资金净流入（今日、5日、10日）
2. 散户资金变化
3. 融资融券数据（融资余额、融券余额）
4. 是否上龙虎榜（近期）
5. 北向资金持仓变化（如适用）

要求：
- 标注数据来源和日期
- 如数据不可用，明确说明"未获取到"
- 基于数据判断：主力在流入还是流出？

输出格式建议：
```json
{{
  "main_fund_inflow_1d": 数值,
  "main_fund_inflow_5d": 数值,
  "margin_balance": 数值,
  "on_dragon_tiger": true/false,
  "data_sources": ["来源1", "来源2"],
  "judgment": "主力流入/流出"
}}
```""",

        QueryType.FINANCIAL_QUICK: """查询股票 {symbol} ({stock_name}) 快速财务数据：

【本地预处理结果】
板块: {sector}
技术形态: {technical_description}

请查询并提供以下信息（标注数据来源和报告期）：
1. 最新营业收入、净利润
2. 毛利率、净利率
3. ROE（净资产收益率）
4. 经营现金流
5. 资产负债率

要求：
- 标注数据来源和报告期（如"2024年三季报"）
- 如数据不可用，明确说明"未获取到"
- 简要评价财务健康度

输出格式建议：
```json
{{
  "revenue": 数值,
  "net_profit": 数值,
  "gross_margin": 小数,
  "roe": 小数,
  "data_source": "来源",
  "report_period": "报告期",
  "health_assessment": "评价"
}}
```""",

        QueryType.COMPREHENSIVE: """综合分析股票 {symbol} ({stock_name}) 当前战役阶段：

【本地预处理结果】
价格位置: {price_position:.1%}
HMM初步判断: {hmm_stage} (置信度{hmm_confidence:.0%})
技术形态: {technical_description}
信号矛盾度: {signal_conflict:.0%}

【分析要求】
由于本地分析置信度较低或信号存在矛盾，请结合实时数据进行综合判断：

1. 查询最新行情、资金流向、筹码结构
2. 结合技术形态和基本面
3. 给出明确的战役阶段判断（吸筹期/拉升期/派发期/下跌期）
4. 说明判断依据（至少3条）
5. 给出置信度评估

输出格式建议：
```json
{{
  "stage": "accumulation/markup/distribution/markdown",
  "confidence": 0.0-1.0,
  "reasoning": ["依据1", "依据2", "依据3"],
  "key_signals": ["信号1", "信号2"],
  "data_sources": ["来源1", "来源2"]
}}
```"""
    }
    
    def generate(
        self,
        query_type: QueryType,
        stock_code: str,
        stock_name: str,
        context: Dict[str, Any],
        local_preprocessing: Dict[str, Any]
    ) -> str:
        """
        生成桥接提示词
        
        Args:
            query_type: 查询类型
            stock_code: 股票代码
            stock_name: 股票名称
            context: 上下文数据
            local_preprocessing: 本地预处理结果
        
        Returns:
            格式化的提示词
        """
        try:
            template = self.TEMPLATES.get(query_type)
            
            if not template:
                logger.error(f"Unknown query type: {query_type}")
                return self._generate_fallback(stock_code, stock_name, context)
            
            # 准备填充数据
            fill_data = {
                'symbol': stock_code,
                'stock_name': stock_name,
                **local_preprocessing
            }
            
            # 填充模板
            prompt = template.format(**fill_data)
            
            logger.info(f"Generated prompt for {query_type.value}: {len(prompt)} chars")
            
            return prompt
            
        except Exception as e:
            logger.error(f"Error generating prompt: {e}")
            return self._generate_fallback(stock_code, stock_name, context)
    
    def _generate_fallback(
        self,
        stock_code: str,
        stock_name: str,
        context: Dict[str, Any]
    ) -> str:
        """生成备用提示词"""
        return f"""请分析股票 {stock_code} ({stock_name}) 的当前状态。

请提供：
1. 最新行情数据
2. 资金流向情况
3. 筹码分布特征
4. 综合判断和建议

请标注数据来源和时间。"""
