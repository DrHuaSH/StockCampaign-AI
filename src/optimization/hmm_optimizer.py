"""
HMM参数优化器

优化HMM模型的状态转移概率和观测概率参数
"""

from typing import Dict, Any, Optional
import numpy as np
from .parameter_optimizer import ParameterOptimizer


class HMMOptimizer(ParameterOptimizer):
    """
    HMM参数优化器
    
    优化CampaignHMM模型的参数以提升预测准确率
    """
    
    def __init__(
        self,
        hmm_model,
        validation_data,
        n_trials: int = 30,
        optimization_method: str = 'bayesian'
    ):
        """
        初始化HMM优化器
        
        Args:
            hmm_model: CampaignHMM模型实例
            validation_data: 验证数据(用于评估性能)
            n_trials: 优化试验次数
            optimization_method: 优化方法
        """
        super().__init__(
            name="HMM参数优化器",
            optimization_method=optimization_method,
            n_trials=n_trials
        )
        
        self.hmm_model = hmm_model
        self.validation_data = validation_data
    
    def define_search_space(self, trial) -> Dict[str, Any]:
        """
        定义HMM参数搜索空间
        
        Args:
            trial: Optuna trial对象
            
        Returns:
            参数字典
        """
        if trial is not None:
            # 贝叶斯优化
            params = {
                # 状态转移概率的平滑参数
                'transition_smoothing': trial.suggest_float('transition_smoothing', 0.001, 0.1, log=True),
                
                # 观测概率的方差参数
                'observation_variance': trial.suggest_float('observation_variance', 0.1, 2.0),
                
                # 初始状态概率的平滑参数
                'start_prob_smoothing': trial.suggest_float('start_prob_smoothing', 0.001, 0.1, log=True),
                
                # 训练迭代次数
                'n_iter': trial.suggest_int('n_iter', 10, 100),
                
                # 收敛阈值
                'tol': trial.suggest_float('tol', 1e-6, 1e-2, log=True),
            }
        else:
            # 网格搜索 - 使用当前参数
            current = self.get_current_parameters()
            params = current.copy()
        
        return params
    
    def objective_function(self, params: Dict[str, Any]) -> float:
        """
        目标函数 - 评估HMM参数的预测准确率
        
        Args:
            params: HMM参数字典
            
        Returns:
            预测准确率(0-1之间)
        """
        try:
            # 临时应用参数
            self._apply_params_to_model(params)
            
            # 在验证集上评估
            accuracy = self._evaluate_on_validation_set()
            
            return accuracy
            
        except Exception as e:
            print(f"评估参数时出错: {e}")
            return 0.0
    
    def _apply_params_to_model(self, params: Dict[str, Any]):
        """应用参数到HMM模型"""
        # 这里需要根据实际的HMM模型API来实现
        # 示例实现:
        if hasattr(self.hmm_model, 'set_params'):
            self.hmm_model.set_params(**params)
    
    def _evaluate_on_validation_set(self) -> float:
        """在验证集上评估模型性能"""
        if self.validation_data is None:
            return 0.0
        
        correct = 0
        total = 0
        
        for data in self.validation_data:
            # 预测
            predicted = self.hmm_model.predict_states(data['features'])
            actual = data['labels']
            
            # 计算准确率
            correct += np.sum(predicted == actual)
            total += len(actual)
        
        accuracy = correct / total if total > 0 else 0.0
        return accuracy
    
    def apply_parameters(self, params: Dict[str, Any]) -> bool:
        """
        应用新参数到HMM模型
        
        Args:
            params: 参数字典
            
        Returns:
            是否应用成功
        """
        try:
            self._apply_params_to_model(params)
            return True
        except Exception as e:
            print(f"应用参数失败: {e}")
            return False
    
    def get_current_parameters(self) -> Dict[str, Any]:
        """
        获取当前HMM参数
        
        Returns:
            当前参数字典
        """
        # 这里需要根据实际的HMM模型API来实现
        # 示例实现:
        if hasattr(self.hmm_model, 'get_params'):
            return self.hmm_model.get_params()
        
        # 默认参数
        return {
            'transition_smoothing': 0.01,
            'observation_variance': 1.0,
            'start_prob_smoothing': 0.01,
            'n_iter': 50,
            'tol': 1e-4,
        }
