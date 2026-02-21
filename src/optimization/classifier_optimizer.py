"""
TaskClassifier权重优化器

优化TaskClassifier的5维度评分权重
"""

from typing import Dict, Any, List
import numpy as np
from .parameter_optimizer import ParameterOptimizer


class ClassifierOptimizer(ParameterOptimizer):
    """
    TaskClassifier权重优化器
    
    基于历史决策质量反馈优化5维度权重
    """
    
    def __init__(
        self,
        classifier,
        decision_history: List[Dict[str, Any]],
        n_trials: int = 50,
        optimization_method: str = 'bayesian'
    ):
        """
        初始化分类器优化器
        
        Args:
            classifier: TaskClassifier实例
            decision_history: 历史决策记录列表
            n_trials: 优化试验次数
            optimization_method: 优化方法
        """
        super().__init__(
            name="TaskClassifier权重优化器",
            optimization_method=optimization_method,
            n_trials=n_trials
        )
        
        self.classifier = classifier
        self.decision_history = decision_history
    
    def define_search_space(self, trial) -> Dict[str, Any]:
        """
        定义权重搜索空间
        
        5个维度的权重,总和为1.0
        
        Args:
            trial: Optuna trial对象
            
        Returns:
            权重字典
        """
        if trial is not None:
            # 贝叶斯优化
            # 使用Dirichlet分布采样权重(保证总和为1)
            w1 = trial.suggest_float('data_completeness_weight', 0.1, 0.4)
            w2 = trial.suggest_float('historical_experience_weight', 0.1, 0.4)
            w3 = trial.suggest_float('signal_consistency_weight', 0.1, 0.4)
            w4 = trial.suggest_float('model_capability_weight', 0.1, 0.4)
            
            # 最后一个权重由其他权重决定
            total = w1 + w2 + w3 + w4
            w5 = max(0.05, 1.0 - total)  # 确保至少有5%
            
            # 归一化
            total_with_w5 = w1 + w2 + w3 + w4 + w5
            
            weights = {
                'data_completeness_weight': w1 / total_with_w5,
                'historical_experience_weight': w2 / total_with_w5,
                'signal_consistency_weight': w3 / total_with_w5,
                'model_capability_weight': w4 / total_with_w5,
                'task_complexity_weight': w5 / total_with_w5,
            }
        else:
            # 网格搜索 - 使用当前权重
            weights = self.get_current_parameters()
        
        return weights
    
    def objective_function(self, params: Dict[str, Any]) -> float:
        """
        目标函数 - 评估权重的决策质量
        
        基于历史决策的准确性评分
        
        Args:
            params: 权重字典
            
        Returns:
            决策准确率(0-1之间)
        """
        if not self.decision_history:
            return 0.0
        
        # 临时应用权重
        old_weights = self.get_current_parameters()
        self.apply_parameters(params)
        
        # 评估历史决策
        correct_decisions = 0
        total_decisions = 0
        
        for decision in self.decision_history:
            # 使用新权重重新评估
            context = decision.get('context', {})
            actual_path = decision.get('actual_path')  # 实际执行的路径
            actual_quality = decision.get('quality_score', 0)  # 实际质量评分
            
            # 使用分类器重新决策
            recommendation = self.classifier.classify_task(context)
            predicted_path = recommendation.get('recommended_path')
            
            # 判断决策是否正确
            # 如果推荐路径与实际路径一致,且质量评分高,则认为决策正确
            if predicted_path == actual_path and actual_quality > 0.7:
                correct_decisions += 1
            elif predicted_path != actual_path and actual_quality < 0.5:
                # 如果推荐不同路径,但实际质量低,也算正确(避免了错误决策)
                correct_decisions += 1
            
            total_decisions += 1
        
        # 恢复旧权重
        self.apply_parameters(old_weights)
        
        accuracy = correct_decisions / total_decisions if total_decisions > 0 else 0.0
        return accuracy
    
    def apply_parameters(self, params: Dict[str, Any]) -> bool:
        """
        应用新权重到分类器
        
        Args:
            params: 权重字典
            
        Returns:
            是否应用成功
        """
        try:
            if hasattr(self.classifier, 'update_weights'):
                self.classifier.update_weights(params)
            elif hasattr(self.classifier, 'weights'):
                self.classifier.weights = params
            else:
                # 直接设置属性
                for key, value in params.items():
                    setattr(self.classifier, key, value)
            
            return True
        except Exception as e:
            print(f"应用权重失败: {e}")
            return False
    
    def get_current_parameters(self) -> Dict[str, Any]:
        """
        获取当前权重
        
        Returns:
            当前权重字典
        """
        if hasattr(self.classifier, 'get_weights'):
            return self.classifier.get_weights()
        elif hasattr(self.classifier, 'weights'):
            return self.classifier.weights.copy()
        
        # 默认权重(均匀分布)
        return {
            'data_completeness_weight': 0.25,
            'historical_experience_weight': 0.20,
            'signal_consistency_weight': 0.20,
            'model_capability_weight': 0.20,
            'task_complexity_weight': 0.15,
        }
    
    def _generate_param_grid(self) -> List[Dict[str, Any]]:
        """
        生成权重网格
        
        Returns:
            权重组合列表
        """
        grid = []
        
        # 生成一些典型的权重组合
        weight_combinations = [
            # 均衡型
            [0.25, 0.20, 0.20, 0.20, 0.15],
            # 重视数据完整性
            [0.35, 0.15, 0.20, 0.15, 0.15],
            # 重视历史经验
            [0.20, 0.30, 0.20, 0.15, 0.15],
            # 重视信号一致性
            [0.20, 0.15, 0.30, 0.20, 0.15],
            # 重视模型能力
            [0.20, 0.15, 0.20, 0.30, 0.15],
            # 重视任务复杂度
            [0.20, 0.15, 0.20, 0.15, 0.30],
        ]
        
        keys = [
            'data_completeness_weight',
            'historical_experience_weight',
            'signal_consistency_weight',
            'model_capability_weight',
            'task_complexity_weight',
        ]
        
        for weights in weight_combinations:
            grid.append(dict(zip(keys, weights)))
        
        # 添加一些随机组合
        for _ in range(min(self.n_trials - len(grid), 20)):
            # 生成随机权重
            random_weights = np.random.dirichlet([1, 1, 1, 1, 1])
            grid.append(dict(zip(keys, random_weights)))
        
        return grid
