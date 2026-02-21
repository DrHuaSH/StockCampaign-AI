"""
战役识别引擎 - 基于隐马尔可夫模型（HMM）
识别股票的完整战役周期：吸筹-拉升-派发
"""

import numpy as np
import pandas as pd
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import json
import pickle
import os

from src.utils.log_manager import LogManager

logger = LogManager().get_logger(__name__)


@dataclass
class Campaign:
    """战役周期数据模型"""
    
    # 基本信息
    campaign_id: str
    stock_code: str
    stock_name: str
    sector: str
    
    # 时间范围
    start_date: str
    end_date: str
    duration_days: int
    
    # 阶段信息
    stages: List[str]  # ['accumulation', 'markup', 'distribution']
    stage_dates: List[Tuple[str, str]]  # 每个阶段的起止日期
    stage_durations: List[int]  # 每个阶段的持续天数
    
    # 收益指标
    total_return: float  # 总收益率
    stage_returns: List[float]  # 各阶段收益率
    max_drawdown: float  # 最大回撤
    sharpe_ratio: float  # 夏普比率
    
    # 特征数据
    features: np.ndarray  # 70维特征向量
    feature_names: List[str]
    
    # A股特色指标
    limit_up_count: int  # 涨停次数
    consecutive_limit_up: int  # 最大连板数
    avg_volume_ratio: float  # 平均量比
    main_fund_net_inflow: float  # 主力资金净流入
    north_fund_net_inflow: float  # 北向资金净流入
    
    # 置信度
    confidence: float  # 识别置信度 (0-1)
    
    # 元数据
    created_at: str
    updated_at: str
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['features'] = self.features.tolist()
        return data
    
    def to_json(self) -> str:
        """序列化为JSON"""
        data = self.to_dict()
        return json.dumps(data, ensure_ascii=False)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'Campaign':
        """
        从JSON反序列化
        
        Args:
            json_str: JSON字符串
        
        Returns:
            Campaign对象
        
        Raises:
            ValueError: 数据格式错误或必填字段缺失
        """
        try:
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON format: {str(e)}")
        
        # 验证必填字段
        required_fields = [
            'campaign_id', 'stock_code', 'stock_name', 'sector',
            'start_date', 'end_date', 'duration_days',
            'stages', 'stage_dates', 'stage_durations',
            'total_return', 'stage_returns', 'max_drawdown', 'sharpe_ratio',
            'features', 'feature_names',
            'limit_up_count', 'consecutive_limit_up', 'avg_volume_ratio',
            'main_fund_net_inflow', 'north_fund_net_inflow',
            'confidence', 'created_at', 'updated_at'
        ]
        
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            raise ValueError(f"Missing required fields: {', '.join(missing_fields)}")
        
        # 验证数据类型
        try:
            # 转换features为numpy数组
            if isinstance(data['features'], list):
                data['features'] = np.array(data['features'])
            elif not isinstance(data['features'], np.ndarray):
                raise ValueError("features must be a list or numpy array")
            
            # 验证数值范围
            if not 0 <= data['confidence'] <= 1:
                raise ValueError("confidence must be between 0 and 1")
            
            if data['duration_days'] < 0:
                raise ValueError("duration_days must be non-negative")
            
            # 验证列表长度一致性
            if len(data['stages']) != len(data['stage_dates']) or \
               len(data['stages']) != len(data['stage_durations']) or \
               len(data['stages']) != len(data['stage_returns']):
                raise ValueError("stages, stage_dates, stage_durations, and stage_returns must have the same length")
            
        except (TypeError, KeyError) as e:
            raise ValueError(f"Data type validation failed: {str(e)}")
        
        return cls(**data)
    
    def validate(self) -> bool:
        """
        验证Campaign对象的数据完整性
        
        Returns:
            是否验证通过
        
        Raises:
            ValueError: 验证失败时抛出异常
        """
        # 验证基本字段
        if not self.campaign_id or not self.stock_code:
            raise ValueError("campaign_id and stock_code are required")
        
        # 验证日期格式
        try:
            datetime.strptime(self.start_date, '%Y-%m-%d')
            datetime.strptime(self.end_date, '%Y-%m-%d')
        except ValueError:
            raise ValueError("Invalid date format, expected YYYY-MM-DD")
        
        # 验证数值范围
        if not 0 <= self.confidence <= 1:
            raise ValueError("confidence must be between 0 and 1")
        
        if self.duration_days < 0:
            raise ValueError("duration_days must be non-negative")
        
        # 验证特征向量
        if not isinstance(self.features, np.ndarray):
            raise ValueError("features must be a numpy array")
        
        if len(self.features.shape) != 1:
            raise ValueError("features must be a 1D array")
        
        # 验证列表长度一致性
        if len(self.stages) != len(self.stage_dates) or \
           len(self.stages) != len(self.stage_durations) or \
           len(self.stages) != len(self.stage_returns):
            raise ValueError("stages, stage_dates, stage_durations, and stage_returns must have the same length")
        
        return True


