"""
当前阶段分析器
分析股票最近20个交易日数据，判断当前所处战役阶段
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import json

from src.engine.campaign_hmm import CampaignHMM
from src.features.feature_engine import FeatureEngine
from src.engine.experience_db import ExperienceDB
from src.classifier.task_classifier import TaskClassifier
from src.utils.log_manager import LogManager

logger = LogManager().get_logger(__name__)



@dataclass
class StageAnalysis:
    """阶段分析结果数据模型"""
    
    # 基本信息
    stock_code: str
    stock_name: str
    analysis_date: str
    
    # 阶段判断
    current_stage: str  # 'accumulation', 'markup', 'distribution', 'observation'
    confidence: float  # 0-1范围
    
    # 关键依据（前3个最重要特征）
    key_features: Dict[str, float]  # {'feature_name': value}
    feature_importance: Dict[str, float]  # {'feature_name': importance_score}
    
    # 相似历史案例
    similar_cases: List[Dict[str, Any]]  # 最相似的3个案例
    
    # 建议
    should_use_bridge: bool  # 是否建议使用桥接增强
    bridge_reason: Optional[str] = None
    
    # 元数据
    data_completeness: float = 1.0
    analysis_duration: float = 0.0  # 秒
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    def to_json(self) -> str:
        """序列化为JSON"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


