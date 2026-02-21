"""
预测验证器 - 自动验证预测准确性

功能:
1. 20个交易日后自动验证预测
2. 判断实际阶段
3. 计算后续收益率
4. 更新验证结果
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

from .prediction_tracker import PredictionTracker, PredictionRecord


class PredictionValidator:
    """
    预测验证器
    
    负责自动验证历史预测的准确性
    """
    
    def __init__(
        self,
        tracker: PredictionTracker,
        data_manager=None,
        stage_analyzer=None
    ):
        """
        初始化预测验证器
        
        Args:
            tracker: 预测跟踪器
            data_manager: 数据管理器(用于获取历史数据)
            stage_analyzer: 阶段分析器(用于判断实际阶段)
        """
        self.tracker = tracker
        self.data_manager = data_manager
        self.stage_analyzer = stage_analyzer
    
    def validate_prediction(
        self,
        record: PredictionRecord,
        verification_days: int = 20
    ) -> Dict[str, Any]:
        """
        验证单个预测记录
        
        Args:
            record: 预测记录
            verification_days: 验证天数(默认20个交易日)
            
        Returns:
            验证结果字典
        """
        if not self.data_manager or not self.stage_analyzer:
            raise ValueError("需要提供data_manager和stage_analyzer")
        
        # 获取预测日期后的数据
        prediction_date = datetime.strptime(record.prediction_date, "%Y-%m-%d")
        end_date = prediction_date + timedelta(days=verification_days + 30)  # 多取一些以确保有足够交易日
        
        try:
            # 获取股票数据
            df = self.data_manager.get_stock_data(
                stock_code=record.stock_code,
                start_date=record.prediction_date,
                end_date=end_date.strftime("%Y-%m-%d")
            )
            
            if df is None or len(df) < verification_days:
                return {
                    'success': False,
                    'error': f'数据不足,需要{verification_days}个交易日,实际{len(df) if df is not None else 0}个'
                }
            
            # 取前verification_days个交易日
            df_verify = df.iloc[:verification_days].copy()
            
            # 判断实际阶段
            actual_stage = self._determine_actual_stage(df_verify, record)
            
            # 计算收益率
            returns = self._calculate_returns(df)
            
            # 判断预测是否正确
            is_correct = self._is_prediction_correct(
                predicted_stage=record.predicted_stage,
                actual_stage=actual_stage,
                returns=returns
            )
            
            # 更新验证结果
            self.tracker.update_verification(
                record_id=record.id,
                actual_stage=actual_stage,
                is_correct=is_correct,
                return_5d=returns.get('5d'),
                return_10d=returns.get('10d'),
                return_20d=returns.get('20d')
            )
            
            return {
                'success': True,
                'record_id': record.id,
                'stock_code': record.stock_code,
                'predicted_stage': record.predicted_stage,
                'actual_stage': actual_stage,
                'is_correct': is_correct,
                'returns': returns
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _determine_actual_stage(
        self,
        df: pd.DataFrame,
        record: PredictionRecord
    ) -> str:
        """
        判断实际阶段
        
        Args:
            df: 验证期间的数据
            record: 预测记录
            
        Returns:
            实际阶段
        """
        if self.stage_analyzer:
            try:
                # 使用阶段分析器判断
                result = self.stage_analyzer.analyze_current_stage(
                    stock_code=record.stock_code,
                    stock_name=record.stock_name
                )
                return result.get('stage', '观望')
            except:
                pass
        
        # 简化的阶段判断逻辑(基于价格和成交量变化)
        return self._simple_stage_detection(df)
    
    def _simple_stage_detection(self, df: pd.DataFrame) -> str:
        """
        简化的阶段检测
        
        基于价格和成交量的变化模式判断阶段
        
        Args:
            df: 数据DataFrame
            
        Returns:
            阶段名称
        """
        if len(df) < 5:
            return "观望"
        
        # 计算价格变化
        price_change = (df['close'].iloc[-1] - df['close'].iloc[0]) / df['close'].iloc[0]
        
        # 计算成交量变化
        volume_ratio = df['volume'].iloc[-5:].mean() / df['volume'].iloc[:5].mean()
        
        # 计算波动率
        volatility = df['close'].pct_change().std()
        
        # 判断逻辑
        if price_change > 0.15 and volume_ratio > 1.5:
            return "拉升"
        elif price_change < -0.10 and volume_ratio > 1.3:
            return "派发"
        elif abs(price_change) < 0.05 and volume_ratio < 0.8:
            return "吸筹"
        else:
            return "观望"
    
    def _calculate_returns(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        计算不同周期的收益率
        
        Args:
            df: 数据DataFrame
            
        Returns:
            收益率字典
        """
        if len(df) == 0:
            return {}
        
        base_price = df['close'].iloc[0]
        returns = {}
        
        # 5日收益率
        if len(df) >= 5:
            returns['5d'] = (df['close'].iloc[4] - base_price) / base_price
        
        # 10日收益率
        if len(df) >= 10:
            returns['10d'] = (df['close'].iloc[9] - base_price) / base_price
        
        # 20日收益率
        if len(df) >= 20:
            returns['20d'] = (df['close'].iloc[19] - base_price) / base_price
        
        return returns
    
    def _is_prediction_correct(
        self,
        predicted_stage: str,
        actual_stage: str,
        returns: Dict[str, float]
    ) -> bool:
        """
        判断预测是否正确
        
        综合考虑阶段匹配和收益率表现
        
        Args:
            predicted_stage: 预测阶段
            actual_stage: 实际阶段
            returns: 收益率字典
            
        Returns:
            是否正确
        """
        # 阶段完全匹配
        if predicted_stage == actual_stage:
            return True
        
        # 阶段不匹配,但收益率符合预期
        return_20d = returns.get('20d', 0)
        
        if predicted_stage == "拉升" and return_20d > 0.10:
            return True
        elif predicted_stage == "派发" and return_20d < -0.05:
            return True
        elif predicted_stage == "吸筹" and abs(return_20d) < 0.05:
            return True
        
        return False
    
    def validate_batch(
        self,
        verification_days: int = 20,
        max_records: int = 100
    ) -> Dict[str, Any]:
        """
        批量验证待验证的预测
        
        Args:
            verification_days: 验证天数
            max_records: 最大验证数量
            
        Returns:
            验证结果汇总
        """
        # 获取待验证的记录
        unverified = self.tracker.get_unverified_predictions(days_ago=verification_days)
        
        if not unverified:
            return {
                'total': 0,
                'success': 0,
                'failed': 0,
                'results': []
            }
        
        # 限制数量
        records_to_verify = unverified[:max_records]
        
        results = []
        success_count = 0
        failed_count = 0
        
        for record in records_to_verify:
            result = self.validate_prediction(record, verification_days)
            results.append(result)
            
            if result['success']:
                success_count += 1
            else:
                failed_count += 1
        
        return {
            'total': len(records_to_verify),
            'success': success_count,
            'failed': failed_count,
            'results': results
        }
    
    def get_validation_summary(self) -> Dict[str, Any]:
        """
        获取验证汇总信息
        
        Returns:
            汇总信息字典
        """
        # 获取准确率统计
        stats = self.tracker.get_accuracy_stats()
        
        # 获取待验证数量
        unverified = self.tracker.get_unverified_predictions(days_ago=20)
        
        return {
            'accuracy_stats': stats,
            'pending_verification': len(unverified),
            'total_verified': stats['overall']['total'],
            'overall_accuracy': stats['overall']['accuracy']
        }