class CampaignHMM:
    """战役识别引擎 - 4状态HMM模型"""
    
    # 状态定义
    STATE_ACCUMULATION = 0  # 吸筹期
    STATE_MARKUP = 1  # 拉升期
    STATE_DISTRIBUTION = 2  # 派发期
    STATE_OBSERVATION = 3  # 观望期
    
    STATE_NAMES = {
        0: 'accumulation',
        1: 'markup',
        2: 'distribution',
        3: 'observation'
    }
    
    def __init__(self, n_states: int = 4, n_iter: int = 100):
        """
        初始化HMM模型
        
        Args:
            n_states: 状态数量（默认4：吸筹/拉升/派发/观望）
            n_iter: EM算法迭代次数
        """
        self.n_states = n_states
        self.n_iter = n_iter
        
        # 初始化状态转移矩阵（基于A股经验）
        self.transition_matrix = np.array([
            [0.7, 0.2, 0.0, 0.1],  # 吸筹 -> [吸筹, 拉升, 派发, 观望]
            [0.0, 0.6, 0.3, 0.1],  # 拉升 -> [吸筹, 拉升, 派发, 观望]
            [0.0, 0.0, 0.5, 0.5],  # 派发 -> [吸筹, 拉升, 派发, 观望]
            [0.3, 0.1, 0.0, 0.6]   # 观望 -> [吸筹, 拉升, 派发, 观望]
        ])
        
        # 初始状态概率
        self.start_prob = np.array([0.4, 0.1, 0.1, 0.4])
        
        # HMM模型（使用hmmlearn库）
        self.model = None
        self.is_trained = False
        
        logger.info(f"CampaignHMM initialized with {n_states} states, {n_iter} iterations")
    
    def fit(self, features: np.ndarray, lengths: List[int]) -> None:
        """
        训练HMM模型
        
        Args:
            features: 特征矩阵 (n_samples, n_features)
            lengths: 每个序列的长度列表
        """
        try:
            from hmmlearn import hmm
            
            logger.info(f"Training HMM model with {len(lengths)} sequences")
            
            # 创建高斯HMM模型
            self.model = hmm.GaussianHMM(
                n_components=self.n_states,
                covariance_type="diag",
                n_iter=self.n_iter,
                random_state=42
            )
            
            # 设置初始参数
            self.model.startprob_ = self.start_prob
            self.model.transmat_ = self.transition_matrix
            
            # 训练模型
            self.model.fit(features, lengths)
            
            self.is_trained = True
            logger.info("HMM model training completed")
            
            # 记录训练后的参数
            logger.info(f"Final log likelihood: {self.model.score(features, lengths)}")
            
        except ImportError:
            logger.error("hmmlearn not installed. Install with: pip install hmmlearn")
            raise
        except Exception as e:
            logger.error(f"Error training HMM model: {str(e)}")
            raise
    
    def predict_states(
        self,
        features: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        预测状态序列（使用Viterbi算法）
        
        Args:
            features: 特征矩阵 (n_samples, n_features)
        
        Returns:
            states: 状态序列 (n_samples,)
            probabilities: 状态概率矩阵 (n_samples, n_states)
        """
        if not self.is_trained:
            raise RuntimeError("Model not trained. Call fit() first.")
        
        try:
            # 使用Viterbi算法预测最优状态序列
            states = self.model.predict(features)
            
            # 计算每个状态的概率分布
            probabilities = self.model.predict_proba(features)
            
            logger.info(f"Predicted states for {len(states)} samples")
            
            return states, probabilities
            
        except Exception as e:
            logger.error(f"Error predicting states: {str(e)}")
            raise
    
    def extract_campaigns(
        self,
        states: np.ndarray,
        dates: List[str],
        prices: pd.DataFrame,
        features: np.ndarray,
        stock_code: str,
        stock_name: str = "",
        sector: str = "Unknown",
        min_duration: int = 20
    ) -> List[Campaign]:
        """
        从状态序列中提取完整战役周期
        
        Args:
            states: 状态序列
            dates: 日期列表
            prices: 价格数据（包含open, high, low, close）
            features: 特征矩阵
            stock_code: 股票代码
            stock_name: 股票名称
            sector: 所属板块
            min_duration: 最小战役持续时间（交易日）
        
        Returns:
            campaigns: 完整战役列表
        """
        campaigns = []
        
        # 识别完整战役序列（吸筹→拉升→派发）
        i = 0
        while i < len(states) - min_duration:
            # 寻找吸筹期开始
            if states[i] == self.STATE_ACCUMULATION:
                campaign_start = i
                
                # 寻找拉升期
                markup_start = None
                for j in range(i + 1, min(i + 100, len(states))):
                    if states[j] == self.STATE_MARKUP:
                        markup_start = j
                        break
                
                if markup_start is None:
                    i += 1
                    continue
                
                # 寻找派发期
                distribution_start = None
                for k in range(markup_start + 1, min(markup_start + 100, len(states))):
                    if states[k] == self.STATE_DISTRIBUTION:
                        distribution_start = k
                        break
                
                if distribution_start is None:
                    i = markup_start + 1
                    continue
                
                # 找到派发期结束
                campaign_end = distribution_start
                for m in range(distribution_start + 1, min(distribution_start + 50, len(states))):
                    if states[m] != self.STATE_DISTRIBUTION:
                        campaign_end = m - 1
                        break
                else:
                    campaign_end = min(distribution_start + 50, len(states) - 1)
                
                # 检查战役持续时间
                duration = campaign_end - campaign_start + 1
                if duration >= min_duration:
                    # 创建战役对象
                    campaign = self._create_campaign(
                        campaign_start, campaign_end,
                        markup_start, distribution_start,
                        states, dates, prices, features,
                        stock_code, stock_name, sector
                    )
                    
                    if campaign is not None:
                        campaigns.append(campaign)
                        logger.info(
                            f"Found campaign: {campaign.start_date} to {campaign.end_date}, "
                            f"duration: {campaign.duration_days} days, "
                            f"return: {campaign.total_return:.2%}"
                        )
                
                i = campaign_end + 1
            else:
                i += 1
        
        logger.info(f"Extracted {len(campaigns)} campaigns from {len(states)} samples")
        return campaigns
    
    def _create_campaign(
        self,
        start_idx: int,
        end_idx: int,
        markup_idx: int,
        distribution_idx: int,
        states: np.ndarray,
        dates: List[str],
        prices: pd.DataFrame,
        features: np.ndarray,
        stock_code: str,
        stock_name: str,
        sector: str
    ) -> Optional[Campaign]:
        """创建战役对象"""
        
        try:
            # 阶段信息
            stages = ['accumulation', 'markup', 'distribution']
            stage_dates = [
                (dates[start_idx], dates[markup_idx - 1]),
                (dates[markup_idx], dates[distribution_idx - 1]),
                (dates[distribution_idx], dates[end_idx])
            ]
            stage_durations = [
                markup_idx - start_idx,
                distribution_idx - markup_idx,
                end_idx - distribution_idx + 1
            ]
            
            # 计算收益率
            start_price = prices.iloc[start_idx]['close']
            end_price = prices.iloc[end_idx]['close']
            total_return = (end_price - start_price) / start_price
            
            # 各阶段收益率
            stage_returns = [
                (prices.iloc[markup_idx - 1]['close'] - start_price) / start_price,
                (prices.iloc[distribution_idx - 1]['close'] - prices.iloc[markup_idx]['close']) / prices.iloc[markup_idx]['close'],
                (end_price - prices.iloc[distribution_idx]['close']) / prices.iloc[distribution_idx]['close']
            ]
            
            # 计算最大回撤
            campaign_prices = prices.iloc[start_idx:end_idx + 1]['close']
            cummax = campaign_prices.cummax()
            drawdown = (campaign_prices - cummax) / cummax
            max_drawdown = drawdown.min()
            
            # 计算夏普比率（简化）
            returns = campaign_prices.pct_change().dropna()
            if len(returns) > 0 and returns.std() > 0:
                sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252)
            else:
                sharpe_ratio = 0.0
            
            # 提取特征向量（使用战役期间的平均特征）
            campaign_features = features[start_idx:end_idx + 1].mean(axis=0)
            
            # A股特色指标
            campaign_data = prices.iloc[start_idx:end_idx + 1]
            limit_up_count = campaign_data.get('limit_up', pd.Series([False] * len(campaign_data))).sum()
            
            # 连续涨停
            consecutive_limit_up = 0
            if 'limit_up' in campaign_data.columns:
                max_consecutive = 0
                current_consecutive = 0
                for limit_up in campaign_data['limit_up']:
                    if limit_up:
                        current_consecutive += 1
                        max_consecutive = max(max_consecutive, current_consecutive)
                    else:
                        current_consecutive = 0
                consecutive_limit_up = max_consecutive
            
            # 平均量比
            avg_volume_ratio = campaign_data['volume'].mean() / campaign_data['volume'].rolling(5).mean().mean()
            
            # 资金流向
            main_fund_net_inflow = campaign_data.get('main_fund_flow', pd.Series([0] * len(campaign_data))).sum()
            north_fund_net_inflow = campaign_data.get('north_fund_flow', pd.Series([0] * len(campaign_data))).sum()
            
            # 计算置信度（基于状态概率的平均值）
            confidence = 0.75  # 简化实现，后续可以基于状态概率计算
            
            # 生成唯一ID
            campaign_id = f"{stock_code}_{dates[start_idx]}_{dates[end_idx]}"
            
            # 创建Campaign对象
            campaign = Campaign(
                campaign_id=campaign_id,
                stock_code=stock_code,
                stock_name=stock_name,
                sector=sector,
                start_date=dates[start_idx],
                end_date=dates[end_idx],
                duration_days=end_idx - start_idx + 1,
                stages=stages,
                stage_dates=stage_dates,
                stage_durations=stage_durations,
                total_return=total_return,
                stage_returns=stage_returns,
                max_drawdown=max_drawdown,
                sharpe_ratio=sharpe_ratio,
                features=campaign_features,
                feature_names=[],  # 后续填充
                limit_up_count=int(limit_up_count),
                consecutive_limit_up=consecutive_limit_up,
                avg_volume_ratio=float(avg_volume_ratio),
                main_fund_net_inflow=float(main_fund_net_inflow),
                north_fund_net_inflow=float(north_fund_net_inflow),
                confidence=confidence,
                created_at=datetime.now().isoformat(),
                updated_at=datetime.now().isoformat()
            )
            
            return campaign
            
        except Exception as e:
            logger.error(f"Error creating campaign: {str(e)}")
            return None

    
    def update_model(
        self,
        new_features: np.ndarray,
        new_lengths: List[int]
    ) -> None:
        """
        增量更新模型（用于自我进化）
        
        Args:
            new_features: 新特征数据
            new_lengths: 新序列长度
        """
        if not self.is_trained:
            logger.warning("Model not trained yet, performing initial training")
            self.fit(new_features, new_lengths)
            return
        
        try:
            logger.info(f"Updating model with {len(new_lengths)} new sequences")
            
            # 保存旧模型作为备份
            old_transmat = self.model.transmat_.copy()
            old_means = self.model.means_.copy()
            old_covars = self.model.covars_.copy()
            
            # 使用新数据进行增量训练
            # 注意：hmmlearn不直接支持增量学习，这里使用部分拟合
            self.model.fit(new_features, new_lengths)
            
            # 可以选择性地混合旧参数和新参数
            # 这里使用简单的加权平均
            alpha = 0.7  # 旧模型权重
            self.model.transmat_ = alpha * old_transmat + (1 - alpha) * self.model.transmat_
            
            logger.info("Model updated successfully")
            
        except Exception as e:
            logger.error(f"Error updating model: {str(e)}")
            # 回滚到旧参数
            self.model.transmat_ = old_transmat
            self.model.means_ = old_means
            self.model.covars_ = old_covars
            raise
    
    def save_model(self, filepath: str) -> None:
        """
        保存模型到文件
        
        Args:
            filepath: 保存路径
        """
        if not self.is_trained:
            logger.warning("Model not trained, nothing to save")
            return
        
        try:
            # 创建目录
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            # 保存模型参数
            model_data = {
                'n_states': self.n_states,
                'n_iter': self.n_iter,
                'transition_matrix': self.transition_matrix,
                'start_prob': self.start_prob,
                'model': self.model,
                'is_trained': self.is_trained
            }
            
            with open(filepath, 'wb') as f:
                pickle.dump(model_data, f)
            
            logger.info(f"Model saved to {filepath}")
            
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            raise
    
    def load_model(self, filepath: str) -> None:
        """
        从文件加载模型
        
        Args:
            filepath: 模型文件路径
        """
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.n_states = model_data['n_states']
            self.n_iter = model_data['n_iter']
            self.transition_matrix = model_data['transition_matrix']
            self.start_prob = model_data['start_prob']
            self.model = model_data['model']
            self.is_trained = model_data['is_trained']
            
            logger.info(f"Model loaded from {filepath}")
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise
    
    def get_state_name(self, state_id: int) -> str:
        """获取状态名称"""
        return self.STATE_NAMES.get(state_id, 'unknown')
    
    def get_transition_probability(self, from_state: int, to_state: int) -> float:
        """获取状态转移概率"""
        if self.is_trained:
            return self.model.transmat_[from_state, to_state]
        else:
            return self.transition_matrix[from_state, to_state]
    
    def analyze_current_stage(
        self,
        features: np.ndarray,
        window: int = 20
    ) -> Dict[str, Any]:
        """
        分析当前阶段（最近N个交易日）
        
        Args:
            features: 特征矩阵
            window: 分析窗口（交易日数）
        
        Returns:
            包含当前阶段、置信度、关键依据的字典
        """
        if not self.is_trained:
            raise RuntimeError("Model not trained. Call fit() first.")
        
        # 取最近window个交易日的数据
        recent_features = features[-window:]
        
        # 预测状态
        states, probabilities = self.predict_states(recent_features)
        
        # 当前状态（最后一个）
        current_state = states[-1]
        current_state_name = self.get_state_name(current_state)
        
        # 置信度（当前状态的概率）
        confidence = probabilities[-1, current_state]
        
        # 状态分布（最近window天）
        state_distribution = {
            self.get_state_name(i): np.sum(states == i) / len(states)
            for i in range(self.n_states)
        }
        
        # 趋势判断（状态是否在变化）
        if len(states) >= 5:
            recent_states = states[-5:]
            is_stable = len(set(recent_states)) == 1
        else:
            is_stable = True
        
        result = {
            'current_stage': current_state_name,
            'confidence': float(confidence),
            'state_distribution': state_distribution,
            'is_stable': is_stable,
            'recent_states': [self.get_state_name(s) for s in states[-5:]],
            'state_probabilities': probabilities[-1].tolist()
        }
        
        return result
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        info = {
            'n_states': self.n_states,
            'n_iter': self.n_iter,
            'is_trained': self.is_trained,
            'state_names': self.STATE_NAMES
        }
        
        if self.is_trained:
            info['transition_matrix'] = self.model.transmat_.tolist()
            info['start_prob'] = self.model.startprob_.tolist()
            info['n_features'] = self.model.n_features
        
        return info