class StageAnalyzer:
    """当前阶段分析器"""
    
    # 阶段名称映射
    STAGE_NAMES = {
        0: 'accumulation',   # 吸筹期
        1: 'markup',         # 拉升期
        2: 'distribution',   # 派发期
        3: 'observation'     # 观望期
    }
    
    STAGE_NAMES_CN = {
        'accumulation': '吸筹期',
        'markup': '拉升期',
        'distribution': '派发期',
        'observation': '观望期'
    }
    
    def __init__(
        self,
        hmm_model: CampaignHMM,
        feature_engine: FeatureEngine,
        experience_db: ExperienceDB,
        task_classifier: Optional[TaskClassifier] = None,
        lookback_days: int = 20,
        confidence_threshold: float = 0.6
    ):
        """
        初始化阶段分析器
        
        Args:
            hmm_model: HMM战役识别模型
            feature_engine: 特征工程引擎
            experience_db: 经验数据库
            task_classifier: 任务分类器（可选）
            lookback_days: 回看天数（默认20）
            confidence_threshold: 置信度阈值（默认0.6）
        """
        self.hmm_model = hmm_model
        self.feature_engine = feature_engine
        self.experience_db = experience_db
        self.task_classifier = task_classifier
        self.lookback_days = lookback_days
        self.confidence_threshold = confidence_threshold
        
        logger.info(
            f"StageAnalyzer initialized: lookback={lookback_days}, "
            f"threshold={confidence_threshold}"
        )
    
    def analyze_current_stage(
        self,
        stock_code: str,
        stock_name: str,
        stock_data: pd.DataFrame,
        sector: Optional[str] = None
    ) -> StageAnalysis:
        """
        分析当前阶段
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            stock_data: 股票数据（DataFrame格式，包含OHLCV列）
            sector: 板块（可选）
        
        Returns:
            StageAnalysis: 阶段分析结果
        """
        start_time = datetime.now()
        
        logger.info(f"Analyzing current stage for {stock_code}")
        
        # 1. 提取最近N天的数据
        recent_data = stock_data.iloc[-self.lookback_days:].values
        
        # 2. 计算数据完整性
        data_completeness = self._calculate_data_completeness(recent_data)
        
        # 3. 提取特征
        features_df = self.feature_engine.extract_features(stock_data, stock_code)
        features = self.feature_engine.get_feature_matrix(features_df)
        recent_features = features[-self.lookback_days:]
        
        # 4. 检查并训练HMM模型（如果未训练）
        if not self.hmm_model.is_trained:
            logger.warning(f"HMM model not trained, training with current data for {stock_code}")
            try:
                # 使用当前股票数据训练模型
                self.hmm_model.fit(features, [len(features)])
                logger.info("HMM model trained successfully")
            except Exception as e:
                logger.error(f"Failed to train HMM model: {str(e)}")
                # 如果训练失败，使用基于规则的简单分析
                return self._fallback_analysis(
                    stock_code, stock_name, stock_data, 
                    recent_features, data_completeness, start_time
                )
        
        # 5. 使用HMM预测当前阶段
        states, _ = self.hmm_model.predict_states(features)
        current_state = states[-1]
        current_stage = self.STAGE_NAMES[current_state]
        
        # 6. 计算置信度
        confidence = self._calculate_confidence(
            recent_features, current_state, states
        )
        
        # 7. 提取关键特征
        key_features, feature_importance = self._extract_key_features(
            recent_features, current_state
        )
        
        # 8. 查找相似历史案例
        similar_cases = self._find_similar_cases(
            recent_features[-1],  # 使用最新一天的特征
            sector,
            top_k=3
        )
        
        # 9. 判断是否需要桥接增强
        should_use_bridge = False
        bridge_reason = None
        
        if confidence < self.confidence_threshold and self.task_classifier:
            # 使用任务分类器评估
            historical_similarity = (
                similar_cases[0]['similarity_score']
                if similar_cases else 0.0
            )
            
            evaluation = self.task_classifier.evaluate_task(
                stock_code=stock_code,
                data_completeness=data_completeness,
                historical_similarity=historical_similarity,
                analysis_type=TaskClassifier.TASK_STAGE_DETECTION,
                time_sensitive=False,
                high_confidence_required=True
            )
            
            should_use_bridge = evaluation.should_use_bridge()
            bridge_reason = evaluation.reasoning
        
        # 10. 构建分析结果
        analysis_duration = (datetime.now() - start_time).total_seconds()
        
        analysis = StageAnalysis(
            stock_code=stock_code,
            stock_name=stock_name,
            analysis_date=datetime.now().strftime('%Y-%m-%d'),
            current_stage=current_stage,
            confidence=confidence,
            key_features=key_features,
            feature_importance=feature_importance,
            similar_cases=similar_cases,
            should_use_bridge=should_use_bridge,
            bridge_reason=bridge_reason,
            data_completeness=data_completeness,
            analysis_duration=analysis_duration
        )
        
        logger.info(
            f"Stage analysis completed for {stock_code}: "
            f"stage={current_stage}, confidence={confidence:.3f}, "
            f"duration={analysis_duration:.2f}s"
        )
        
        return analysis
    
    def _calculate_data_completeness(self, data: np.ndarray) -> float:
        """
        计算数据完整性
        
        Args:
            data: 股票数据
        
        Returns:
            完整性评分（0-1）
        """
        if data.size == 0:
            return 0.0
        
        # 计算缺失值比例（只对数值类型进行检查）
        try:
            # 尝试将数据转换为浮点数
            numeric_data = data.astype(float)
            total_values = numeric_data.size
            missing_values = np.isnan(numeric_data).sum()
            completeness = 1.0 - (missing_values / total_values)
        except (ValueError, TypeError):
            # 如果包含非数值类型，逐列检查
            if data.ndim == 1:
                # 一维数组
                try:
                    numeric_data = pd.to_numeric(data, errors='coerce')
                    missing_values = pd.isna(numeric_data).sum()
                    completeness = 1.0 - (missing_values / len(data))
                except:
                    completeness = 1.0
            else:
                # 二维数组
                total_values = 0
                missing_values = 0
                for col_idx in range(data.shape[1]):
                    col_data = data[:, col_idx]
                    try:
                        numeric_col = pd.to_numeric(col_data, errors='coerce')
                        total_values += len(numeric_col)
                        missing_values += pd.isna(numeric_col).sum()
                    except:
                        # 跳过无法转换的列
                        pass
                
                if total_values > 0:
                    completeness = 1.0 - (missing_values / total_values)
                else:
                    completeness = 1.0
        
        return completeness
    
    def _calculate_confidence(
        self,
        features: np.ndarray,
        current_state: int,
        state_sequence: np.ndarray
    ) -> float:
        """
        计算阶段判断置信度
        
        基于以下因素：
        1. 状态稳定性（最近N天状态一致性）
        2. 特征一致性（特征值与典型阶段特征的匹配度）
        3. HMM模型的状态概率
        
        Args:
            features: 特征矩阵
            current_state: 当前状态
            state_sequence: 状态序列
        
        Returns:
            置信度评分（0-1）
        """
        # 1. 状态稳定性
        recent_states = state_sequence[-5:]  # 最近5天
        state_stability = np.mean(recent_states == current_state)
        
        # 2. 特征一致性（简化实现）
        # 计算最近特征的标准差，标准差越小说明越稳定
        recent_features = features[-5:]
        feature_std = np.nanstd(recent_features, axis=0)
        feature_consistency = 1.0 - np.clip(np.nanmean(feature_std), 0, 1)
        
        # 3. 综合置信度
        confidence = (
            state_stability * 0.6 +
            feature_consistency * 0.4
        )
        
        return float(confidence)
    
    def _extract_key_features(
        self,
        features: np.ndarray,
        current_state: int,
        top_k: int = 3
    ) -> Tuple[Dict[str, float], Dict[str, float]]:
        """
        提取关键特征
        
        Args:
            features: 特征矩阵
            current_state: 当前状态
            top_k: 返回前K个特征
        
        Returns:
            (key_features, feature_importance)
        """
        # 获取特征名称
        feature_names = self.feature_engine.feature_names
        
        # 计算特征重要性（简化实现）
        # 使用最近一天的特征值作为重要性指标
        latest_features = features[-1]
        
        # 计算特征的变化幅度作为重要性
        if len(features) >= 5:
            feature_changes = np.abs(
                features[-1] - np.nanmean(features[-5:], axis=0)
            )
        else:
            feature_changes = np.abs(latest_features)
        
        # 处理NaN值
        feature_changes = np.nan_to_num(feature_changes, nan=0.0)
        
        # 归一化重要性
        if np.max(feature_changes) > 0:
            feature_importance_scores = feature_changes / np.max(feature_changes)
        else:
            feature_importance_scores = feature_changes
        
        # 获取前K个最重要的特征
        top_indices = np.argsort(feature_importance_scores)[-top_k:][::-1]
        
        key_features = {}
        feature_importance = {}
        
        for idx in top_indices:
            if idx < len(feature_names):
                feature_name = feature_names[idx]
                key_features[feature_name] = float(latest_features[idx])
                feature_importance[feature_name] = float(feature_importance_scores[idx])
        
        return key_features, feature_importance
    
    def _find_similar_cases(
        self,
        current_features: np.ndarray,
        sector: Optional[str],
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        查找相似历史案例
        
        Args:
            current_features: 当前特征向量
            sector: 板块
            top_k: 返回前K个案例
        
        Returns:
            相似案例列表
        """
        try:
            # 构建过滤条件
            filters = {}
            if sector:
                filters['sector'] = sector
            
            # 查询相似案例
            results = self.experience_db.query_similar(
                feature_vector=current_features.tolist(),
                top_k=top_k,
                filters=filters
            )
            
            # 格式化结果
            similar_cases = []
            for result in results:
                metadata = result.get('metadata', {})
                similar_cases.append({
                    'campaign_id': result.get('id', 'unknown'),
                    'stock_code': metadata.get('stock_code', 'N/A'),
                    'stock_name': metadata.get('stock_name', 'N/A'),
                    'sector': metadata.get('sector', 'N/A'),
                    'start_date': metadata.get('start_date', 'N/A'),
                    'end_date': metadata.get('end_date', 'N/A'),
                    'total_return': metadata.get('total_return', 0.0),
                    'max_drawdown': metadata.get('max_drawdown', 0.0),
                    'similarity_score': result.get('distance', 0.0),
                    'duration_days': metadata.get('duration_days', 0)
                })
            
            logger.info(f"Found {len(similar_cases)} similar cases")
            return similar_cases
            
        except Exception as e:
            logger.error(f"Error finding similar cases: {str(e)}")
            return []
    
    def get_stage_description(self, stage: str) -> str:
        """获取阶段描述"""
        descriptions = {
            'accumulation': '吸筹期：主力资金正在低位建仓，股价相对平稳，成交量逐步放大',
            'markup': '拉升期：主力开始拉升股价，成交量明显放大，股价快速上涨',
            'distribution': '派发期：主力开始出货，股价高位震荡，成交量放大但涨幅有限',
            'observation': '观望期：无明显主力操作，股价随市场波动，成交量萎缩'
        }
        return descriptions.get(stage, '未知阶段')
    
    def get_stage_advice(self, stage: str, confidence: float) -> str:
        """获取阶段建议"""
        if confidence < self.confidence_threshold:
            return "置信度较低，建议谨慎操作或使用桥接增强模式获取更详细分析"
        
        advice_map = {
            'accumulation': '建议关注，可考虑逐步建仓，但需耐心等待拉升信号',
            'markup': '建议持有或适当加仓，但要注意控制仓位，设置止盈点',
            'distribution': '建议逐步减仓，避免高位套牢，保护利润',
            'observation': '建议保持观望，等待明确的战役信号出现'
        }
        return advice_map.get(stage, '请谨慎操作')
    
    def _fallback_analysis(
        self,
        stock_code: str,
        stock_name: str,
        stock_data: pd.DataFrame,
        recent_features: np.ndarray,
        data_completeness: float,
        start_time: datetime
    ) -> StageAnalysis:
        """
        后备分析方法（基于规则的简单分析）
        当HMM模型不可用时使用
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            stock_data: 股票数据
            recent_features: 最近的特征数据
            data_completeness: 数据完整性
            start_time: 开始时间
        
        Returns:
            StageAnalysis: 阶段分析结果
        """
        logger.info(f"Using fallback rule-based analysis for {stock_code}")
        
        # 使用简单规则判断阶段
        # 基于价格和成交量的变化
        recent_data = stock_data.iloc[-self.lookback_days:]
        
        # 计算价格变化率
        price_change = (recent_data['close'].iloc[-1] - recent_data['close'].iloc[0]) / recent_data['close'].iloc[0]
        
        # 计算成交量变化
        volume_ratio = recent_data['volume'].iloc[-5:].mean() / recent_data['volume'].iloc[:-5].mean()
        
        # 简单规则判断
        if price_change > 0.1 and volume_ratio > 1.2:
            current_stage = 'markup'  # 拉升期
            confidence = 0.65
        elif price_change < -0.05 and volume_ratio > 1.1:
            current_stage = 'distribution'  # 派发期
            confidence = 0.60
        elif abs(price_change) < 0.05 and volume_ratio < 0.9:
            current_stage = 'accumulation'  # 吸筹期
            confidence = 0.55
        else:
            current_stage = 'observation'  # 观望期
            confidence = 0.50
        
        # 提取关键特征（使用最简单的指标）
        key_features = {
            '价格变化率': float(price_change),
            '成交量比': float(volume_ratio),
            '最新收盘价': float(recent_data['close'].iloc[-1])
        }
        
        feature_importance = {
            '价格变化率': 0.8,
            '成交量比': 0.6,
            '最新收盘价': 0.4
        }
        
        # 构建分析结果
        analysis_duration = (datetime.now() - start_time).total_seconds()
        
        analysis = StageAnalysis(
            stock_code=stock_code,
            stock_name=stock_name,
            analysis_date=datetime.now().strftime('%Y-%m-%d'),
            current_stage=current_stage,
            confidence=confidence,
            key_features=key_features,
            feature_importance=feature_importance,
            similar_cases=[],  # 后备模式不查询相似案例
            should_use_bridge=True,  # 建议使用桥接增强
            bridge_reason="HMM模型不可用，使用简单规则分析，建议使用桥接增强获取更准确的结果",
            data_completeness=data_completeness,
            analysis_duration=analysis_duration
        )
        
        logger.info(
            f"Fallback analysis completed for {stock_code}: "
            f"stage={current_stage}, confidence={confidence:.3f}"
        )
        
        return analysis
