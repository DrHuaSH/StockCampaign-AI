"""
智能任务分类器
基于5维度评分自动判断任务归属（本地/桥接）
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Any
from enum import Enum
import numpy as np
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class DecisionType(Enum):
    """决策类型"""
    LOCAL_FULL = "LOCAL_FULL"                    # 本地独立完成
    LOCAL_WITH_OPTION = "LOCAL_WITH_OPTION"      # 本地+可选增强
    BRIDGE_RECOMMENDED = "BRIDGE_RECOMMENDED"    # 建议桥接
    BRIDGE_REQUIRED = "BRIDGE_REQUIRED"          # 必须桥接


@dataclass
class ClassificationResult:
    """分类结果"""
    decision: DecisionType
    scores: Dict[str, float]
    total_score: float
    confidence_interval: Tuple[float, float]
    reasons: List[str]
    risk_factors: List[str]
    suggested_workflow: Dict[str, Any]
    estimated_cost: str
    fallback_plan: str
    timestamp: str


class TaskClassifier:
    """
    智能任务分类器
    
    5维度评分：
    1. 数据完整性 (25%)
    2. 历史经验 (20%)
    3. 信号一致性 (20%)
    4. 模型能力匹配 (20%)
    5. 任务复杂度 (15%)
    """
    
    # 决策阈值
    DECISION_THRESHOLDS = {
        DecisionType.LOCAL_FULL: (75, 100),
        DecisionType.LOCAL_WITH_OPTION: (60, 75),
        DecisionType.BRIDGE_RECOMMENDED: (40, 60),
        DecisionType.BRIDGE_REQUIRED: (0, 40),
    }
    
    # 维度权重
    DEFAULT_WEIGHTS = {
        'data_completeness': 0.25,
        'historical_experience': 0.20,
        'signal_consistency': 0.20,
        'model_capability': 0.20,
        'task_complexity': 0.15,
    }
    
    def __init__(self, weights: Optional[Dict[str, float]] = None):
        """
        初始化分类器
        
        Args:
            weights: 自定义维度权重
        """
        self.weights = weights or self.DEFAULT_WEIGHTS
        self.decision_history = []
        
        logger.info("TaskClassifier initialized with weights: %s", self.weights)
    
    def classify(self, context: Dict[str, Any]) -> ClassificationResult:
        """
        主入口：5维度评分 → 决策判断 → 工作流建议
        
        Args:
            context: 分析上下文，包含：
                - symbol: 股票代码
                - data: 历史数据
                - features: 特征数据
                - hmm_result: HMM分析结果（如有）
                - similar_cases: 相似案例（如有）
        
        Returns:
            ClassificationResult: 分类结果
        """
        logger.info("Classifying task for symbol: %s", context.get('symbol'))
        
        # 1. 计算5维度评分
        scores = {
            'data_completeness': self._score_data_completeness(context),
            'historical_experience': self._score_historical_experience(context),
            'signal_consistency': self._score_signal_consistency(context),
            'model_capability': self._score_model_capability(context),
            'task_complexity': self._score_task_complexity(context),
        }
        
        # 2. 加权总分
        total_score = sum(
            scores[dim] * self.weights[dim]
            for dim in scores
        )
        
        # 3. 硬约束检查（覆盖评分）
        hard_constraints = self._check_hard_constraints(context)
        
        # 4. 决策判断
        decision = self._make_decision(total_score, hard_constraints, scores)
        
        # 5. 生成结果
        result = ClassificationResult(
            decision=decision,
            scores=scores,
            total_score=total_score,
            confidence_interval=self._calc_confidence_interval(scores, total_score),
            reasons=self._generate_reasons(scores, decision),
            risk_factors=self._identify_risks(scores, context),
            suggested_workflow=self._suggest_workflow(decision),
            estimated_cost=self._estimate_cost(decision),
            fallback_plan=self._generate_fallback(decision),
            timestamp=datetime.now().isoformat()
        )
        
        # 6. 记录决策历史
        self.decision_history.append({
            'symbol': context.get('symbol'),
            'decision': decision.value,
            'total_score': total_score,
            'timestamp': result.timestamp
        })
        
        logger.info(
            "Classification complete: %s (score: %.1f)",
            decision.value, total_score
        )
        
        return result
    
    def _score_data_completeness(self, context: Dict) -> float:
        """
        评分维度1: 数据完整性 (0-100)
        
        子项：
        - K线跨度 (30%)
        - 特征覆盖 (25%)
        - HMM有效性 (20%)
        - 案例质量 (15%)
        - 财务基础 (10%)
        """
        score = 0.0
        
        data = context.get('data')
        features = context.get('features')
        
        # 1. K线跨度 (30分)
        if data is not None and len(data) > 0:
            days = len(data)
            if days >= 750:  # 3年+
                score += 30
            elif days >= 500:  # 2年+
                score += 25
            elif days >= 250:  # 1年+
                score += 20
            elif days >= 120:  # 半年+
                score += 15
            else:
                score += 10
        
        # 2. 特征覆盖 (25分)
        if features is not None:
            feature_count = len(features.columns) if hasattr(features, 'columns') else 0
            if feature_count >= 60:
                score += 25
            elif feature_count >= 40:
                score += 20
            elif feature_count >= 20:
                score += 15
            else:
                score += 10
        
        # 3. HMM有效性 (20分)
        hmm_result = context.get('hmm_result')
        if hmm_result:
            if hmm_result.get('is_trained'):
                score += 20
            else:
                score += 10
        
        # 4. 案例质量 (15分)
        similar_cases = context.get('similar_cases', [])
        if len(similar_cases) >= 5:
            score += 15
        elif len(similar_cases) >= 3:
            score += 10
        elif len(similar_cases) >= 1:
            score += 5
        
        # 5. 财务基础 (10分) - 简化版，实际需要财务数据
        score += 5  # 默认给一半分
        
        return min(100, score)
    
    def _score_historical_experience(self, context: Dict) -> float:
        """
        评分维度2: 历史经验 (0-100)
        
        子项：
        - 存储战役数 (40%)
        - 历史准确率 (30%)
        - 模型校准度 (20%)
        - 板块迁移 (10%)
        """
        score = 0.0
        
        similar_cases = context.get('similar_cases', [])
        
        # 1. 存储战役数 (40分)
        case_count = len(similar_cases)
        if case_count >= 10:
            score += 40
        elif case_count >= 5:
            score += 30
        elif case_count >= 3:
            score += 20
        elif case_count >= 1:
            score += 10
        
        # 2. 历史准确率 (30分) - 简化版
        if case_count > 0:
            score += 20  # 默认给2/3分
        
        # 3. 模型校准度 (20分)
        hmm_result = context.get('hmm_result')
        if hmm_result and hmm_result.get('is_trained'):
            score += 15
        
        # 4. 板块迁移 (10分) - 简化版
        score += 5
        
        return min(100, score)
    
    def _score_signal_consistency(self, context: Dict) -> float:
        """
        评分维度3: 信号一致性 (0-100)
        
        检测矛盾：
        - 价格 vs HMM
        - 成交量 vs 趋势
        - RSI vs MACD
        - 短期 vs 长期
        """
        score = 100.0  # 从满分开始扣分
        
        features = context.get('features')
        hmm_result = context.get('hmm_result')
        
        if features is None:
            return 50.0  # 无数据，给中等分
        
        # 获取最新特征
        latest = features.iloc[-1] if hasattr(features, 'iloc') else {}
        
        # 1. 价格位置 vs HMM状态 (25分)
        price_position = latest.get('PRICE_POSITION', 0.5)
        if hmm_result:
            hmm_state = hmm_result.get('current_state')
            # 如果价格高位但HMM显示吸筹，扣分
            if price_position > 0.7 and hmm_state == 'accumulation':
                score -= 25
            elif price_position < 0.3 and hmm_state == 'distribution':
                score -= 25
        
        # 2. 成交量 vs 趋势 (25分)
        volume_trend = latest.get('VOLUME_TREND', 0)
        returns = latest.get('RETURNS', 0)
        # 价格上涨但缩量，扣分
        if returns > 0.02 and volume_trend < -0.1:
            score -= 15
        
        # 3. RSI vs MACD (25分)
        rsi = latest.get('RSI_14', 50)
        macd = latest.get('MACD', 0)
        # RSI超买但MACD金叉，矛盾
        if rsi > 70 and macd > 0:
            score -= 10
        elif rsi < 30 and macd < 0:
            score -= 10
        
        # 4. 短期 vs 长期 (25分)
        ma5 = latest.get('MA_5', 0)
        ma20 = latest.get('MA_20', 0)
        ma60 = latest.get('MA_60', 0)
        # 短期均线排列混乱
        if ma5 > 0 and ma20 > 0 and ma60 > 0:
            if not (ma5 > ma20 > ma60 or ma5 < ma20 < ma60):
                score -= 15
        
        return max(0, min(100, score))
    
    def _score_model_capability(self, context: Dict) -> float:
        """
        评分维度4: 模型能力匹配 (0-100)
        
        本地Qwen3:8B能力评估：
        - 结构化数据处理 ✓
        - 模式匹配 ✓
        - 中文金融理解 ✓
        - 规则应用 ✓
        - 多因子权衡 △
        - 实时数据获取 ✗
        - 长程推理 △
        - 创造性分析 △
        """
        score = 0.0
        
        # 基础能力（本地模型擅长）
        score += 20  # 结构化数据处理
        score += 20  # 模式匹配
        score += 15  # 中文金融理解
        score += 15  # 规则应用
        
        # 进阶能力（部分支持）
        features = context.get('features')
        if features is not None:
            feature_count = len(features.columns) if hasattr(features, 'columns') else 0
            if feature_count < 30:  # 特征少，多因子权衡简单
                score += 10
            else:
                score += 5
        
        # 实时数据（本地不支持）
        # 如果需要实时数据，扣分
        
        # 长程推理（部分支持）
        score += 10
        
        # 创造性分析（部分支持）
        score += 5
        
        return min(100, score)
    
    def _score_task_complexity(self, context: Dict) -> float:
        """
        评分维度5: 任务复杂度 (0-100)
        
        简单度评分（分数越高越简单）：
        - 单周期分析 vs 多周期
        - 无事件窗口 vs 有重大事件
        - 非政策敏感 vs 政策敏感
        - 正常波动 vs 异常波动
        - 单板块 vs 板块轮动
        """
        score = 100.0  # 从满分开始，复杂度增加则扣分
        
        data = context.get('data')
        features = context.get('features')
        
        if data is None or features is None:
            return 50.0
        
        # 1. 多周期复杂度 (20分)
        # 简化版：假设单周期
        
        # 2. 事件窗口 (20分)
        # 检测是否有重大事件（涨停、跌停）
        if hasattr(data, 'limit_up'):
            limit_events = data['limit_up'].sum() if 'limit_up' in data else 0
            if limit_events > 5:
                score -= 15
        
        # 3. 政策敏感性 (20分)
        # 简化版：根据板块判断
        
        # 4. 异常波动 (20分)
        if features is not None and hasattr(features, 'iloc'):
            latest = features.iloc[-1]
            volatility = latest.get('VOLATILITY', 0)
            if volatility > 0.05:  # 高波动
                score -= 15
        
        # 5. 板块轮动 (20分)
        # 简化版：默认单板块
        
        return max(0, min(100, score))
    
    def _check_hard_constraints(self, context: Dict) -> Dict[str, bool]:
        """
        硬约束检查（覆盖评分）
        
        Returns:
            Dict: 约束检查结果
        """
        constraints = {}
        
        data = context.get('data')
        
        # 1. 数据量硬约束
        if data is None or len(data) < 60:
            constraints['insufficient_data'] = True
        
        # 2. 新股硬约束
        if data is not None and len(data) < 120:
            constraints['new_stock'] = True
        
        # 3. 停牌硬约束
        # 简化版：暂不检测
        
        return constraints
    
    def _make_decision(
        self,
        total_score: float,
        hard_constraints: Dict[str, bool],
        scores: Dict[str, float]
    ) -> DecisionType:
        """
        决策判断
        
        Args:
            total_score: 加权总分
            hard_constraints: 硬约束
            scores: 各维度分数
        
        Returns:
            DecisionType: 决策类型
        """
        # 硬约束优先
        if hard_constraints.get('insufficient_data'):
            return DecisionType.BRIDGE_REQUIRED
        
        if hard_constraints.get('new_stock'):
            return DecisionType.BRIDGE_RECOMMENDED
        
        # 根据总分判断
        for decision_type, (min_score, max_score) in self.DECISION_THRESHOLDS.items():
            if min_score <= total_score < max_score:
                return decision_type
        
        # 默认
        return DecisionType.LOCAL_WITH_OPTION
    
    def _calc_confidence_interval(
        self,
        scores: Dict[str, float],
        total_score: float
    ) -> Tuple[float, float]:
        """计算置信区间"""
        # 基于分数方差计算
        score_values = list(scores.values())
        std = np.std(score_values)
        
        margin = std * 0.5  # 简化版
        
        return (
            max(0, total_score - margin),
            min(100, total_score + margin)
        )
    
    def _generate_reasons(
        self,
        scores: Dict[str, float],
        decision: DecisionType
    ) -> List[str]:
        """生成决策理由"""
        reasons = []
        
        for dim, score in scores.items():
            if score >= 80:
                reasons.append(f"✅ {self._dim_name(dim)}优秀({score:.0f}%)")
            elif score >= 60:
                reasons.append(f"✅ {self._dim_name(dim)}良好({score:.0f}%)")
            elif score >= 40:
                reasons.append(f"⚠️ {self._dim_name(dim)}一般({score:.0f}%)")
            else:
                reasons.append(f"❌ {self._dim_name(dim)}不足({score:.0f}%)")
        
        return reasons
    
    def _identify_risks(
        self,
        scores: Dict[str, float],
        context: Dict
    ) -> List[str]:
        """识别风险因素"""
        risks = []
        
        if scores['data_completeness'] < 60:
            risks.append("数据完整性不足，可能影响判断准确性")
        
        if scores['signal_consistency'] < 50:
            risks.append("信号存在矛盾，建议通过桥接澄清")
        
        if scores['historical_experience'] < 40:
            risks.append("历史经验不足，首次分析风险较高")
        
        return risks
    
    def _suggest_workflow(self, decision: DecisionType) -> Dict[str, Any]:
        """建议工作流"""
        workflows = {
            DecisionType.LOCAL_FULL: {
                'steps': [
                    {'action': 'local_full', 'desc': '本地完整分析', 'time': '5-8秒'}
                ],
                'estimated_total': '5-8秒'
            },
            DecisionType.LOCAL_WITH_OPTION: {
                'steps': [
                    {'action': 'local_pre', 'desc': '本地预处理', 'time': '5秒'},
                    {'action': 'generate_option', 'desc': '生成可选查询', 'time': '1秒'},
                    {'action': 'user_decide', 'desc': '用户决定是否增强', 'time': '用户控制'},
                    {'action': 'optional_bridge', 'desc': '可选桥接查询', 'time': '30-60秒'}
                ],
                'estimated_total': '5秒 或 35-65秒'
            },
            DecisionType.BRIDGE_RECOMMENDED: {
                'steps': [
                    {'action': 'local_pre', 'desc': '本地预处理', 'time': '3秒'},
                    {'action': 'generate_bridge', 'desc': '生成桥接查询', 'time': '2秒'},
                    {'action': 'bridge_query', 'desc': '桥接查询（建议）', 'time': '30-60秒'},
                    {'action': 'merge_results', 'desc': '结果融合', 'time': '2秒'}
                ],
                'estimated_total': '35-65秒'
            },
            DecisionType.BRIDGE_REQUIRED: {
                'steps': [
                    {'action': 'bridge_query', 'desc': '桥接查询（必须）', 'time': '30-60秒'},
                    {'action': 'local_enhance', 'desc': '本地增强分析', 'time': '5秒'}
                ],
                'estimated_total': '35-65秒'
            }
        }
        
        return workflows.get(decision, workflows[DecisionType.LOCAL_WITH_OPTION])
    
    def _estimate_cost(self, decision: DecisionType) -> str:
        """估算成本"""
        costs = {
            DecisionType.LOCAL_FULL: "¥0（纯本地）",
            DecisionType.LOCAL_WITH_OPTION: "¥0（本地）或 ¥0（免费额度）",
            DecisionType.BRIDGE_RECOMMENDED: "¥0（免费额度）",
            DecisionType.BRIDGE_REQUIRED: "¥0（免费额度）"
        }
        return costs.get(decision, "¥0")
    
    def _generate_fallback(self, decision: DecisionType) -> str:
        """生成备用方案"""
        fallbacks = {
            DecisionType.LOCAL_FULL: "如结果不满意，可手动触发桥接增强",
            DecisionType.LOCAL_WITH_OPTION: "可直接使用本地结果，或选择增强",
            DecisionType.BRIDGE_RECOMMENDED: "可尝试仅使用本地结果，但置信度较低",
            DecisionType.BRIDGE_REQUIRED: "无备用方案，必须完成桥接查询"
        }
        return fallbacks.get(decision, "")
    
    def _dim_name(self, dim: str) -> str:
        """维度名称映射"""
        names = {
            'data_completeness': '数据完整性',
            'historical_experience': '历史经验',
            'signal_consistency': '信号一致性',
            'model_capability': '模型能力匹配',
            'task_complexity': '任务复杂度'
        }
        return names.get(dim, dim)
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        if not self.decision_history:
            return {'total': 0}
        
        decisions = [d['decision'] for d in self.decision_history]
        
        return {
            'total': len(decisions),
            'local_full': decisions.count('LOCAL_FULL'),
            'local_with_option': decisions.count('LOCAL_WITH_OPTION'),
            'bridge_recommended': decisions.count('BRIDGE_RECOMMENDED'),
            'bridge_required': decisions.count('BRIDGE_REQUIRED'),
            'avg_score': np.mean([d['total_score'] for d in self.decision_history])
        }
