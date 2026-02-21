"""
特征权重优化器

优化特征在相似度计算中的权重
"""

from typing import Dict, Any, List
import numpy as np
from .parameter_optimizer import ParameterOptimizer


class FeatureOptimizer(ParameterOptimizer):
    """
    特征权重优化器
    
    基于特征重要性分析优化特征权重
    """
    
    def __init__(
        self,
        feature_engine,
        experience_db,
        validation_cases: List[Dict[str, Any]],
        n_trials: int = 40,
        optimization_method: str = 'bayesian'
    ):
        """
        初始化特征优化器
        
        Args:
            feature_engine: FeatureEngine实例
            experience_db: ExperienceDB实例
            validation_cases: 验证案例列表
            n_trials: 优化试验次数
            optimization_method: 优化方法
        """
        super().__init__(
            name="特征权重优化器",
            optimization_method=optimization_method,
            n_trials=n_trials
        )
        
        self.feature_engine = feature_engine
        self.experience_db = experience_db
        self.validation_cases = validation_cases
        
        # 特征分组
        self.feature_groups = {
            'price': list(range(0, 20)),      # 价格行为特征
            'volume': list(range(20, 32)),    # 成交量特征
            'timing': list(range(32, 42)),    # 时间节奏特征
            'chips': list(range(42, 48)),     # 筹码估算特征
            'astock': list(range(48, 70)),    # A股特色特征
        }
    
    def define_search_space(self, trial) -> Dict[str, Any]:
        """
        定义特征权重搜索空间
        
        Args:
            trial: Optuna trial对象
            
        Returns:
            特征权重字典
        """
        if trial is not None:
            # 贝叶斯优化 - 优化特征组权重
            weights = {}
            
            for group_name in self.feature_groups.keys():
                weights[f'{group_name}_weight'] = trial.suggest_float(
                    f'{group_name}_weight',
                    0.1, 0.4
                )
            
            # 归一化
            total = sum(weights.values())
            weights = {k: v / total for k, v in weights.items()}
            
        else:
            # 网格搜索 - 使用当前权重
            weights = self.get_current_parameters()
        
        return weights
    
    def objective_function(self, params: Dict[str, Any]) -> float:
        """
        目标函数 - 评估特征权重的相似度匹配质量
        
        Args:
            params: 特征权重字典
            
        Returns:
            匹配准确率(0-1之间)
        """
        if not self.validation_cases:
            return 0.0
        
        # 将组权重转换为特征权重
        feature_weights = self._group_weights_to_feature_weights(params)
        
        # 评估相似度匹配质量
        correct_matches = 0
        total_cases = 0
        
        for case in self.validation_cases:
            query_features = case['query_features']
            expected_similar = case['expected_similar']  # 期望的相似案例ID列表
            
            # 使用新权重进行相似度检索
            similar_cases = self._search_similar_with_weights(
                query_features,
                feature_weights,
                top_k=len(expected_similar)
            )
            
            # 计算匹配度
            matched = len(set(similar_cases) & set(expected_similar))
            correct_matches += matched
            total_cases += len(expected_similar)
        
        accuracy = correct_matches / total_cases if total_cases > 0 else 0.0
        return accuracy
    
    def _group_weights_to_feature_weights(
        self,
        group_weights: Dict[str, float]
    ) -> np.ndarray:
        """
        将特征组权重转换为特征权重向量
        
        Args:
            group_weights: 特征组权重字典
            
        Returns:
            特征权重向量(70维)
        """
        feature_weights = np.ones(70)
        
        for group_name, indices in self.feature_groups.items():
            weight_key = f'{group_name}_weight'
            if weight_key in group_weights:
                feature_weights[indices] = group_weights[weight_key]
        
        return feature_weights
    
    def _search_similar_with_weights(
        self,
        query_features: np.ndarray,
        feature_weights: np.ndarray,
        top_k: int = 3
    ) -> List[str]:
        """
        使用指定权重进行相似度检索
        
        Args:
            query_features: 查询特征向量
            feature_weights: 特征权重向量
            top_k: 返回前k个结果
            
        Returns:
            相似案例ID列表
        """
        # 应用权重
        weighted_features = query_features * feature_weights
        
        # 调用ExperienceDB检索
        # 这里需要根据实际的ExperienceDB API来实现
        if hasattr(self.experience_db, 'search_similar'):
            results = self.experience_db.search_similar(
                weighted_features,
                top_k=top_k
            )
            return [r['id'] for r in results]
        
        return []
    
    def apply_parameters(self, params: Dict[str, Any]) -> bool:
        """
        应用新的特征权重
        
        Args:
            params: 特征权重字典
            
        Returns:
            是否应用成功
        """
        try:
            # 转换为特征权重向量
            feature_weights = self._group_weights_to_feature_weights(params)
            
            # 应用到特征引擎
            if hasattr(self.feature_engine, 'set_feature_weights'):
                self.feature_engine.set_feature_weights(feature_weights)
            elif hasattr(self.feature_engine, 'feature_weights'):
                self.feature_engine.feature_weights = feature_weights
            
            return True
        except Exception as e:
            print(f"应用特征权重失败: {e}")
            return False
    
    def get_current_parameters(self) -> Dict[str, Any]:
        """
        获取当前特征权重
        
        Returns:
            当前特征组权重字典
        """
        # 默认权重(均匀分布)
        return {
            'price_weight': 0.25,
            'volume_weight': 0.20,
            'timing_weight': 0.15,
            'chips_weight': 0.15,
            'astock_weight': 0.25,
        }
    
    def _generate_param_grid(self) -> List[Dict[str, Any]]:
        """
        生成特征权重网格
        
        Returns:
            权重组合列表
        """
        grid = []
        
        # 生成一些典型的权重组合
        weight_combinations = [
            # 均衡型
            [0.25, 0.20, 0.15, 0.15, 0.25],
            # 重视价格
            [0.35, 0.15, 0.15, 0.10, 0.25],
            # 重视成交量
            [0.20, 0.30, 0.15, 0.10, 0.25],
            # 重视A股特色
            [0.20, 0.15, 0.10, 0.10, 0.45],
            # 重视时间节奏
            [0.20, 0.15, 0.30, 0.10, 0.25],
            # 重视筹码
            [0.20, 0.15, 0.10, 0.30, 0.25],
        ]
        
        keys = ['price_weight', 'volume_weight', 'timing_weight', 'chips_weight', 'astock_weight']
        
        for weights in weight_combinations:
            grid.append(dict(zip(keys, weights)))
        
        # 添加一些随机组合
        for _ in range(min(self.n_trials - len(grid), 20)):
            random_weights = np.random.dirichlet([1, 1, 1, 1, 1])
            grid.append(dict(zip(keys, random_weights)))
        
        return grid
    
    def analyze_feature_importance(self) -> Dict[str, float]:
        """
        分析特征重要性
        
        使用随机森林或其他方法计算特征重要性
        
        Returns:
            特征重要性字典
        """
        # 这里可以使用sklearn的RandomForestClassifier
        # 或XGBoost来计算特征重要性
        
        # 简化实现:返回当前权重
        return self.get_current_parameters()
