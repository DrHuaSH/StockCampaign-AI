"""
预测质量报告生成器

功能:
1. 生成月度预测质量报告
2. 准确率趋势分析
3. 错误案例分析
4. 改进建议生成
5. 低准确率警告
"""

from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import json

from .prediction_tracker import PredictionTracker, PredictionRecord


class QualityReporter:
    """
    预测质量报告生成器
    
    负责生成预测质量报告、趋势分析和警告
    """
    
    def __init__(
        self,
        tracker: PredictionTracker,
        accuracy_threshold: float = 0.60
    ):
        """
        初始化质量报告生成器
        
        Args:
            tracker: 预测跟踪器
            accuracy_threshold: 准确率警告阈值(默认60%)
        """
        self.tracker = tracker
        self.accuracy_threshold = accuracy_threshold
    
    def generate_monthly_report(
        self,
        year: int,
        month: int
    ) -> Dict[str, Any]:
        """
        生成月度预测质量报告
        
        Args:
            year: 年份
            month: 月份
            
        Returns:
            月度报告字典
        """
        # 计算月份的起止日期
        start_date = f"{year}-{month:02d}-01"
        
        if month == 12:
            end_year = year + 1
            end_month = 1
        else:
            end_year = year
            end_month = month + 1
        end_date = f"{end_year}-{end_month:02d}-01"
        
        # 获取该月的准确率统计
        stats = self.tracker.get_accuracy_stats(
            start_date=start_date,
            end_date=end_date
        )
        
        # 获取该月的所有预测记录
        records = self._get_records_in_period(start_date, end_date)
        
        # 分析错误案例
        error_analysis = self._analyze_errors(records)
        
        # 生成改进建议
        suggestions = self._generate_suggestions(stats, error_analysis)
        
        # 检查是否需要警告
        warnings = self._check_warnings(stats)
        
        return {
            'period': f"{year}年{month}月",
            'start_date': start_date,
            'end_date': end_date,
            'statistics': stats,
            'error_analysis': error_analysis,
            'suggestions': suggestions,
            'warnings': warnings,
            'generated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def generate_trend_report(
        self,
        months: int = 6
    ) -> Dict[str, Any]:
        """
        生成准确率趋势报告
        
        Args:
            months: 分析最近几个月(默认6个月)
            
        Returns:
            趋势报告字典
        """
        now = datetime.now()
        monthly_stats = []
        
        for i in range(months):
            # 计算月份
            target_date = now - timedelta(days=30 * i)
            year = target_date.year
            month = target_date.month
            
            # 获取该月统计
            report = self.generate_monthly_report(year, month)
            monthly_stats.append({
                'period': report['period'],
                'accuracy': report['statistics']['overall']['accuracy'],
                'total': report['statistics']['overall']['total'],
                'correct': report['statistics']['overall']['correct']
            })
        
        # 反转顺序(从旧到新)
        monthly_stats.reverse()
        
        # 计算趋势
        trend = self._calculate_trend(monthly_stats)
        
        return {
            'months': months,
            'monthly_stats': monthly_stats,
            'trend': trend,
            'generated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def _get_records_in_period(
        self,
        start_date: str,
        end_date: str
    ) -> List[PredictionRecord]:
        """
        获取指定时间段的预测记录
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            预测记录列表
        """
        import sqlite3
        
        conn = sqlite3.connect(self.tracker.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM prediction_records
                WHERE prediction_date >= ? AND prediction_date < ?
                AND verified = 1
                ORDER BY prediction_date DESC
            """, (start_date, end_date))
            
            rows = cursor.fetchall()
            return [PredictionRecord(**dict(row)) for row in rows]
            
        finally:
            conn.close()
    
    def _analyze_errors(
        self,
        records: List[PredictionRecord]
    ) -> Dict[str, Any]:
        """
        分析错误案例
        
        Args:
            records: 预测记录列表
            
        Returns:
            错误分析结果
        """
        # 筛选错误记录
        errors = [r for r in records if not r.is_correct]
        
        if not errors:
            return {
                'total_errors': 0,
                'error_patterns': {},
                'top_error_cases': []
            }
        
        # 分析错误模式
        error_patterns = defaultdict(int)
        for error in errors:
            pattern = f"{error.predicted_stage} → {error.actual_stage}"
            error_patterns[pattern] += 1
        
        # 找出最常见的错误模式
        sorted_patterns = sorted(
            error_patterns.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        # 找出最严重的错误案例(置信度高但预测错误)
        top_errors = sorted(
            errors,
            key=lambda x: x.confidence,
            reverse=True
        )[:5]
        
        top_error_cases = [
            {
                'stock_code': e.stock_code,
                'stock_name': e.stock_name,
                'predicted_stage': e.predicted_stage,
                'actual_stage': e.actual_stage,
                'confidence': e.confidence,
                'return_20d': e.return_20d
            }
            for e in top_errors
        ]
        
        return {
            'total_errors': len(errors),
            'error_rate': len(errors) / len(records) if records else 0,
            'error_patterns': dict(sorted_patterns),
            'top_error_cases': top_error_cases
        }
    
    def _generate_suggestions(
        self,
        stats: Dict[str, Any],
        error_analysis: Dict[str, Any]
    ) -> List[str]:
        """
        生成改进建议
        
        Args:
            stats: 统计数据
            error_analysis: 错误分析结果
            
        Returns:
            建议列表
        """
        suggestions = []
        
        overall = stats['overall']
        
        # 整体准确率建议
        if overall['accuracy'] < 50:
            suggestions.append("⚠️ 整体准确率过低(<50%),建议重新训练HMM模型或调整特征权重")
        elif overall['accuracy'] < 60:
            suggestions.append("⚠️ 整体准确率偏低(<60%),建议优化模型参数或增加训练数据")
        elif overall['accuracy'] < 70:
            suggestions.append("💡 整体准确率一般(60-70%),可以通过特征工程优化提升")
        elif overall['accuracy'] < 80:
            suggestions.append("✅ 整体准确率良好(70-80%),继续保持并微调参数")
        else:
            suggestions.append("🎉 整体准确率优秀(>80%),模型表现出色")
        
        # 按阶段分析
        by_stage = stats.get('by_stage', {})
        for stage, data in by_stage.items():
            if data['total'] >= 5 and data['accuracy'] < 50:
                suggestions.append(f"⚠️ {stage}阶段预测准确率过低({data['accuracy']:.1f}%),建议重点优化该阶段的特征")
        
        # 按置信度分析
        by_confidence = stats.get('by_confidence', {})
        high_conf = by_confidence.get('high', {})
        if high_conf.get('total', 0) >= 5 and high_conf.get('accuracy', 100) < 70:
            suggestions.append("⚠️ 高置信度预测的准确率偏低,模型可能过于自信,建议校准置信度")
        
        # 错误模式分析
        error_patterns = error_analysis.get('error_patterns', {})
        if error_patterns:
            most_common_error = list(error_patterns.keys())[0]
            suggestions.append(f"💡 最常见的错误模式是'{most_common_error}',建议针对性优化")
        
        # 数据量建议
        if overall['total'] < 20:
            suggestions.append("💡 预测样本数较少(<20),建议积累更多数据后再评估模型性能")
        
        return suggestions
    
    def _check_warnings(
        self,
        stats: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        检查是否需要发出警告
        
        Args:
            stats: 统计数据
            
        Returns:
            警告列表
        """
        warnings = []
        
        overall = stats['overall']
        
        # 整体准确率警告
        if overall['total'] >= 10 and overall['accuracy'] < self.accuracy_threshold * 100:
            warnings.append({
                'level': 'critical',
                'type': 'low_accuracy',
                'message': f"整体准确率({overall['accuracy']:.1f}%)低于阈值({self.accuracy_threshold*100}%)",
                'recommendation': "建议立即重新训练模型或调整参数",
                'triggered_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
        
        # 按阶段警告
        by_stage = stats.get('by_stage', {})
        for stage, data in by_stage.items():
            if data['total'] >= 5 and data['accuracy'] < 40:
                warnings.append({
                    'level': 'warning',
                    'type': 'stage_low_accuracy',
                    'message': f"{stage}阶段准确率过低({data['accuracy']:.1f}%)",
                    'recommendation': f"建议优化{stage}阶段的特征或增加训练样本",
                    'triggered_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
        
        # 置信度校准警告
        by_confidence = stats.get('by_confidence', {})
        high_conf = by_confidence.get('high', {})
        low_conf = by_confidence.get('low', {})
        
        if high_conf.get('total', 0) >= 5 and high_conf.get('accuracy', 100) < 60:
            warnings.append({
                'level': 'warning',
                'type': 'confidence_miscalibration',
                'message': f"高置信度预测准确率偏低({high_conf['accuracy']:.1f}%)",
                'recommendation': "模型置信度可能需要重新校准",
                'triggered_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
        
        if low_conf.get('total', 0) >= 5 and low_conf.get('accuracy', 0) > 80:
            warnings.append({
                'level': 'info',
                'type': 'confidence_miscalibration',
                'message': f"低置信度预测准确率较高({low_conf['accuracy']:.1f}%)",
                'recommendation': "模型可能过于保守,可以适当提高置信度",
                'triggered_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
        
        return warnings
    
    def _calculate_trend(
        self,
        monthly_stats: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        计算准确率趋势
        
        Args:
            monthly_stats: 月度统计列表
            
        Returns:
            趋势分析结果
        """
        if len(monthly_stats) < 2:
            return {
                'direction': 'insufficient_data',
                'change': 0,
                'description': '数据不足,无法分析趋势'
            }
        
        # 计算线性趋势
        accuracies = [s['accuracy'] for s in monthly_stats if s['total'] > 0]
        
        if len(accuracies) < 2:
            return {
                'direction': 'insufficient_data',
                'change': 0,
                'description': '有效数据不足,无法分析趋势'
            }
        
        # 简单的趋势计算:比较最近3个月和之前3个月的平均值
        if len(accuracies) >= 6:
            recent_avg = sum(accuracies[-3:]) / 3
            previous_avg = sum(accuracies[-6:-3]) / 3
            change = recent_avg - previous_avg
        else:
            # 数据不足6个月,比较最后一个月和第一个月
            change = accuracies[-1] - accuracies[0]
        
        # 判断趋势方向
        if change > 5:
            direction = 'improving'
            description = f'准确率呈上升趋势(+{change:.1f}%)'
        elif change < -5:
            direction = 'declining'
            description = f'准确率呈下降趋势({change:.1f}%)'
        else:
            direction = 'stable'
            description = f'准确率基本稳定({change:+.1f}%)'
        
        return {
            'direction': direction,
            'change': change,
            'description': description,
            'recent_average': sum(accuracies[-3:]) / min(3, len(accuracies)),
            'overall_average': sum(accuracies) / len(accuracies)
        }
    
    def export_report(
        self,
        report: Dict[str, Any],
        path: str,
        format: str = 'markdown'
    ) -> bool:
        """
        导出报告到文件
        
        Args:
            report: 报告字典
            path: 导出路径
            format: 导出格式(markdown/json)
            
        Returns:
            是否导出成功
        """
        try:
            if format == 'json':
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump(report, f, ensure_ascii=False, indent=2)
            
            elif format == 'markdown':
                md_content = self._format_report_markdown(report)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(md_content)
            
            else:
                raise ValueError(f"不支持的格式: {format}")
            
            return True
            
        except Exception as e:
            print(f"导出报告失败: {e}")
            return False
    
    def _format_report_markdown(
        self,
        report: Dict[str, Any]
    ) -> str:
        """
        格式化报告为Markdown
        
        Args:
            report: 报告字典
            
        Returns:
            Markdown文本
        """
        lines = []
        
        # 标题
        if 'period' in report:
            lines.append(f"# 预测质量报告 - {report['period']}")
        else:
            lines.append("# 预测质量趋势报告")
        
        lines.append("")
        lines.append(f"**生成时间**: {report['generated_at']}")
        lines.append("")
        
        # 整体统计
        if 'statistics' in report:
            stats = report['statistics']['overall']
            lines.append("## 📊 整体统计")
            lines.append("")
            lines.append(f"- **总预测数**: {stats['total']}")
            lines.append(f"- **正确数**: {stats['correct']}")
            lines.append(f"- **准确率**: {stats['accuracy']:.2f}%")
            lines.append(f"- **平均置信度**: {stats['avg_confidence']:.2f}")
            lines.append("")
            
            # 按阶段统计
            by_stage = report['statistics'].get('by_stage', {})
            if by_stage:
                lines.append("## 📈 按阶段统计")
                lines.append("")
                lines.append("| 阶段 | 总数 | 正确 | 准确率 |")
                lines.append("|------|------|------|--------|")
                for stage, data in by_stage.items():
                    lines.append(f"| {stage} | {data['total']} | {data['correct']} | {data['accuracy']:.2f}% |")
                lines.append("")
        
        # 趋势分析
        if 'trend' in report:
            trend = report['trend']
            lines.append("## 📉 趋势分析")
            lines.append("")
            lines.append(f"- **趋势**: {trend['description']}")
            lines.append(f"- **最近平均**: {trend.get('recent_average', 0):.2f}%")
            lines.append(f"- **整体平均**: {trend.get('overall_average', 0):.2f}%")
            lines.append("")
        
        # 错误分析
        if 'error_analysis' in report:
            error = report['error_analysis']
            lines.append("## ❌ 错误分析")
            lines.append("")
            lines.append(f"- **错误总数**: {error['total_errors']}")
            
            if error.get('error_patterns'):
                lines.append("")
                lines.append("### 常见错误模式")
                lines.append("")
                for pattern, count in list(error['error_patterns'].items())[:5]:
                    lines.append(f"- {pattern}: {count}次")
            lines.append("")
        
        # 改进建议
        if 'suggestions' in report:
            lines.append("## 💡 改进建议")
            lines.append("")
            for suggestion in report['suggestions']:
                lines.append(f"- {suggestion}")
            lines.append("")
        
        # 警告
        if 'warnings' in report and report['warnings']:
            lines.append("## ⚠️ 警告")
            lines.append("")
            for warning in report['warnings']:
                level_emoji = {
                    'critical': '🔴',
                    'warning': '🟡',
                    'info': '🔵'
                }.get(warning['level'], '⚪')
                lines.append(f"### {level_emoji} {warning['message']}")
                lines.append(f"**建议**: {warning['recommendation']}")
                lines.append("")
        
        return "\n".join(lines)
    
    def get_feedback_summary(self) -> Dict[str, Any]:
        """
        获取用户反馈汇总
        
        Returns:
            反馈汇总字典
        """
        import sqlite3
        
        conn = sqlite3.connect(self.tracker.db_path)
        cursor = conn.cursor()
        
        try:
            # 统计各类反馈数量
            cursor.execute("""
                SELECT 
                    user_feedback,
                    COUNT(*) as count
                FROM prediction_records
                WHERE user_feedback IS NOT NULL
                GROUP BY user_feedback
            """)
            
            feedback_counts = dict(cursor.fetchall())
            
            # 获取有评论的反馈
            cursor.execute("""
                SELECT 
                    stock_code,
                    stock_name,
                    predicted_stage,
                    actual_stage,
                    user_feedback,
                    user_comment
                FROM prediction_records
                WHERE user_comment IS NOT NULL
                ORDER BY created_at DESC
                LIMIT 10
            """)
            
            recent_comments = [
                {
                    'stock_code': row[0],
                    'stock_name': row[1],
                    'predicted_stage': row[2],
                    'actual_stage': row[3],
                    'feedback': row[4],
                    'comment': row[5]
                }
                for row in cursor.fetchall()
            ]
            
            return {
                'feedback_counts': feedback_counts,
                'total_feedback': sum(feedback_counts.values()),
                'recent_comments': recent_comments
            }
            
        finally:
            conn.close()
