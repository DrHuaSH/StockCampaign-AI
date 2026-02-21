"""
优化调度器

定期自动执行参数优化
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import time
from .parameter_optimizer import ParameterOptimizer, OptimizationResult


class OptimizationScheduler:
    """
    优化调度器
    
    负责定期自动优化和管理优化任务
    """
    
    def __init__(
        self,
        optimizers: List[ParameterOptimizer],
        schedule_interval_days: int = 7,
        auto_apply_threshold: float = 0.05
    ):
        """
        初始化优化调度器
        
        Args:
            optimizers: 优化器列表
            schedule_interval_days: 调度间隔(天)
            auto_apply_threshold: 自动应用阈值(性能提升百分比)
        """
        self.optimizers = optimizers
        self.schedule_interval_days = schedule_interval_days
        self.auto_apply_threshold = auto_apply_threshold
        
        self.last_optimization_time: Optional[datetime] = None
        self.optimization_results: List[OptimizationResult] = []
    
    def should_optimize(self) -> bool:
        """
        检查是否应该执行优化
        
        Returns:
            是否应该优化
        """
        if self.last_optimization_time is None:
            return True
        
        elapsed = datetime.now() - self.last_optimization_time
        return elapsed.days >= self.schedule_interval_days
    
    def run_optimization(
        self,
        verbose: bool = True,
        auto_apply: bool = False
    ) -> List[OptimizationResult]:
        """
        运行所有优化器
        
        Args:
            verbose: 是否显示详细信息
            auto_apply: 是否自动应用优化结果
            
        Returns:
            优化结果列表
        """
        if verbose:
            print(f"\n{'='*60}")
            print(f"开始定期优化")
            print(f"优化器数量: {len(self.optimizers)}")
            print(f"{'='*60}\n")
        
        results = []
        
        for i, optimizer in enumerate(self.optimizers, 1):
            if verbose:
                print(f"\n[{i}/{len(self.optimizers)}] 优化: {optimizer.name}")
            
            try:
                result = optimizer.optimize(
                    improvement_threshold=self.auto_apply_threshold,
                    verbose=verbose
                )
                
                results.append(result)
                
                # 自动应用
                if auto_apply and result.improvement_percent >= self.auto_apply_threshold * 100:
                    optimizer.apply_optimization_result(result)
                
            except Exception as e:
                print(f"优化失败: {e}")
        
        self.last_optimization_time = datetime.now()
        self.optimization_results.extend(results)
        
        if verbose:
            self._print_summary(results)
        
        return results
    
    def _print_summary(self, results: List[OptimizationResult]):
        """打印优化摘要"""
        print(f"\n{'='*60}")
        print(f"优化摘要")
        print(f"{'='*60}")
        
        for result in results:
            print(f"\n{result.optimizer_name}:")
            print(f"  旧性能: {result.old_score:.4f}")
            print(f"  新性能: {result.new_score:.4f}")
            print(f"  提升: {result.improvement:+.4f} ({result.improvement_percent:+.2f}%)")
            print(f"  耗时: {result.duration_seconds:.2f}秒")
            
            if result.applied:
                print(f"  状态: ✅ 已应用")
            elif result.improvement_percent >= self.auto_apply_threshold * 100:
                print(f"  状态: 💡 建议应用")
            else:
                print(f"  状态: ⚠️ 提升不足")
        
        print(f"\n{'='*60}\n")
    
    def get_optimization_history(self) -> List[OptimizationResult]:
        """
        获取优化历史
        
        Returns:
            优化结果列表
        """
        return self.optimization_results
    
    def manual_trigger(self, verbose: bool = True) -> List[OptimizationResult]:
        """
        手动触发优化
        
        Args:
            verbose: 是否显示详细信息
            
        Returns:
            优化结果列表
        """
        return self.run_optimization(verbose=verbose, auto_apply=False)
