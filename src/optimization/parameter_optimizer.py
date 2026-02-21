"""
参数优化器基类

使用贝叶斯优化(Optuna)自动优化模型参数
"""

from typing import Dict, List, Any, Optional, Callable, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import json
import numpy as np
from abc import ABC, abstractmethod

try:
    import optuna
    OPTUNA_AVAILABLE = True
except ImportError:
    OPTUNA_AVAILABLE = False
    print("警告: optuna未安装,将使用网格搜索作为备选方案")


@dataclass
class OptimizationResult:
    """优化结果数据类"""
    optimizer_name: str
    start_time: str
    end_time: str
    duration_seconds: float
    
    # 参数
    old_params: Dict[str, Any]
    new_params: Dict[str, Any]
    
    # 性能指标
    old_score: float
    new_score: float
    improvement: float
    improvement_percent: float
    
    # 优化过程
    n_trials: int
    best_trial: int
    optimization_method: str  # bayesian/grid
    
    # 验证结果
    validated: bool = False
    applied: bool = False
    rollback: bool = False
    
    # 元数据
    sample_size: int = 0
    notes: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'OptimizationResult':
        """从字典创建"""
        return cls(**data)


class ParameterOptimizer(ABC):
    """
    参数优化器基类
    
    提供贝叶斯优化和网格搜索两种优化方法
    """
    
    def __init__(
        self,
        name: str,
        optimization_method: str = 'bayesian',
        n_trials: int = 50,
        random_state: int = 42
    ):
        """
        初始化参数优化器
        
        Args:
            name: 优化器名称
            optimization_method: 优化方法(bayesian/grid)
            n_trials: 优化试验次数
            random_state: 随机种子
        """
        self.name = name
        self.optimization_method = optimization_method
        self.n_trials = n_trials
        self.random_state = random_state
        
        # 优化历史
        self.optimization_history: List[OptimizationResult] = []
        
        # 当前参数
        self.current_params: Optional[Dict[str, Any]] = None
        self.current_score: Optional[float] = None
    
    @abstractmethod
    def define_search_space(self, trial) -> Dict[str, Any]:
        """
        定义参数搜索空间
        
        Args:
            trial: Optuna trial对象(bayesian)或None(grid)
            
        Returns:
            参数字典
        """
        pass
    
    @abstractmethod
    def objective_function(self, params: Dict[str, Any]) -> float:
        """
        目标函数 - 评估参数性能
        
        Args:
            params: 参数字典
            
        Returns:
            性能分数(越高越好)
        """
        pass
    
    @abstractmethod
    def apply_parameters(self, params: Dict[str, Any]) -> bool:
        """
        应用新参数到模型
        
        Args:
            params: 参数字典
            
        Returns:
            是否应用成功
        """
        pass
    
    @abstractmethod
    def get_current_parameters(self) -> Dict[str, Any]:
        """
        获取当前参数
        
        Returns:
            当前参数字典
        """
        pass
    
    def optimize(
        self,
        improvement_threshold: float = 0.05,
        verbose: bool = True
    ) -> OptimizationResult:
        """
        执行参数优化
        
        Args:
            improvement_threshold: 性能提升阈值(默认5%)
            verbose: 是否显示详细信息
            
        Returns:
            优化结果
        """
        start_time = datetime.now()
        
        # 获取当前参数和性能
        old_params = self.get_current_parameters()
        old_score = self.objective_function(old_params)
        
        if verbose:
            print(f"\n{'='*60}")
            print(f"开始优化: {self.name}")
            print(f"优化方法: {self.optimization_method}")
            print(f"当前性能: {old_score:.4f}")
            print(f"{'='*60}\n")
        
        # 执行优化
        if self.optimization_method == 'bayesian' and OPTUNA_AVAILABLE:
            best_params, best_score, n_trials = self._bayesian_optimization(verbose)
        else:
            if self.optimization_method == 'bayesian' and not OPTUNA_AVAILABLE:
                print("警告: optuna未安装,使用网格搜索")
            best_params, best_score, n_trials = self._grid_search(verbose)
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # 计算改进
        improvement = best_score - old_score
        improvement_percent = (improvement / abs(old_score) * 100) if old_score != 0 else 0
        
        # 创建优化结果
        result = OptimizationResult(
            optimizer_name=self.name,
            start_time=start_time.strftime("%Y-%m-%d %H:%M:%S"),
            end_time=end_time.strftime("%Y-%m-%d %H:%M:%S"),
            duration_seconds=duration,
            old_params=old_params,
            new_params=best_params,
            old_score=old_score,
            new_score=best_score,
            improvement=improvement,
            improvement_percent=improvement_percent,
            n_trials=n_trials,
            best_trial=n_trials,  # 简化处理
            optimization_method=self.optimization_method
        )
        
        # 记录历史
        self.optimization_history.append(result)
        
        if verbose:
            print(f"\n{'='*60}")
            print(f"优化完成!")
            print(f"旧性能: {old_score:.4f}")
            print(f"新性能: {best_score:.4f}")
            print(f"提升: {improvement:+.4f} ({improvement_percent:+.2f}%)")
            print(f"耗时: {duration:.2f}秒")
            print(f"{'='*60}\n")
        
        # 判断是否应该应用新参数
        if improvement_percent >= improvement_threshold * 100:
            if verbose:
                print(f"✅ 性能提升超过阈值({improvement_threshold*100}%),建议应用新参数")
        else:
            if verbose:
                print(f"⚠️ 性能提升未达到阈值({improvement_threshold*100}%),不建议应用")
        
        return result
    
    def _bayesian_optimization(self, verbose: bool = True) -> Tuple[Dict[str, Any], float, int]:
        """
        贝叶斯优化
        
        Args:
            verbose: 是否显示详细信息
            
        Returns:
            (最佳参数, 最佳分数, 试验次数)
        """
        def objective(trial):
            params = self.define_search_space(trial)
            score = self.objective_function(params)
            return score
        
        # 创建study
        study = optuna.create_study(
            direction='maximize',
            sampler=optuna.samplers.TPESampler(seed=self.random_state)
        )
        
        # 优化
        if verbose:
            study.optimize(objective, n_trials=self.n_trials, show_progress_bar=True)
        else:
            study.optimize(objective, n_trials=self.n_trials, show_progress_bar=False)
        
        # 获取最佳参数
        best_params = study.best_params
        best_score = study.best_value
        
        return best_params, best_score, len(study.trials)
    
    def _grid_search(self, verbose: bool = True) -> Tuple[Dict[str, Any], float, int]:
        """
        网格搜索(备选方案)
        
        Args:
            verbose: 是否显示详细信息
            
        Returns:
            (最佳参数, 最佳分数, 试验次数)
        """
        # 生成参数网格
        param_grid = self._generate_param_grid()
        
        best_params = None
        best_score = float('-inf')
        n_trials = 0
        
        if verbose:
            print(f"网格搜索: {len(param_grid)}个参数组合")
        
        for params in param_grid:
            score = self.objective_function(params)
            n_trials += 1
            
            if score > best_score:
                best_score = score
                best_params = params
            
            if verbose and n_trials % 10 == 0:
                print(f"已测试 {n_trials}/{len(param_grid)} 组合, 当前最佳: {best_score:.4f}")
        
        return best_params, best_score, n_trials
    
    def _generate_param_grid(self) -> List[Dict[str, Any]]:
        """
        生成参数网格
        
        Returns:
            参数组合列表
        """
        # 子类可以重写此方法
        # 默认返回当前参数的小范围变化
        current = self.get_current_parameters()
        
        grid = []
        for i in range(min(self.n_trials, 20)):  # 限制网格大小
            params = current.copy()
            # 添加随机扰动
            for key, value in params.items():
                if isinstance(value, (int, float)):
                    noise = np.random.randn() * abs(value) * 0.1
                    params[key] = type(value)(value + noise)
            grid.append(params)
        
        return grid
    
    def validate_parameters(
        self,
        params: Dict[str, Any],
        validation_data: Any = None
    ) -> Tuple[bool, float]:
        """
        在验证集上验证参数
        
        Args:
            params: 参数字典
            validation_data: 验证数据
            
        Returns:
            (是否通过验证, 验证分数)
        """
        # 临时应用参数
        old_params = self.get_current_parameters()
        self.apply_parameters(params)
        
        # 评估性能
        score = self.objective_function(params)
        
        # 恢复旧参数
        self.apply_parameters(old_params)
        
        # 判断是否通过验证
        old_score = self.objective_function(old_params)
        passed = score > old_score
        
        return passed, score
    
    def apply_optimization_result(
        self,
        result: OptimizationResult,
        force: bool = False
    ) -> bool:
        """
        应用优化结果
        
        Args:
            result: 优化结果
            force: 是否强制应用(忽略性能提升检查)
            
        Returns:
            是否应用成功
        """
        if not force and result.improvement_percent < 5:
            print(f"⚠️ 性能提升不足5%,不建议应用")
            return False
        
        success = self.apply_parameters(result.new_params)
        
        if success:
            result.applied = True
            self.current_params = result.new_params
            self.current_score = result.new_score
            print(f"✅ 新参数已应用")
        else:
            print(f"❌ 应用新参数失败")
        
        return success
    
    def rollback(self, result: OptimizationResult) -> bool:
        """
        回滚到旧参数
        
        Args:
            result: 优化结果
            
        Returns:
            是否回滚成功
        """
        success = self.apply_parameters(result.old_params)
        
        if success:
            result.rollback = True
            result.applied = False
            self.current_params = result.old_params
            self.current_score = result.old_score
            print(f"✅ 已回滚到旧参数")
        else:
            print(f"❌ 回滚失败")
        
        return success
    
    def get_optimization_history(self) -> List[OptimizationResult]:
        """
        获取优化历史
        
        Returns:
            优化结果列表
        """
        return self.optimization_history
    
    def save_history(self, path: str) -> bool:
        """
        保存优化历史到文件
        
        Args:
            path: 文件路径
            
        Returns:
            是否保存成功
        """
        try:
            history_data = [result.to_dict() for result in self.optimization_history]
            
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(history_data, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"保存历史失败: {e}")
            return False
    
    def load_history(self, path: str) -> bool:
        """
        从文件加载优化历史
        
        Args:
            path: 文件路径
            
        Returns:
            是否加载成功
        """
        try:
            with open(path, 'r', encoding='utf-8') as f:
                history_data = json.load(f)
            
            self.optimization_history = [
                OptimizationResult.from_dict(data)
                for data in history_data
            ]
            
            return True
        except Exception as e:
            print(f"加载历史失败: {e}")
            return False
