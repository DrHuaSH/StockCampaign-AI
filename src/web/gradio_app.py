"""
Gradio Web界面
提供交互式股票战役周期分析界面
"""

import gradio as gr
import numpy as np
import pandas as pd
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime
import os

from src.utils.config_manager import ConfigManager
from src.utils.log_manager import LogManager
from src.data.database_manager import DatabaseManager
from src.data.data_fetcher import DataManager
from src.features.feature_engine import FeatureEngine
from src.engine.campaign_hmm import CampaignHMM
from src.engine.experience_db import ExperienceDB
from src.engine.stage_analyzer import StageAnalyzer
from src.classifier.task_classifier import TaskClassifier
from src.bridge.ollama_client import OllamaClient, LocalLLMProcessor
from src.bridge.bridge_types import QueryType
from src.visualization.visualization_module import VisualizationModule
from src.watchlist.watchlist_manager import WatchlistManager
from src.watchlist.batch_analyzer import BatchAnalyzer

logger = LogManager().get_logger(__name__)


class GradioApp:
    """Gradio Web应用"""
    
    def __init__(self):
        """初始化应用"""
        logger.info("Initializing GradioApp...")
        
        # 加载配置
        self.config = ConfigManager()
        
        # 初始化核心组件
        self._init_components()
        
        # 系统状态
        self.system_status = {
            'database': 'Unknown',
            'llm': 'Unknown',
            'last_update': 'Never'
        }
        
        # 更新系统状态
        self._update_system_status()
        
        # 技术指标说明字典
        self.indicator_explanations = {
            'RSI6_NORM': ('RSI(6日)', '相对强弱指标', lambda v: '超卖区域' if v < -1.5 else ('超买区域' if v > 1.5 else '正常区域')),
            'RSI12_NORM': ('RSI(12日)', '相对强弱指标', lambda v: '超卖' if v < -1.5 else ('超买' if v > 1.5 else '正常')),
            'J_NORM': ('KDJ-J值', '随机指标J值', lambda v: '超卖信号' if v < -1 else ('超买信号' if v > 1 else '震荡')),
            'K_NORM': ('KDJ-K值', '随机指标K值', lambda v: '弱势' if v < -1 else ('强势' if v > 1 else '中性')),
            'WR10_NORM': ('威廉指标(10日)', '超买超卖指标', lambda v: '超卖区' if v < -1 else ('超买区' if v > 1 else '正常')),
            'MACD_NORM': ('MACD', '趋势指标', lambda v: '空头趋势' if v < -0.5 else ('多头趋势' if v > 0.5 else '震荡')),
            'VOLUME_RATIO_NORM': ('量比', '成交量比率', lambda v: '缩量' if v < -0.5 else ('放量' if v > 0.5 else '正常量')),
        }
        
        logger.info("GradioApp initialized successfully")
    
    def _init_components(self):
        """初始化核心组件"""
        try:
            # 数据库
            self.db_manager = DatabaseManager()

            # 数据获取 - 从配置读取数据源设置
            primary_source = self.config.get("data_sources.primary_source", "yfinance")
            tushare_token = self.config.get("data_sources.tushare_token")
            
            self.data_manager = DataManager(
                cache_manager=None,  # 简化版本暂不使用缓存
                primary_source=primary_source,
                tushare_token=tushare_token
            )

            # 特征工程
            self.feature_engine = FeatureEngine()
            
            # HMM模型
            self.hmm_model = CampaignHMM(n_states=4)
            
            # 经验数据库
            self.experience_db = ExperienceDB()
            
            # 任务分类器
            self.task_classifier = TaskClassifier()
            
            # 阶段分析器
            self.stage_analyzer = StageAnalyzer(
                hmm_model=self.hmm_model,
                feature_engine=self.feature_engine,
                experience_db=self.experience_db,
                task_classifier=self.task_classifier
            )
            
            # 本地LLM
            self.llm_processor = LocalLLMProcessor()
            
            # 可视化
            self.viz_module = VisualizationModule()
            
            # 监控列表
            self.watchlist_manager = WatchlistManager(self.db_manager)
            self.batch_analyzer = BatchAnalyzer(
                stage_analyzer=self.stage_analyzer,
                max_workers=4,
                max_stocks=20
            )
            
            # P2功能: 预测跟踪与质量报告
            from src.tracking.prediction_tracker import PredictionTracker
            from src.tracking.quality_reporter import QualityReporter
            
            self.prediction_tracker = PredictionTracker(
                db_path="data/stock_analysis.db"
            )
            self.quality_reporter = QualityReporter(
                tracker=self.prediction_tracker
            )
            
            # 桥接系统
            from src.bridge.bridge_system import BridgeSystem, BridgeMode
            self.bridge_system = BridgeSystem(
                db_manager=self.db_manager,
                default_mode=BridgeMode.MANUAL
            )
            
            logger.info("All components initialized")
            
        except Exception as e:
            logger.error(f"Error initializing components: {str(e)}")
            raise
    
    def _update_system_status(self):
        """更新系统状态"""
        # 检查数据库
        try:
            conn = self.db_manager.get_connection()
            self.system_status['database'] = '✅ Connected'
        except Exception as e:
            logger.error(f"Database check failed: {e}")
            self.system_status['database'] = '❌ Error'
        
        # 检查LLM
        try:
            is_avail = self.llm_processor.client.is_available()
            logger.info(f"Ollama availability check: {is_avail}")
            if is_avail:
                self.system_status['llm'] = '✅ Available'
            else:
                self.system_status['llm'] = '⚠️ Unavailable'
        except Exception as e:
            logger.error(f"LLM check failed: {e}")
            self.system_status['llm'] = '⚠️ Unavailable'
        
        # 更新时间
        self.system_status['last_update'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        logger.info(f"System status updated: {self.system_status}")
    
    def get_system_status_text(self) -> str:
        """获取系统状态文本"""
        return f"""
### 系统状态

- **数据库**: {self.system_status['database']}
- **本地LLM**: {self.system_status['llm']}
- **最后更新**: {self.system_status['last_update']}
"""
    
    def analyze_stock(
        self,
        stock_code: str,
        progress=gr.Progress()
    ) -> Tuple[str, str, str, Optional[Any]]:
        """
        分析单只股票（优化版本）
        
        Args:
            stock_code: 股票代码
            progress: 进度条
        
        Returns:
            (阶段判断结果, 相似案例, 投资建议, K线图)
        """
        import time
        
        try:
            start_time = time.time()
            
            # 步骤1: 验证输入
            progress(0, desc="🔍 验证股票代码...")
            if not stock_code or not stock_code.strip():
                return "❌ 请输入有效的股票代码", "", "", None
            
            stock_code = stock_code.strip()
            logger.info(f"Analyzing stock: {stock_code}")
            
            # 步骤2: 获取股票数据
            progress(0.15, desc="📊 获取股票数据...")
            time.sleep(0.1)  # 给用户看到进度的时间
            stock_data = self._get_stock_data(stock_code)
            
            if stock_data is None:
                return "❌ 无法获取股票数据，请检查股票代码", "", "", None
            
            elapsed = time.time() - start_time
            progress(0.25, desc=f"✅ 数据获取完成 ({elapsed:.1f}s)")
            
            # 步骤3: 提取特征
            progress(0.35, desc="🔬 提取技术特征...")
            time.sleep(0.1)
            
            # 步骤4: 分析当前阶段
            progress(0.50, desc="🧠 AI分析战役阶段...")
            analysis = self.stage_analyzer.analyze_current_stage(
                stock_code=stock_code,
                stock_name=stock_data['name'],
                stock_data=stock_data['df'],
                sector=stock_data.get('sector')
            )
            
            elapsed = time.time() - start_time
            progress(0.65, desc=f"✅ 阶段分析完成 ({elapsed:.1f}s)")
            
            # 步骤5: 搜索相似案例
            progress(0.75, desc="🔍 搜索相似历史案例...")
            time.sleep(0.1)
            
            # 步骤6: 生成结果文本
            progress(0.85, desc="📝 生成分析报告...")
            
            # 阶段判断结果
            stage_result = self._format_stage_result(analysis, stock_data)

            
            # 相似案例
            similar_cases = self._format_similar_cases(analysis.similar_cases)
            
            # 投资建议
            advice = self._generate_advice(analysis, stock_data)
            
            # 步骤7: 生成K线图
            progress(0.95, desc="📈 生成可视化图表...")
            chart = self._create_kline_chart(stock_data, analysis)
            
            # 步骤8: 记录预测 (P2功能)
            try:
                # 提取特征向量
                features = self.feature_engine.extract_features(stock_data['df'])
                feature_vector = features[-1]  # 最新一天的特征
                
                # 创建预测记录
                record_id = self.prediction_tracker.create_prediction(
                    stock_code=stock_code,
                    stock_name=stock_data['name'],
                    predicted_stage=analysis.current_stage,
                    confidence=analysis.confidence,
                    feature_vector=feature_vector,
                    sector=stock_data.get('sector')
                )
                logger.info(f"Prediction recorded with ID: {record_id}")
            except Exception as e:
                logger.warning(f"Failed to record prediction: {str(e)}")
            
            # 完成
            elapsed = time.time() - start_time
            progress(1.0, desc=f"✅ 分析完成! (总耗时: {elapsed:.1f}s)")
            
            logger.info(f"Analysis completed for {stock_code} in {elapsed:.1f}s")
            
            return stage_result, similar_cases, advice, chart
            
        except Exception as e:
            logger.error(f"Error analyzing stock {stock_code}: {str(e)}")
            import traceback
            error_msg = f"❌ 分析失败: {str(e)}\n\n{traceback.format_exc()}"
            return error_msg, "", "", None
    
    def _get_stock_data(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取股票数据（从真实数据源）"""
        try:
            from datetime import timedelta
            
            # 设置日期范围（最近1年数据）
            end_date = datetime.now()
            start_date = end_date - timedelta(days=365)
            
            # 使用 DataManager 获取真实数据
            df = self.data_manager.get_stock_data(
                stock_code=stock_code,
                start_date=start_date.strftime('%Y-%m-%d'),
                end_date=end_date.strftime('%Y-%m-%d'),
                use_cache=False  # 禁用缓存（cache_manager=None）
            )
            
            if df is None or len(df) == 0:
                logger.error(f"无法获取股票 {stock_code} 的数据")
                return None
            
            # 确保数据按日期排序
            # 如果索引不是日期索引，尝试将 'date' 列设置为索引
            if not isinstance(df.index, pd.DatetimeIndex):
                if 'date' in df.columns:
                    df['date'] = pd.to_datetime(df['date'])
                    df = df.set_index('date')
                else:
                    logger.error(f"数据没有日期索引或 'date' 列")
                    return None
            
            df = df.sort_index()
            
            # 获取股票名称（尝试从多个来源）
            stock_name = f"股票{stock_code}"
            try:
                import akshare as ak
                # 尝试获取股票名称
                stock_info = ak.stock_individual_info_em(symbol=stock_code)
                if stock_info is not None and len(stock_info) > 0:
                    # 查找"股票简称"或"名称"字段
                    for col in ['股票简称', '名称', 'stock_name']:
                        if col in stock_info.columns:
                            stock_name = stock_info[col].iloc[0]
                            break
            except Exception as e:
                logger.warning(f"无法获取股票名称: {e}")
            
            # 获取板块信息
            sector = df.get('sector', pd.Series(['未知'] * len(df))).iloc[-1] if 'sector' in df.columns else '未知'
            
            # 准备返回数据
            # 确保必需的列存在
            required_cols = ['open', 'high', 'low', 'close', 'volume']
            for col in required_cols:
                if col not in df.columns:
                    logger.error(f"数据缺少必需列: {col}")
                    return None
            
            # 添加 amount 列（如果不存在）
            if 'amount' not in df.columns:
                df['amount'] = df['volume'] * df['close']
            
            # 准备日期列表
            dates = df.index.strftime('%Y-%m-%d').tolist()
            
            # 准备 OHLCV 数组用于可视化
            ohlcv_array = df[['open', 'high', 'low', 'close', 'volume']].values
            
            logger.info(f"成功获取股票 {stock_code} 的数据: {len(df)} 条记录")
            
            return {
                'code': stock_code,
                'name': stock_name,
                'sector': sector,
                'dates': dates,
                'df': df,  # DataFrame格式（包含所有列）
                'ohlcv': ohlcv_array  # numpy数组格式（用于可视化）
            }
            
        except Exception as e:
            logger.error(f"获取股票数据失败 {stock_code}: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return None

    def _format_stage_result(self, analysis, stock_data=None) -> str:
        """格式化阶段判断结果（增强版）"""
        stage_cn = StageAnalyzer.STAGE_NAMES_CN.get(
            analysis.current_stage, 
            analysis.current_stage
        )
        
        result = f"""
## 📊 当前阶段判断

**股票代码**: {analysis.stock_code}  
**股票名称**: {analysis.stock_name}  
**分析日期**: {analysis.analysis_date}

---

### 当前阶段
**{stage_cn}** (置信度: {analysis.confidence:.1%})

{self.stage_analyzer.get_stage_description(analysis.current_stage)}

---

### 关键特征详解
"""
        
        # 增强的关键特征显示
        for feature_name, value in analysis.key_features.items():
            importance = analysis.feature_importance.get(feature_name, 0)
            
            # 获取指标说明
            if feature_name in self.indicator_explanations:
                full_name, description, interpretation_func = self.indicator_explanations[feature_name]
                interpretation = interpretation_func(value)
                explanation = f"{full_name}（{description}）: {interpretation}"
            else:
                explanation = feature_name
            
            # 重要性星级
            stars = "⭐" * min(3, int(importance * 3) + 1)
            
            result += f"\n- **{explanation}**"
            result += f"\n  - 当前值: {value:.2f}"
            result += f"\n  - 重要性: {stars} ({importance:.2f})"
            result += "\n"
        
        # 基于历史DNA的预测
        result += f"\n\n---\n\n### 📈 基于历史DNA的预测\n\n"
        
        # 优先使用相似案例，如果没有则使用自身历史数据
        if analysis.similar_cases and stock_data:
            try:
                current_price = stock_data['df']['close'].iloc[-1]
                returns = [case['total_return'] for case in analysis.similar_cases if 'total_return' in case]
                durations = [case['duration_days'] for case in analysis.similar_cases if 'duration_days' in case]
                drawdowns = [case['max_drawdown'] for case in analysis.similar_cases if 'max_drawdown' in case]
                
                if returns and durations:
                    avg_return = np.mean(returns)
                    avg_duration = int(np.mean(durations))
                    avg_drawdown = np.mean(drawdowns) if drawdowns else 0
                    
                    target_price_low = current_price * (1 + avg_return * 0.7)
                    target_price_high = current_price * (1 + avg_return * 1.3)
                    
                    result += f"**数据来源**: 相似股票历史案例（{len(analysis.similar_cases)}个）\n\n"
                    result += f"- **预期收益率**: {avg_return:.2%}\n"
                    result += f"- **预期周期**: 约{avg_duration}个交易日\n"
                    result += f"- **目标价格区间**: ¥{target_price_low:.2f} ~ ¥{target_price_high:.2f}\n"
                    result += f"- **风险提示**: 平均最大回撤约{abs(avg_drawdown):.2%}\n"
                else:
                    # 使用自身历史数据
                    result += self._calculate_self_dna_prediction(stock_data, analysis.current_stage)
            except Exception as e:
                logger.warning(f"计算DNA预测失败: {e}")
                # 使用自身历史数据作为后备
                result += self._calculate_self_dna_prediction(stock_data, analysis.current_stage)
        elif stock_data:
            # 没有相似案例，使用自身历史数据
            result += self._calculate_self_dna_prediction(stock_data, analysis.current_stage)
        else:
            result += "⚠️ 数据不足，无法生成预测\n"
        
        # 数据完整性详细说明
        result += f"\n\n---\n\n"
        completeness = analysis.data_completeness
        if completeness >= 0.95:
            quality, emoji, impact = "优秀", "✅", "数据质量极佳，分析结果高度可信"
        elif completeness >= 0.85:
            quality, emoji, impact = "良好", "✅", "数据质量良好，分析结果可信"
        elif completeness >= 0.70:
            quality, emoji, impact = "一般", "⚠️", "部分数据缺失，分析结果仅供参考"
        else:
            quality, emoji, impact = "较差", "❌", "数据缺失较多，分析结果可信度较低"
        
        missing_pct = (1 - completeness) * 100
        result += f"{emoji} **数据质量**: {quality} ({completeness:.1%})\n\n"
        result += f"**含义**: 在分析的数据中，有{completeness:.1%}的数据完整可用，{missing_pct:.1f}%的数据点缺失或无效。\n\n"
        result += f"**影响**: {impact}\n\n"
        result += f"**分析耗时**: {analysis.analysis_duration:.2f}秒"
        
        if analysis.should_use_bridge:
            result += f"\n\n⚠️ **建议**: {analysis.bridge_reason}"
        
        return result


    def _calculate_self_dna_prediction(self, stock_data: Dict[str, Any], current_stage: str) -> str:
        """基于股票自身历史数据计算DNA预测"""
        try:
            df = stock_data['df']
            current_price = df['close'].iloc[-1]
            
            # 分析过去1年的数据，寻找相似的价格模式
            lookback_days = min(250, len(df) - 20)  # 最多看1年，至少保留20天
            
            if lookback_days < 60:
                return "**数据来源**: 本股票历史数据\n\n⚠️ 历史数据不足（少于60天），无法生成可靠预测\n"
            
            historical_df = df.iloc[-lookback_days:-20]  # 排除最近20天
            
            # 计算历史收益率分布
            returns_5d = []
            returns_10d = []
            returns_20d = []
            max_drawdowns = []
            
            for i in range(len(historical_df) - 20):
                start_price = historical_df['close'].iloc[i]
                
                # 5日收益
                if i + 5 < len(historical_df):
                    ret_5d = (historical_df['close'].iloc[i+5] - start_price) / start_price
                    returns_5d.append(ret_5d)
                
                # 10日收益
                if i + 10 < len(historical_df):
                    ret_10d = (historical_df['close'].iloc[i+10] - start_price) / start_price
                    returns_10d.append(ret_10d)
                
                # 20日收益和最大回撤
                if i + 20 < len(historical_df):
                    period_prices = historical_df['close'].iloc[i:i+20]
                    ret_20d = (period_prices.iloc[-1] - start_price) / start_price
                    returns_20d.append(ret_20d)
                    
                    # 计算最大回撤
                    cummax = period_prices.cummax()
                    drawdown = ((period_prices - cummax) / cummax).min()
                    max_drawdowns.append(drawdown)
            
            if not returns_20d:
                return "**数据来源**: 本股票历史数据\n\n⚠️ 可分析的历史周期不足\n"
            
            # 计算统计数据
            avg_return_5d = np.mean(returns_5d) if returns_5d else 0
            avg_return_10d = np.mean(returns_10d) if returns_10d else 0
            avg_return_20d = np.mean(returns_20d)
            avg_drawdown = np.mean(max_drawdowns) if max_drawdowns else 0
            
            # 计算目标价格（使用20日预期）
            target_price_low = current_price * (1 + avg_return_20d * 0.7)
            target_price_high = current_price * (1 + avg_return_20d * 1.3)
            
            # 计算胜率（正收益的比例）
            win_rate = sum(1 for r in returns_20d if r > 0) / len(returns_20d)
            
            result_text = f"**数据来源**: 本股票历史数据（分析了{len(returns_20d)}个历史周期）\n\n"
            result_text += f"**短期预测（5个交易日）**:\n"
            result_text += f"- 预期收益率: {avg_return_5d:.2%}\n"
            result_text += f"- 目标价格: ¥{current_price * (1 + avg_return_5d):.2f}\n\n"
            
            result_text += f"**中期预测（10个交易日）**:\n"
            result_text += f"- 预期收益率: {avg_return_10d:.2%}\n"
            result_text += f"- 目标价格: ¥{current_price * (1 + avg_return_10d):.2f}\n\n"
            
            result_text += f"**长期预测（20个交易日）**:\n"
            result_text += f"- 预期收益率: {avg_return_20d:.2%}\n"
            result_text += f"- 目标价格区间: ¥{target_price_low:.2f} ~ ¥{target_price_high:.2f}\n"
            result_text += f"- 历史胜率: {win_rate:.1%}\n"
            result_text += f"- 平均最大回撤: {abs(avg_drawdown):.2%}\n\n"
            
            result_text += f"💡 **说明**: 此预测基于该股票过去{lookback_days}天的历史表现，仅供参考。\n"
            
            return result_text
            
        except Exception as e:
            logger.error(f"计算自身DNA预测失败: {e}")
            return f"**数据来源**: 本股票历史数据\n\n⚠️ 预测计算失败: {str(e)}\n"

    def _format_similar_cases(self, similar_cases: List[Dict[str, Any]]) -> str:
        """格式化相似案例"""
        if not similar_cases:
            return "暂无相似历史案例"
        
        result = "## 📈 相似历史案例\n\n"
        
        for i, case in enumerate(similar_cases, 1):
            result += f"""
### 案例 {i}

- **股票代码**: {case['stock_code']}
- **股票名称**: {case['stock_name']}
- **板块**: {case['sector']}
- **时间范围**: {case['start_date']} ~ {case['end_date']}
- **持续天数**: {case['duration_days']}天
- **总收益率**: {case['total_return']:.2%}
- **最大回撤**: {case['max_drawdown']:.2%}
- **相似度**: {case['similarity_score']:.2%}

---
"""
        
        return result


    
    def _generate_advice(self, analysis, stock_data: Dict[str, Any]) -> str:
        """生成投资建议"""
        # 使用本地LLM生成建议
        try:
            advice = self.llm_processor.generate_investment_advice(
                stock_code=analysis.stock_code,
                stock_name=analysis.stock_name,
                current_stage=analysis.current_stage,
                confidence=analysis.confidence,
                similar_cases=analysis.similar_cases,
                risk_level='medium'
            )
            
            return f"## 💡 投资建议\n\n{advice}"
            
        except Exception as e:
            logger.error(f"Error generating advice: {str(e)}")
            
            # 使用简单建议
            stage_advice = self.stage_analyzer.get_stage_advice(
                analysis.current_stage,
                analysis.confidence
            )
            
            return f"""
## 💡 投资建议

{stage_advice}

---

**风险提示**:
- 本分析基于历史数据和技术指标，不构成投资建议
- 股市有风险，投资需谨慎
- 请结合自身风险承受能力做决策
"""
    
    def _create_kline_chart(
        self,
        stock_data: Dict[str, Any],
        analysis,
        use_cache: bool = True
    ) -> Any:
        """
        创建K线图（优化版本，支持缓存）
        
        Args:
            stock_data: 股票数据
            analysis: 分析结果
            use_cache: 是否使用缓存
        
        Returns:
            Plotly图表对象
        """
        try:
            # 检查缓存
            cache_key = f"chart_{stock_data['code']}_{analysis.analysis_date}"
            
            if use_cache and hasattr(self, '_chart_cache'):
                if cache_key in self._chart_cache:
                    logger.debug(f"Using cached chart for {stock_data['code']}")
                    return self._chart_cache[cache_key]
            
            # 使用最近60天数据（减少渲染负担）
            n_days = min(60, len(stock_data['dates']))
            dates = stock_data['dates'][-n_days:]
            ohlcv = stock_data['ohlcv'][-n_days:]
            
            # 创建图表（简化版本，提高性能）
            fig = self.viz_module.plot_kline_with_campaigns(
                stock_code=stock_data['code'],
                stock_name=stock_data['name'],
                dates=dates,
                ohlcv_data=ohlcv,
                campaigns=[],  # 暂不显示历史战役（提高性能）
                current_stage=analysis.current_stage,
                show=False
            )
            
            # 优化图表配置（减少数据点，提高渲染速度）
            if fig:
                fig.update_layout(
                    height=500,  # 固定高度
                    margin=dict(l=50, r=50, t=50, b=50),  # 减少边距
                    hovermode='x unified',  # 统一悬停模式
                    dragmode='pan',  # 默认拖动模式
                )
                
                # 缓存图表
                if not hasattr(self, '_chart_cache'):
                    self._chart_cache = {}
                
                # 限制缓存大小（最多10个图表）
                if len(self._chart_cache) >= 10:
                    # 删除最旧的缓存
                    oldest_key = next(iter(self._chart_cache))
                    del self._chart_cache[oldest_key]
                
                self._chart_cache[cache_key] = fig
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating chart: {str(e)}")
            return None
    
    def clear_chart_cache(self):
        """清空图表缓存"""
        if hasattr(self, '_chart_cache'):
            self._chart_cache.clear()
            logger.info("Chart cache cleared")
    
    def get_performance_stats(self) -> str:
        """获取性能统计信息"""
        try:
            import psutil
            import sys
            
            # 内存使用
            process = psutil.Process()
            memory_info = process.memory_info()
            memory_mb = memory_info.rss / 1024 / 1024
            
            # 缓存统计
            chart_cache_size = len(self._chart_cache) if hasattr(self, '_chart_cache') else 0
            
            stats = f"""
### ⚡ 性能统计

#### 内存使用
- **当前进程**: {memory_mb:.1f} MB
- **Python版本**: {sys.version.split()[0]}

#### 缓存状态
- **图表缓存**: {chart_cache_size} 个
- **数据库连接**: {'✅ 活跃' if self.db_manager else '❌ 未连接'}

#### 优化建议
"""
            
            if memory_mb > 500:
                stats += "- ⚠️ 内存使用较高，建议清空缓存\n"
            else:
                stats += "- ✅ 内存使用正常\n"
            
            if chart_cache_size > 5:
                stats += "- 💡 图表缓存较多，可以清空以释放内存\n"
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting performance stats: {str(e)}")
            return "性能统计获取失败"
    
    def get_watchlist_dataframe(self, limit: int = 100) -> pd.DataFrame:
        """
        获取监控列表DataFrame（优化版本）
        
        Args:
            limit: 最大返回数量（避免渲染过多数据）
        
        Returns:
            DataFrame
        """
        try:
            stocks = self.watchlist_manager.get_all_stocks(limit=limit)
            
            if not stocks:
                return pd.DataFrame(columns=["代码", "名称", "板块", "优先级", "添加日期", "备注"])
            
            # 优化：只返回必要的列，减少数据量
            data = []
            for stock in stocks:
                data.append([
                    stock.stock_code,
                    stock.stock_name,
                    stock.sector or "-",
                    stock.priority,
                    stock.added_date[:10] if stock.added_date else "-",  # 只显示日期
                    (stock.notes[:30] + "...") if stock.notes and len(stock.notes) > 30 else (stock.notes or "-")  # 截断长备注
                ])
            
            df = pd.DataFrame(
                data,
                columns=["代码", "名称", "板块", "优先级", "添加日期", "备注"]
            )
            
            # 按优先级排序（高优先级在前）
            df = df.sort_values(by="优先级", ascending=False)
            
            return df
            
        except Exception as e:
            logger.error(f"Error getting watchlist dataframe: {str(e)}")
            return pd.DataFrame(columns=["代码", "名称", "板块", "优先级", "添加日期", "备注"])
    
    def batch_analyze_watchlist(
        self,
        progress=gr.Progress()
    ) -> Tuple[str, str, pd.DataFrame, str]:
        """
        批量分析监控列表（优化版本）
        
        Args:
            progress: 进度条
        
        Returns:
            (进度信息, 汇总报告, 详细结果, 高优先级信号)
        """
        import time
        
        try:
            start_time = time.time()
            
            # 步骤1: 获取监控列表
            progress(0, desc="📋 加载监控列表...")
            stocks = self.watchlist_manager.get_all_stocks(limit=20)
            
            if not stocks:
                return "❌ 监控列表为空", "监控列表为空，请先添加股票", pd.DataFrame(), "无"
            
            total_stocks = len(stocks)
            logger.info(f"Starting batch analysis for {total_stocks} stocks")
            
            progress(0.05, desc=f"✅ 找到 {total_stocks} 只股票")
            time.sleep(0.2)
            
            # 步骤2: 批量分析
            results = []
            progress_messages = []
            
            for i, stock in enumerate(stocks):
                current = i + 1
                percentage = 0.05 + (current / total_stocks) * 0.85  # 5%-90%
                
                # 更新进度
                progress(
                    percentage,
                    desc=f"🔍 分析中 ({current}/{total_stocks}): {stock.stock_code} {stock.stock_name}"
                )
                
                try:
                    # 获取数据
                    stock_data = self._get_stock_data(stock.stock_code)
                    
                    if stock_data:
                        # 分析
                        analysis = self.stage_analyzer.analyze_current_stage(
                            stock_code=stock.stock_code,
                            stock_name=stock.stock_name,
                            stock_data=stock_data['df'],
                            sector=stock.sector
                        )
                        
                        results.append({
                            'success': True,
                            'stock_code': stock.stock_code,
                            'stock_name': stock.stock_name,
                            'analysis': analysis
                        })
                        
                        progress_messages.append(
                            f"✅ [{current}/{total_stocks}] {stock.stock_code} - "
                            f"{StageAnalyzer.STAGE_NAMES_CN.get(analysis.current_stage, analysis.current_stage)} "
                            f"(置信度: {analysis.confidence:.1%})"
                        )
                    else:
                        results.append({
                            'success': False,
                            'stock_code': stock.stock_code,
                            'stock_name': stock.stock_name,
                            'error_message': '数据获取失败'
                        })
                        progress_messages.append(
                            f"❌ [{current}/{total_stocks}] {stock.stock_code} - 数据获取失败"
                        )
                
                except Exception as e:
                    logger.error(f"Error analyzing {stock.stock_code}: {str(e)}")
                    results.append({
                        'success': False,
                        'stock_code': stock.stock_code,
                        'stock_name': stock.stock_name,
                        'error_message': str(e)
                    })
                    progress_messages.append(
                        f"❌ [{current}/{total_stocks}] {stock.stock_code} - {str(e)}"
                    )
            
            # 步骤3: 生成报告
            progress(0.92, desc="📊 生成汇总报告...")
            time.sleep(0.1)
            
            # 生成汇总报告
            report = self._generate_batch_report(results)
            
            # 保存最新报告（用于导出）
            self._last_batch_results = results
            self._last_batch_report = report
            
            # 步骤4: 格式化输出
            progress(0.97, desc="📝 格式化结果...")
            
            elapsed = time.time() - start_time
            
            # 进度文本（显示最后10条）
            progress_text = "\n".join(progress_messages[-10:])
            progress_text += f"\n\n{'='*50}\n"
            progress_text += f"✅ 批量分析完成！\n"
            progress_text += f"📊 总数: {total_stocks} | "
            progress_text += f"✅ 成功: {report['summary']['successful']} | "
            progress_text += f"❌ 失败: {report['summary']['failed']}\n"
            progress_text += f"⏱️ 总耗时: {elapsed:.1f}秒 | "
            progress_text += f"平均: {elapsed/total_stocks:.1f}秒/股"
            
            summary_md = self._format_summary_report(report)
            detailed_df = self._format_detailed_results(results)
            priority_md = self._format_priority_signals(report['high_priority_signals'])
            
            progress(1.0, desc=f"✅ 完成! (耗时: {elapsed:.1f}s)")
            
            return progress_text, summary_md, detailed_df, priority_md
            
        except Exception as e:
            logger.error(f"Error in batch analysis: {str(e)}")
            import traceback
            error_msg = f"❌ 批量分析失败: {str(e)}\n\n{traceback.format_exc()}"
            return error_msg, "", pd.DataFrame(), ""
    
    def _generate_batch_report(self, results: List[Dict]) -> Dict[str, Any]:
        """生成批量分析报告"""
        success_count = sum(1 for r in results if r['success'])
        failure_count = len(results) - success_count
        
        # 统计阶段分布
        stage_distribution = {}
        high_priority_signals = []
        
        for result in results:
            if result['success'] and result.get('analysis'):
                analysis = result['analysis']
                stage = analysis.current_stage
                stage_cn = StageAnalyzer.STAGE_NAMES_CN.get(stage, stage)
                
                stage_distribution[stage_cn] = stage_distribution.get(stage_cn, 0) + 1
                
                # 识别高优先级信号（拉升期且置信度>0.8）
                if stage == 'markup' and analysis.confidence > 0.8:
                    high_priority_signals.append({
                        'stock_code': result['stock_code'],
                        'stock_name': result['stock_name'],
                        'confidence': analysis.confidence,
                        'key_features': analysis.key_features
                    })
        
        return {
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'summary': {
                'total_stocks': len(results),
                'successful': success_count,
                'failed': failure_count,
                'success_rate': success_count / len(results) if results else 0,
                'average_analysis_time': 0.0  # 可以后续计算
            },
            'stage_distribution': stage_distribution,
            'high_priority_signals': high_priority_signals
        }
    
    def _get_stock_data_for_batch(self, stock_code: str) -> Optional[pd.DataFrame]:
        """获取股票数据用于批量分析（返回DataFrame）"""
        try:
            stock_data = self._get_stock_data(stock_code)
            if stock_data:
                return stock_data['df']  # 返回DataFrame
            return None
        except Exception as e:
            logger.error(f"Error getting stock data for {stock_code}: {str(e)}")
            return None
    
    def _format_summary_report(self, report: Dict[str, Any]) -> str:
        """格式化汇总报告"""
        summary = report['summary']
        
        md = f"""
## 📊 批量分析汇总报告

**生成时间**: {report['generated_at']}

### 基本统计
- **总股票数**: {summary['total_stocks']}
- **成功分析**: {summary['successful']}
- **分析失败**: {summary['failed']}
- **成功率**: {summary['success_rate']:.1%}
- **平均耗时**: {summary['average_analysis_time']:.2f}秒

### 阶段分布
"""
        
        stage_names = {
            'accumulation': '吸筹期',
            'markup': '拉升期',
            'distribution': '派发期',
            'observation': '观望期'
        }
        
        for stage, count in report['stage_distribution'].items():
            stage_cn = stage_names.get(stage, stage)
            md += f"- **{stage_cn}**: {count}只\n"
        
        if report['high_priority_signals']:
            md += f"\n### 🔥 高优先级信号\n\n发现 **{len(report['high_priority_signals'])}** 只高优先级股票！\n"
        
        return md
    
    def _format_detailed_results(self, results: List) -> pd.DataFrame:
        """格式化详细结果"""
        stage_names = {
            'accumulation': '吸筹期',
            'markup': '拉升期',
            'distribution': '派发期',
            'observation': '观望期'
        }
        
        data = []
        for result in results:
            if result['success'] and result.get('analysis'):
                analysis = result['analysis']
                stage_cn = stage_names.get(
                    analysis.current_stage,
                    analysis.current_stage
                )
                data.append([
                    result['stock_code'],
                    result['stock_name'],
                    stage_cn,
                    f"{analysis.confidence:.1%}",
                    "✅"
                ])
            else:
                data.append([
                    result['stock_code'],
                    result['stock_name'],
                    "-",
                    "-",
                    f"❌ {result.get('error_message', '未知错误')}"
                ])
        
        return pd.DataFrame(
            data,
            columns=["代码", "名称", "阶段", "置信度", "状态"]
        )
    
    def _format_priority_signals(self, signals: List[Dict[str, Any]]) -> str:
        """格式化高优先级信号"""
        if not signals:
            return "暂无高优先级信号"
        
        md = "## 🔥 高优先级信号\n\n"
        md += "以下股票处于拉升期且置信度较高，值得关注：\n\n"
        
        for i, signal in enumerate(signals, 1):
            md += f"### {i}. {signal['stock_code']} - {signal['stock_name']}\n\n"
            md += f"- **当前阶段**: 拉升期\n"
            md += f"- **置信度**: {signal['confidence']:.1%}\n"
            md += "- **关键特征**:\n"
            
            for feature, value in signal['key_features'].items():
                md += f"  - {feature}: {value:.2f}\n"
            
            md += "\n---\n\n"
        
        return md
    
    def export_batch_report(self) -> str:
        """导出批量分析报告"""
        try:
            if not hasattr(self, '_last_batch_results'):
                return "❌ 没有可导出的报告，请先进行批量分析"
            
            # 生成Markdown报告
            md_report = self.batch_analyzer.export_report_to_markdown(
                results=self._last_batch_results,
                report=self._last_batch_report
            )
            
            # 保存到文件
            output_dir = "output"
            os.makedirs(output_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"batch_analysis_report_{timestamp}.md"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(md_report)
            
            logger.info(f"Exported batch report to {filepath}")
            return f"✅ 报告已导出到: {filepath}"
            
        except Exception as e:
            logger.error(f"Error exporting report: {str(e)}")
            return f"❌ 导出失败: {str(e)}"
    
    def read_logs(
        self,
        level: str = 'ALL',
        limit: int = 100,
        search: str = ''
    ) -> str:
        """读取日志文件"""
        try:
            log_file = 'logs/app.log'
            
            if not os.path.exists(log_file):
                return "日志文件不存在"
            
            # 读取日志
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # 反转顺序（最新的在前）
            lines = lines[::-1]
            
            # 过滤级别
            if level != 'ALL':
                lines = [line for line in lines if level in line]
            
            # 搜索关键词
            if search:
                lines = [line for line in lines if search.lower() in line.lower()]
            
            # 限制数量
            lines = lines[:limit]
            
            # 格式化输出
            result = '\n'.join(lines)
            
            if not result:
                return "没有找到匹配的日志"
            
            return result
            
        except Exception as e:
            logger.error(f"Error reading logs: {str(e)}")
            return f"读取日志失败: {str(e)}"
    
    def get_experience_stats(self) -> str:
        """获取经验库统计信息"""
        try:
            stats = self.experience_db.get_statistics()
            
            md = "### 📊 经验库统计\n\n"
            md += f"- **总DNA数量**: {stats.get('total_count', 0)}\n"
            md += f"- **最后更新**: {stats.get('last_update', 'N/A')}\n\n"
            
            # 板块分布
            sector_dist = stats.get('sector_distribution', {})
            if sector_dist:
                md += "#### 板块分布\n\n"
                for sector, count in sorted(
                    sector_dist.items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:10]:
                    md += f"- {sector}: {count}个\n"
            
            # 平均收益率
            avg_return = stats.get('avg_return', 0)
            md += f"\n#### 平均收益率\n\n"
            md += f"- **平均**: {avg_return:.2%}\n"
            
            return md
            
        except Exception as e:
            logger.error(f"Error getting experience stats: {str(e)}")
            return f"获取统计信息失败: {str(e)}"
    
    def search_campaigns(
        self,
        stock_code: str = '',
        sector: str = '',
        min_return: float = 0.0
    ) -> Tuple[pd.DataFrame, str]:
        """搜索战役"""
        try:
            # 构建搜索条件
            filters = {}
            if stock_code:
                filters['stock_code'] = stock_code
            if sector:
                filters['sector'] = sector
            if min_return > 0:
                filters['min_return'] = min_return
            
            # 搜索
            # 获取所有数据并过滤
            try:
                all_results = self.experience_db.collection.get(include=['metadatas'])
                if not all_results or not all_results['ids']:
                    return pd.DataFrame(), "经验库为空，暂无历史战役数据"
                
                # 过滤结果
                results = []
                for metadata in all_results['metadatas']:
                    if stock_code and metadata.get('symbol', '') != stock_code:
                        continue
                    if sector and metadata.get('sector', '') != sector:
                        continue
                    if min_return > 0 and float(metadata.get('total_return', 0)) < min_return:
                        continue
                    results.append(metadata)
            except Exception as e:
                logger.error(f"从经验库获取数据失败: {str(e)}")
                return pd.DataFrame(), f"经验库访问失败: {str(e)}"
            
            if not results:
                return pd.DataFrame(), "没有找到匹配的战役"
            
            # 格式化为DataFrame
            data = []
            for campaign in results:
                data.append([
                    campaign.stock_code,
                    campaign.stock_name,
                    campaign.sector or 'N/A',
                    campaign.start_date,
                    campaign.end_date,
                    f"{campaign.total_return:.2%}",
                    f"{campaign.confidence:.2%}"
                ])
            
            df = pd.DataFrame(
                data,
                columns=["代码", "名称", "板块", "开始日期", "结束日期", "收益率", "置信度"]
            )
            
            detail = f"找到 {len(results)} 个匹配的战役"
            
            return df, detail
            
        except Exception as e:
            logger.error(f"Error searching campaigns: {str(e)}")
            return pd.DataFrame(), f"搜索失败: {str(e)}"
    
    def create_interface(self) -> gr.Blocks:
        """创建Gradio界面"""
        
        with gr.Blocks(
            title="股票战役周期AI分析系统",
            theme=gr.themes.Soft()
        ) as app:
            
            # 标题
            gr.Markdown("""
# 🎯 股票战役周期AI分析系统

基于HMM模型和本地LLM的智能A股战役周期分析工具
""")
            
            # 系统状态
            with gr.Row():
                status_display = gr.Markdown(
                    value=self.get_system_status_text(),
                    label="系统状态"
                )
                
                refresh_btn = gr.Button("🔄 刷新状态", size="sm")
            
            gr.Markdown("---")
            
            # 主界面 - 单股分析
            with gr.Tab("📊 单股分析"):
                
                with gr.Row():
                    with gr.Column(scale=1):
                        stock_input = gr.Textbox(
                            label="股票代码",
                            placeholder="输入股票代码，例如: 000001",
                            value="000001"
                        )
                        
                        analyze_btn = gr.Button(
                            "🔍 开始分析",
                            variant="primary",
                            size="lg"
                        )
                        
                        gr.Markdown("""
### 使用说明

1. 输入股票代码
2. 点击"开始分析"按钮
3. 等待分析完成（约3-5秒）
4. 查看分析结果

**注意**: 当前使用模拟数据进行演示
""")
                    
                    with gr.Column(scale=2):
                        # 结果显示
                        with gr.Tab("阶段判断"):
                            stage_output = gr.Markdown(
                                label="当前阶段",
                                value="等待分析..."
                            )
                        
                        with gr.Tab("相似案例"):
                            similar_output = gr.Markdown(
                                label="相似历史案例",
                                value="等待分析..."
                            )
                        
                        with gr.Tab("投资建议"):
                            advice_output = gr.Markdown(
                                label="投资建议",
                                value="等待分析..."
                            )
                
                # K线图
                gr.Markdown("### 📈 K线图与战役阶段")
                chart_output = gr.Plot(label="K线图")
            
            # 监控列表标签页
            with gr.Tab("📋 监控列表"):
                
                gr.Markdown("""
### 自选股监控列表

管理您的自选股并进行批量分析
""")
                
                with gr.Row():
                    # 左侧：添加股票
                    with gr.Column(scale=1):
                        gr.Markdown("#### 添加股票")
                        
                        add_code = gr.Textbox(
                            label="股票代码",
                            placeholder="例如: 000001"
                        )
                        add_name = gr.Textbox(
                            label="股票名称",
                            placeholder="例如: 平安银行"
                        )
                        add_sector = gr.Textbox(
                            label="板块（可选）",
                            placeholder="例如: 银行"
                        )
                        add_priority = gr.Slider(
                            label="优先级",
                            minimum=0,
                            maximum=5,
                            value=3,
                            step=1
                        )
                        add_notes = gr.Textbox(
                            label="备注（可选）",
                            placeholder="添加备注信息",
                            lines=2
                        )
                        
                        add_btn = gr.Button("➕ 添加到监控列表", variant="primary")
                        add_status = gr.Textbox(label="操作状态", interactive=False)
                    
                    # 右侧：监控列表
                    with gr.Column(scale=2):
                        gr.Markdown("#### 当前监控列表")
                        
                        refresh_list_btn = gr.Button("🔄 刷新列表", size="sm")
                        
                        watchlist_display = gr.Dataframe(
                            headers=["代码", "名称", "板块", "优先级", "添加日期", "备注"],
                            label="监控股票",
                            interactive=False,
                            value=self.get_watchlist_dataframe()
                        )
                        
                        with gr.Row():
                            remove_code = gr.Textbox(
                                label="删除股票代码",
                                placeholder="输入要删除的股票代码"
                            )
                            remove_btn = gr.Button("🗑️ 删除", variant="stop")
                
                gr.Markdown("---")
                
                # 批量分析
                gr.Markdown("#### 批量分析")
                
                with gr.Row():
                    batch_analyze_btn = gr.Button(
                        "🚀 开始批量分析",
                        variant="primary",
                        size="lg"
                    )
                    export_report_btn = gr.Button(
                        "📥 导出报告",
                        size="lg"
                    )
                
                batch_progress = gr.Textbox(
                    label="分析进度",
                    value="等待开始...",
                    interactive=False
                )
                
                # 分析结果
                with gr.Tab("汇总报告"):
                    summary_report = gr.Markdown(
                        value="等待分析...",
                        label="汇总报告"
                    )
                
                with gr.Tab("详细结果"):
                    detailed_results = gr.Dataframe(
                        headers=["代码", "名称", "阶段", "置信度", "状态"],
                        label="详细结果",
                        interactive=False
                    )
                
                with gr.Tab("高优先级信号"):
                    priority_signals = gr.Markdown(
                        value="等待分析...",
                        label="高优先级信号"
                    )
            
            # 预测跟踪标签页 (P2功能)
            with gr.Tab("📈 预测跟踪"):
                gr.Markdown("""
### 预测跟踪与质量报告
记录预测、自动验证、生成质量报告，实现系统自我进化。
""")
                
                with gr.Row():
                    # 左侧：预测记录和统计
                    with gr.Column(scale=1):
                        gr.Markdown("#### 📊 准确率统计")
                        
                        stats_date_range = gr.Dropdown(
                            choices=['最近7天', '最近30天', '最近90天', '全部'],
                            value='最近30天',
                            label="时间范围"
                        )
                        
                        refresh_stats_btn = gr.Button("🔄 刷新统计", variant="primary")
                        
                        # 准确率统计显示
                        accuracy_stats = gr.Markdown(
                            value="点击刷新按钮查看统计数据...",
                            label="准确率统计"
                        )
                        
                        gr.Markdown("#### 📝 质量报告")
                        
                        report_year = gr.Number(
                            value=2026,
                            label="年份",
                            precision=0
                        )
                        report_month = gr.Number(
                            value=2,
                            label="月份",
                            precision=0,
                            minimum=1,
                            maximum=12
                        )
                        
                        generate_report_btn = gr.Button("📄 生成月度报告", variant="secondary")
                        export_report_btn = gr.Button("💾 导出报告", variant="secondary")
                    
                    # 右侧：报告显示
                    with gr.Column(scale=2):
                        with gr.Tab("准确率详情"):
                            accuracy_details = gr.Markdown(
                                value="等待加载...",
                                label="准确率详情"
                            )
                        
                        with gr.Tab("质量报告"):
                            quality_report_display = gr.Markdown(
                                value="点击生成报告按钮...",
                                label="质量报告"
                            )
                        
                        with gr.Tab("预测记录"):
                            prediction_records = gr.Dataframe(
                                headers=["ID", "股票", "预测阶段", "置信度", "日期", "验证状态"],
                                label="预测记录",
                                interactive=False
                            )
                
                # 定义回调函数
                def get_accuracy_stats(date_range: str) -> Tuple[str, str]:
                    """获取准确率统计"""
                    try:
                        # 计算日期范围
                        from datetime import datetime, timedelta
                        end_date = datetime.now().strftime("%Y-%m-%d")
                        
                        if date_range == '最近7天':
                            start_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
                        elif date_range == '最近30天':
                            start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
                        elif date_range == '最近90天':
                            start_date = (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d")
                        else:
                            start_date = None
                        
                        # 获取统计数据
                        stats = self.prediction_tracker.get_accuracy_stats(
                            start_date=start_date,
                            end_date=end_date
                        )
                        
                        # 格式化统计摘要
                        summary = f"""
## 📊 准确率统计 ({date_range})

### 整体统计
- **总预测数**: {stats['overall']['total']}
- **正确数**: {stats['overall']['correct']}
- **准确率**: {stats['overall']['accuracy']:.2f}%
- **平均置信度**: {stats['overall'].get('avg_confidence', 0):.2f}

"""
                        
                        # 格式化详细信息
                        details = "## 📈 按阶段统计\n\n"
                        if stats.get('by_stage'):
                            details += "| 阶段 | 总数 | 正确 | 准确率 |\n"
                            details += "|------|------|------|--------|\n"
                            for stage, data in stats['by_stage'].items():
                                details += f"| {stage} | {data['total']} | {data['correct']} | {data['accuracy']:.2f}% |\n"
                        else:
                            details += "暂无数据\n"
                        
                        details += "\n## 📊 按置信度统计\n\n"
                        if stats.get('by_confidence'):
                            details += "| 置信度 | 总数 | 正确 | 准确率 |\n"
                            details += "|--------|------|------|--------|\n"
                            for conf, data in stats['by_confidence'].items():
                                details += f"| {conf} | {data['total']} | {data['correct']} | {data['accuracy']:.2f}% |\n"
                        else:
                            details += "暂无数据\n"
                        
                        return summary, details
                        
                    except Exception as e:
                        error_msg = f"❌ 获取统计失败: {str(e)}"
                        return error_msg, error_msg
                
                def generate_quality_report(year: int, month: int) -> str:
                    """生成质量报告"""
                    try:
                        # 生成月度报告
                        report = self.quality_reporter.generate_monthly_report(
                            year=int(year),
                            month=int(month)
                        )
                        
                        # 格式化报告
                        stats = report['statistics']
                        overall = stats.get('overall', {})
                        
                        report_md = f"""
# 预测质量报告 - {year}年{month}月

**生成时间**: {report['generated_at']}

---

## 📊 整体统计

- **总预测数**: {overall.get('total', 0)}
- **正确数**: {overall.get('correct', 0)}
- **准确率**: {overall.get('accuracy', 0):.2f}%
- **平均置信度**: {overall.get('avg_confidence', 0):.2f}

---

## ❌ 错误分析

"""
                        
                        error_analysis = report.get('error_analysis', {})
                        if error_analysis.get('total_errors', 0) > 0:
                            report_md += f"- **错误总数**: {error_analysis['total_errors']}\n"
                            report_md += f"- **错误率**: {error_analysis['error_rate']*100:.2f}%\n\n"
                            
                            if error_analysis.get('error_patterns'):
                                report_md += "### 常见错误模式\n\n"
                                for pattern, count in list(error_analysis['error_patterns'].items())[:5]:
                                    report_md += f"- {pattern}: {count}次\n"
                        else:
                            report_md += "暂无错误记录\n"
                        
                        report_md += "\n---\n\n## 💡 改进建议\n\n"
                        
                        suggestions = report.get('suggestions', [])
                        if suggestions:
                            for suggestion in suggestions[:5]:
                                report_md += f"- {suggestion}\n"
                        else:
                            report_md += "暂无建议\n"
                        
                        report_md += "\n---\n\n## ⚠️ 警告\n\n"
                        
                        warnings = report.get('warnings', [])
                        if warnings:
                            for warning in warnings:
                                level_emoji = {'critical': '🔴', 'warning': '🟡', 'info': '🔵'}.get(warning['level'], '⚪')
                                report_md += f"{level_emoji} **[{warning['level'].upper()}]** {warning['message']}\n"
                                report_md += f"   - 建议: {warning['recommendation']}\n\n"
                        else:
                            report_md += "✅ 无警告\n"
                        
                        return report_md
                        
                    except Exception as e:
                        return f"❌ 生成报告失败: {str(e)}"
                
                def export_quality_report(year: int, month: int) -> str:
                    """导出质量报告"""
                    try:
                        # 生成报告
                        report = self.quality_reporter.generate_monthly_report(
                            year=int(year),
                            month=int(month)
                        )
                        
                        # 导出为Markdown
                        import os
                        os.makedirs("reports", exist_ok=True)
                        
                        md_path = f"reports/quality_report_{year}_{month:02d}.md"
                        self.quality_reporter.export_report(report, md_path, format='markdown')
                        
                        json_path = f"reports/quality_report_{year}_{month:02d}.json"
                        self.quality_reporter.export_report(report, json_path, format='json')
                        
                        return f"✅ 报告已导出:\n- {md_path}\n- {json_path}"
                        
                    except Exception as e:
                        return f"❌ 导出失败: {str(e)}"
                
                def get_prediction_records() -> List[List]:
                    """获取预测记录"""
                    try:
                        # 获取最近100条记录
                        import sqlite3
                        conn = sqlite3.connect("data/stock_analysis.db")
                        cursor = conn.cursor()
                        
                        cursor.execute("""
                            SELECT id, stock_code, stock_name, predicted_stage, 
                                   confidence, prediction_date, verified
                            FROM prediction_records
                            ORDER BY prediction_date DESC
                            LIMIT 100
                        """)
                        
                        records = []
                        for row in cursor.fetchall():
                            record_id, code, name, stage, conf, date, verified = row
                            status = "已验证" if verified else "待验证"
                            records.append([
                                record_id,
                                f"{name}({code})",
                                stage,
                                f"{conf:.2f}",
                                date,
                                status
                            ])
                        
                        conn.close()
                        return records
                        
                    except Exception as e:
                        logger.error(f"Error getting prediction records: {str(e)}")
                        return []
                
                # 绑定事件
                refresh_stats_btn.click(
                    fn=get_accuracy_stats,
                    inputs=[stats_date_range],
                    outputs=[accuracy_stats, accuracy_details]
                )
                
                generate_report_btn.click(
                    fn=generate_quality_report,
                    inputs=[report_year, report_month],
                    outputs=[quality_report_display]
                )
                
                export_report_btn.click(
                    fn=export_quality_report,
                    inputs=[report_year, report_month],
                    outputs=[quality_report_display]
                )
                
                # 初始加载
                app.load(
                    fn=get_accuracy_stats,
                    inputs=[stats_date_range],
                    outputs=[accuracy_stats, accuracy_details]
                )
            
            # 日志查看器标签页
            with gr.Tab("📄 日志查看器"):
                gr.Markdown("""
### 系统日志查看器
查看系统运行日志，帮助排查问题和监控系统状态。
""")
                
                with gr.Row():
                    with gr.Column(scale=1):
                        log_level_filter = gr.Dropdown(
                            choices=['ALL', 'INFO', 'WARNING', 'ERROR'],
                            value='ALL',
                            label="日志级别"
                        )
                        log_search = gr.Textbox(
                            label="搜索关键词",
                            placeholder="输入关键词搜索日志..."
                        )
                        log_limit = gr.Slider(
                            minimum=10,
                            maximum=500,
                            value=100,
                            step=10,
                            label="显示行数"
                        )
                        refresh_log_btn = gr.Button("🔄 刷新日志", variant="primary")
                    
                    with gr.Column(scale=3):
                        log_display = gr.Textbox(
                            label="日志内容",
                            lines=25,
                            max_lines=50,
                            interactive=False
                        )
            
            # 桥接增强标签页
            with gr.Tab("🌉 桥接增强"):
                gr.Markdown("""
### 混合桥接系统
支持手动和自动两种模式桥接到云端LLM进行增强分析。
""")
                
                with gr.Row():
                    # 模式切换
                    with gr.Column(scale=1):
                        gr.Markdown("#### ⚙️ 桥接模式")
                        
                        bridge_mode = gr.Radio(
                            choices=["手动模式", "自动模式"],
                            value="手动模式",
                            label="选择桥接模式",
                            info="手动模式：复制粘贴到AI对话框 | 自动模式：直接调用API"
                        )
                        
                        bridge_status = gr.Markdown(
                            value="**当前模式**: 手动模式\n\n手动模式下，您需要将TO AI文本复制到AI对话框，然后将AI响应粘贴到FROM AI文本框。",
                            label="模式说明"
                        )
                
                # 手动模式界面
                with gr.Group(visible=True) as manual_mode_group:
                    gr.Markdown("#### 📤 手动桥接")
                    
                    with gr.Row():
                        with gr.Column():
                            to_ai_text = gr.Textbox(
                                label="TO AI - 复制此内容到AI对话框",
                                lines=15,
                                max_lines=20,
                                interactive=False,
                                placeholder="点击下方'生成TO AI文本'按钮后，此处将显示需要发送给AI的内容..."
                            )
                            
                            generate_to_ai_btn = gr.Button(
                                "🔄 生成TO AI文本",
                                variant="primary"
                            )
                        
                        with gr.Column():
                            from_ai_text = gr.Textbox(
                                label="FROM AI - 粘贴AI的响应到此处",
                                lines=15,
                                max_lines=20,
                                placeholder="将AI的响应粘贴到此处，然后点击'解析响应'按钮..."
                            )
                            
                            parse_response_btn = gr.Button(
                                "✅ 解析响应",
                                variant="primary"
                            )
                    
                    manual_result = gr.Markdown(
                        label="解析结果",
                        value="等待解析..."
                    )
                
                # 自动模式界面
                with gr.Group(visible=False) as auto_mode_group:
                    gr.Markdown("#### 🤖 自动桥接")
                    
                    with gr.Row():
                        # API配置面板
                        with gr.Column(scale=1):
                            gr.Markdown("##### API配置")
                            
                            api_provider = gr.Dropdown(
                                choices=["OpenAI", "DeepSeek", "通义千问", "Kimi", "Azure OpenAI"],
                                value="OpenAI",
                                label="API提供商"
                            )
                            
                            api_endpoint = gr.Textbox(
                                label="API端点",
                                placeholder="https://api.openai.com/v1",
                                value="https://api.openai.com/v1"
                            )
                            
                            api_key = gr.Textbox(
                                label="API密钥",
                                placeholder="sk-...",
                                type="password"
                            )
                            
                            api_model = gr.Textbox(
                                label="模型名称",
                                placeholder="gpt-4",
                                value="gpt-4"
                            )
                            
                            test_api_btn = gr.Button("🔍 测试连接", size="sm")
                            save_api_btn = gr.Button("💾 保存配置", variant="primary")
                            
                            api_config_status = gr.Textbox(
                                label="配置状态",
                                interactive=False,
                                value="未配置"
                            )
                        
                        # 调用状态和响应
                        with gr.Column(scale=2):
                            gr.Markdown("##### 调用状态")
                            
                            call_api_btn = gr.Button(
                                "🚀 调用API",
                                variant="primary",
                                size="lg"
                            )
                            
                            call_status = gr.Textbox(
                                label="调用状态",
                                interactive=False,
                                value="等待调用..."
                            )
                            
                            raw_response = gr.Textbox(
                                label="原始响应",
                                lines=10,
                                max_lines=15,
                                interactive=False
                            )
                            
                            auto_result = gr.Markdown(
                                label="解析结果",
                                value="等待调用..."
                            )
                
                # API使用统计仪表板
                gr.Markdown("---")
                gr.Markdown("#### 📊 API使用统计")
                
                with gr.Row():
                    refresh_stats_btn = gr.Button("🔄 刷新统计", size="sm")
                    stats_days = gr.Slider(
                        minimum=7,
                        maximum=90,
                        value=30,
                        step=1,
                        label="统计天数"
                    )
                
                api_stats_display = gr.Markdown(
                    value="暂无统计数据",
                    label="统计信息"
                )
            
            # 经验库管理标签页
            with gr.Tab("📚 经验库管理"):
                gr.Markdown("""
### Campaign DNA经验库
查看和管理历史战役DNA数据，支持相似战役搜索。
""")
                
                with gr.Row():
                    # 统计信息
                    with gr.Column(scale=1):
                        gr.Markdown("#### 📊 统计信息")
                        exp_stats = gr.Markdown(
                            value="加载中...",
                            label="经验库统计"
                        )
                        refresh_exp_btn = gr.Button("🔄 刷新统计", variant="secondary")
                        
                        gr.Markdown("#### 🔍 搜索条件")
                        search_stock_code = gr.Textbox(
                            label="股票代码",
                            placeholder="例如: 600519"
                        )
                        search_sector = gr.Textbox(
                            label="板块",
                            placeholder="例如: 白酒"
                        )
                        search_min_return = gr.Slider(
                            minimum=-1.0,
                            maximum=2.0,
                            value=0.0,
                            step=0.1,
                            label="最小收益率"
                        )
                        search_btn = gr.Button("🔍 搜索战役", variant="primary")
                    
                    # 搜索结果
                    with gr.Column(scale=2):
                        gr.Markdown("#### 📋 搜索结果")
                        search_results = gr.Dataframe(
                            headers=["代码", "名称", "板块", "开始日期", "结束日期", "收益率", "置信度"],
                            label="战役列表",
                            interactive=False
                        )
                        
                        gr.Markdown("#### 📈 战役详情")
                        campaign_detail = gr.Markdown(
                            value="选择一个战役查看详情...",
                            label="详细信息"
                        )
            
            # API配置标签页
            with gr.Tab("⚙️ API配置"):
                gr.Markdown("""
### API配置管理
配置和管理云端LLM API，支持多提供商。所有API密钥均采用AES-256加密存储。
""")
                
                with gr.Row():
                    # 左侧：配置表单
                    with gr.Column(scale=1):
                        gr.Markdown("#### 📝 配置信息")
                        
                        config_provider = gr.Dropdown(
                            choices=["OpenAI", "DeepSeek", "通义千问 (Qwen)", "Kimi", "Azure OpenAI"],
                            value="OpenAI",
                            label="API提供商",
                            info="选择您要配置的API提供商"
                        )
                        
                        config_endpoint = gr.Textbox(
                            label="API端点",
                            placeholder="https://api.openai.com/v1",
                            value="https://api.openai.com/v1",
                            info="API服务的基础URL"
                        )
                        
                        config_key = gr.Textbox(
                            label="API密钥",
                            placeholder="sk-...",
                            type="password",
                            info="您的API密钥（加密存储）"
                        )
                        
                        config_model = gr.Textbox(
                            label="模型名称",
                            placeholder="gpt-4",
                            value="gpt-4",
                            info="要使用的模型名称"
                        )
                        
                        with gr.Row():
                            config_max_tokens = gr.Number(
                                label="最大Token数",
                                value=2000,
                                minimum=100,
                                maximum=8000,
                                step=100
                            )
                            
                            config_temperature = gr.Slider(
                                label="Temperature",
                                minimum=0.0,
                                maximum=2.0,
                                value=0.7,
                                step=0.1
                            )
                        
                        with gr.Row():
                            config_timeout = gr.Number(
                                label="超时时间(秒)",
                                value=30,
                                minimum=10,
                                maximum=120,
                                step=5
                            )
                        
                        gr.Markdown("#### 📊 调用限制（可选）")
                        
                        with gr.Row():
                            config_daily_limit = gr.Number(
                                label="每日限制",
                                value=None,
                                minimum=0,
                                step=1,
                                info="每日最大调用次数（0或空表示无限制）"
                            )
                            
                            config_monthly_limit = gr.Number(
                                label="每月限制",
                                value=None,
                                minimum=0,
                                step=1,
                                info="每月最大调用次数（0或空表示无限制）"
                            )
                        
                        with gr.Row():
                            config_test_btn = gr.Button("🔍 测试连接", size="sm")
                            config_save_btn = gr.Button("💾 保存配置", variant="primary", size="sm")
                            config_delete_btn = gr.Button("🗑️ 删除配置", variant="stop", size="sm")
                        
                        config_operation_status = gr.Textbox(
                            label="操作状态",
                            interactive=False,
                            value="等待操作..."
                        )
                    
                    # 右侧：已保存的配置列表和统计
                    with gr.Column(scale=1):
                        gr.Markdown("#### 📋 已保存的配置")
                        
                        config_refresh_btn = gr.Button("🔄 刷新列表", size="sm")
                        
                        config_list_display = gr.Dataframe(
                            headers=["提供商", "端点", "模型", "状态"],
                            label="配置列表",
                            interactive=False
                        )
                        
                        gr.Markdown("#### 📊 使用统计")
                        
                        stats_provider_select = gr.Dropdown(
                            choices=["全部"],
                            value="全部",
                            label="选择提供商"
                        )
                        
                        stats_period = gr.Slider(
                            minimum=7,
                            maximum=90,
                            value=30,
                            step=1,
                            label="统计周期（天）"
                        )
                        
                        stats_refresh_btn = gr.Button("🔄 刷新统计", variant="secondary")
                        
                        config_stats_display = gr.Markdown(
                            value="暂无统计数据",
                            label="统计信息"
                        )
                
                gr.Markdown("---")
                gr.Markdown("""
### 💡 使用提示

1. **配置步骤**：
   - 选择API提供商
   - 填写API端点和密钥
   - 设置模型参数
   - 点击"测试连接"验证配置
   - 点击"保存配置"保存

2. **安全说明**：
   - API密钥使用AES-256加密存储
   - 密钥不会在界面上明文显示
   - 建议定期更换API密钥

3. **调用限制**：
   - 设置每日/每月限制可避免超额使用
   - 达到限制后系统自动切换到手动模式
   - 限制在每天/每月开始时重置

4. **支持的提供商**：
   - **OpenAI**: GPT-4, GPT-3.5等模型
   - **DeepSeek**: DeepSeek-Chat等模型
   - **通义千问**: Qwen-Max, Qwen-Plus等模型
   - **Kimi**: Moonshot系列模型
   - **Azure OpenAI**: Azure托管的OpenAI模型
""")
            
            # 关于页面
            with gr.Tab("ℹ️ 关于"):
                gr.Markdown("""
## 关于本系统

### 核心功能
- 🎯 **战役周期识别**: 基于HMM模型识别吸筹/拉升/派发/观望四个阶段
- 🧠 **智能分析**: 结合70+项技术指标和A股特色特征
- 📊 **可视化展示**: 交互式K线图和战役阶段标注
- 💡 **投资建议**: 本地LLM生成个性化建议

### 技术架构
- **模型**: 4状态HMM + Qwen3:8B本地LLM
- **特征**: 70+项技术指标（MA, MACD, RSI, KDJ等）
- **数据**: 支持多数据源（Tushare, Akshare, Yfinance）
- **界面**: Gradio 4.0+ 交互式Web界面

### 版本信息
- **版本**: v0.5.0 (MVP)
- **更新日期**: 2024-12
- **开发状态**: 开发中

### 免责声明
本系统仅供学习和研究使用，不构成任何投资建议。股市有风险，投资需谨慎。
""")
            
            # 事件绑定
            def refresh_status():
                self._update_system_status()
                return self.get_system_status_text()
            
            refresh_btn.click(
                fn=refresh_status,
                outputs=status_display
            )
            
            analyze_btn.click(
                fn=self.analyze_stock,
                inputs=[stock_input],
                outputs=[stage_output, similar_output, advice_output, chart_output]
            )
            
            # 监控列表事件绑定
            def add_to_watchlist(code, name, sector, priority, notes):
                if not code or not name:
                    return "❌ 请输入股票代码和名称", self.get_watchlist_dataframe()
                
                success = self.watchlist_manager.add_stock(
                    stock_code=code,
                    stock_name=name,
                    sector=sector if sector else None,
                    notes=notes if notes else None,
                    priority=int(priority)
                )
                
                if success:
                    return f"✅ 成功添加 {code} ({name})", self.get_watchlist_dataframe()
                else:
                    return f"❌ 添加失败，股票可能已存在", self.get_watchlist_dataframe()
            
            def remove_from_watchlist(code):
                if not code:
                    return "❌ 请输入股票代码", self.get_watchlist_dataframe()
                
                success = self.watchlist_manager.remove_stock(code)
                
                if success:
                    return f"✅ 成功删除 {code}", self.get_watchlist_dataframe()
                else:
                    return f"❌ 删除失败，股票不存在", self.get_watchlist_dataframe()
            
            def refresh_watchlist():
                return self.get_watchlist_dataframe()
            
            add_btn.click(
                fn=add_to_watchlist,
                inputs=[add_code, add_name, add_sector, add_priority, add_notes],
                outputs=[add_status, watchlist_display]
            )
            
            remove_btn.click(
                fn=remove_from_watchlist,
                inputs=[remove_code],
                outputs=[add_status, watchlist_display]
            )
            
            refresh_list_btn.click(
                fn=refresh_watchlist,
                outputs=[watchlist_display]
            )
            
            batch_analyze_btn.click(
                fn=self.batch_analyze_watchlist,
                outputs=[batch_progress, summary_report, detailed_results, priority_signals]
            )
            
            export_report_btn.click(
                fn=self.export_batch_report,
                outputs=[batch_progress]
            )
            
            # 日志查看器事件绑定
            refresh_log_btn.click(
                fn=self.read_logs,
                inputs=[log_level_filter, log_limit, log_search],
                outputs=[log_display]
            )
            
            # 经验库管理事件绑定
            refresh_exp_btn.click(
                fn=self.get_experience_stats,
                outputs=[exp_stats]
            )
            
            search_btn.click(
                fn=self.search_campaigns,
                inputs=[search_stock_code, search_sector, search_min_return],
                outputs=[search_results, campaign_detail]
            )
            
            # 桥接增强事件绑定
            def toggle_bridge_mode(mode):
                """切换桥接模式"""
                is_manual = (mode == "手动模式")
                
                # 更新BridgeSystem模式
                from src.bridge.bridge_system import BridgeMode
                new_mode = BridgeMode.MANUAL if is_manual else BridgeMode.AUTO
                self.bridge_system.set_mode(new_mode)
                
                status_text = f"**当前模式**: {mode}\n\n"
                if is_manual:
                    status_text += "手动模式下，您需要将TO AI文本复制到AI对话框，然后将AI响应粘贴到FROM AI文本框。"
                else:
                    status_text += "自动模式下，系统将直接调用配置的API进行分析。请先配置API信息。"
                
                return (
                    gr.update(visible=is_manual),  # manual_mode_group
                    gr.update(visible=not is_manual),  # auto_mode_group
                    status_text  # bridge_status
                )
            
            def generate_to_ai_text():
                """生成TO AI文本（使用示例数据）"""
                try:
                    # 创建示例请求
                    request = self.bridge_system.create_request(
                        task_type='stage_analysis',
                        stock_code='000001',
                        stock_name='平安银行',
                        query_type=QueryType.COMPREHENSIVE,
                        context={
                            'sector': '银行',
                            'current_data': '最近20个交易日数据...',
                            'technical_indicators': '技术指标摘要...'
                        },
                        local_preprocessing={
                            'hmm_stage': 'markup',
                            'confidence': 0.85,
                            'key_features': {}
                        }
                    )
                    
                    if request:
                        result = self.bridge_system.manual_bridge(request)
                        if result['success']:
                            return result['to_ai_text']
                    
                    return "生成失败，请查看日志"
                    
                except Exception as e:
                    logger.error(f"Error generating TO AI text: {str(e)}")
                    return f"生成失败: {str(e)}"
            
            def parse_from_ai_text(from_ai):
                """解析FROM AI文本"""
                try:
                    if not from_ai or not from_ai.strip():
                        return "❌ 请先粘贴AI的响应内容"
                    
                    # 使用响应解析器解析
                    parse_result = self.bridge_system.response_parser.parse(from_ai, query_type='comprehensive')
                    
                    if parse_result['success']:
                        md = "### ✅ 解析成功\n\n"
                        md += f"**检测到的AI来源**: {parse_result.get('source', 'unknown')}\n\n"
                        md += f"**格式类型**: {parse_result.get('parse_method', 'unknown')}\n\n"
                        md += "**解析数据**:\n\n"
                        
                        import json
                        md += f"```json\n{json.dumps(parse_result.get('parsed_data', {}), ensure_ascii=False, indent=2)}\n```"
                        
                        return md
                    else:
                        return f"### ❌ 解析失败\n\n**错误信息**: {parse_result.get('alerts', ['未知错误'])[0] if parse_result.get('alerts') else '未知错误'}\n\n请检查响应格式是否正确。"
                    
                except Exception as e:
                    logger.error(f"Error parsing FROM AI text: {str(e)}")
                    return f"### ❌ 解析失败\n\n**错误**: {str(e)}"
            
            def test_api_connection(provider, endpoint, key, model):
                """测试API连接"""
                try:
                    if not all([provider, endpoint, key, model]):
                        return "❌ 请填写完整的API配置信息"
                    
                    # 简单的连接测试
                    import requests
                    headers = {
                        'Content-Type': 'application/json',
                        'Authorization': f'Bearer {key}'
                    }
                    
                    data = {
                        'model': model,
                        'messages': [{'role': 'user', 'content': 'test'}],
                        'max_tokens': 10
                    }
                    
                    response = requests.post(
                        f"{endpoint}/chat/completions",
                        headers=headers,
                        json=data,
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        return f"✅ 连接成功！提供商: {provider}, 模型: {model}"
                    else:
                        return f"❌ 连接失败: HTTP {response.status_code}"
                    
                except Exception as e:
                    return f"❌ 连接失败: {str(e)}"
            
            def save_api_config(provider, endpoint, key, model):
                """保存API配置"""
                try:
                    if not all([provider, endpoint, key, model]):
                        return "❌ 请填写完整的API配置信息"
                    
                    from src.bridge.api_config_manager import APIConfig
                    
                    config = APIConfig(
                        provider=provider.lower().replace(' ', '_'),
                        api_endpoint=endpoint,
                        api_key=key,
                        model_name=model,
                        temperature=0.7,
                        max_tokens=2000,
                        timeout=30
                    )
                    
                    success = self.bridge_system.api_config_manager.save_config(config)
                    
                    if success:
                        return f"✅ 配置已保存: {provider}"
                    else:
                        return "❌ 保存失败，请查看日志"
                    
                except Exception as e:
                    logger.error(f"Error saving API config: {str(e)}")
                    return f"❌ 保存失败: {str(e)}"
            
            def call_api_auto():
                """自动调用API"""
                try:
                    # 创建示例请求
                    request = self.bridge_system.create_request(
                        task_type='stage_analysis',
                        stock_code='000001',
                        stock_name='平安银行',
                        query_type=QueryType.COMPREHENSIVE,
                        context={
                            'sector': '银行',
                            'current_data': '最近20个交易日数据...',
                            'technical_indicators': '技术指标摘要...'
                        },
                        local_preprocessing={
                            'hmm_stage': 'markup',
                            'confidence': 0.85,
                            'key_features': {}
                        }
                    )
                    
                    if not request:
                        return "❌ 创建请求失败", "", "请求创建失败"
                    
                    # 调用API
                    response = self.bridge_system.auto_bridge(request)
                    
                    if response.success:
                        status = f"✅ 调用成功\n响应时间: {response.response_time:.2f}秒\n来源: {response.source}"
                        
                        # 格式化解析结果
                        result_md = "### ✅ 调用成功\n\n"
                        if response.parsed_data:
                            import json
                            result_md += "**解析数据**:\n\n"
                            result_md += f"```json\n{json.dumps(response.parsed_data, ensure_ascii=False, indent=2)}\n```"
                        else:
                            result_md += "**原始响应**:\n\n" + response.content
                        
                        return status, response.content, result_md
                    else:
                        status = f"❌ 调用失败\n错误: {response.error_message}"
                        return status, "", f"### ❌ 调用失败\n\n{response.error_message}"
                    
                except Exception as e:
                    logger.error(f"Error calling API: {str(e)}")
                    return f"❌ 调用失败: {str(e)}", "", f"### ❌ 调用失败\n\n{str(e)}"
            
            def refresh_api_stats(days):
                """刷新API使用统计"""
                try:
                    stats = self.bridge_system.get_api_usage_stats(days=int(days))
                    
                    if not stats:
                        return "暂无统计数据"
                    
                    md = f"### API使用统计（最近{int(days)}天）\n\n"
                    
                    if 'providers' in stats:
                        # 多个提供商
                        for provider, data in stats['providers'].items():
                            md += f"#### {provider}\n\n"
                            md += f"- **总调用次数**: {data['total_calls']}\n"
                            md += f"- **成功次数**: {data['total_success']}\n"
                            md += f"- **成功率**: {data['success_rate']:.1%}\n"
                            md += f"- **总Token消耗**: {data['total_tokens']}\n"
                            md += f"- **平均响应时间**: {data['avg_response_time']:.2f}秒\n\n"
                    else:
                        # 单个提供商
                        md += f"- **提供商**: {stats.get('provider', 'N/A')}\n"
                        md += f"- **总调用次数**: {stats.get('total_calls', 0)}\n"
                        md += f"- **成功次数**: {stats.get('total_success', 0)}\n"
                        md += f"- **成功率**: {stats.get('success_rate', 0):.1%}\n"
                        md += f"- **总Token消耗**: {stats.get('total_tokens', 0)}\n"
                        md += f"- **平均响应时间**: {stats.get('avg_response_time', 0):.2f}秒\n"
                    
                    return md
                    
                except Exception as e:
                    logger.error(f"Error refreshing API stats: {str(e)}")
                    return f"获取统计失败: {str(e)}"
            
            # 绑定桥接增强事件
            bridge_mode.change(
                fn=toggle_bridge_mode,
                inputs=[bridge_mode],
                outputs=[manual_mode_group, auto_mode_group, bridge_status]
            )
            
            generate_to_ai_btn.click(
                fn=generate_to_ai_text,
                outputs=[to_ai_text]
            )
            
            parse_response_btn.click(
                fn=parse_from_ai_text,
                inputs=[from_ai_text],
                outputs=[manual_result]
            )
            
            test_api_btn.click(
                fn=test_api_connection,
                inputs=[api_provider, api_endpoint, api_key, api_model],
                outputs=[api_config_status]
            )
            
            save_api_btn.click(
                fn=save_api_config,
                inputs=[api_provider, api_endpoint, api_key, api_model],
                outputs=[api_config_status]
            )
            
            call_api_btn.click(
                fn=call_api_auto,
                outputs=[call_status, raw_response, auto_result]
            )
            
            refresh_stats_btn.click(
                fn=refresh_api_stats,
                inputs=[stats_days],
                outputs=[api_stats_display]
            )
            
            # API配置标签页事件绑定
            def load_provider_defaults(provider):
                """加载提供商默认配置"""
                try:
                    provider_map = {
                        "OpenAI": "openai",
                        "DeepSeek": "deepseek",
                        "通义千问 (Qwen)": "qwen",
                        "Kimi": "kimi",
                        "Azure OpenAI": "azure"
                    }
                    
                    provider_key = provider_map.get(provider, "openai")
                    defaults = self.bridge_system.api_config_manager.SUPPORTED_PROVIDERS.get(provider_key, {})
                    
                    return (
                        defaults.get('default_endpoint', ''),
                        defaults.get('default_model', '')
                    )
                except Exception as e:
                    logger.error(f"Error loading provider defaults: {str(e)}")
                    return "", ""
            
            def test_api_config(provider, endpoint, key, model, max_tokens, temperature, timeout):
                """测试API配置"""
                try:
                    if not all([provider, endpoint, key, model]):
                        return "❌ 请填写完整的配置信息"
                    
                    import requests
                    headers = {
                        'Content-Type': 'application/json',
                        'Authorization': f'Bearer {key}'
                    }
                    
                    data = {
                        'model': model,
                        'messages': [{'role': 'user', 'content': 'test'}],
                        'max_tokens': min(int(max_tokens), 50),
                        'temperature': float(temperature)
                    }
                    
                    response = requests.post(
                        f"{endpoint}/chat/completions",
                        headers=headers,
                        json=data,
                        timeout=int(timeout)
                    )
                    
                    if response.status_code == 200:
                        return f"✅ 连接成功！\n提供商: {provider}\n模型: {model}\n响应时间: {response.elapsed.total_seconds():.2f}秒"
                    else:
                        return f"❌ 连接失败\nHTTP状态码: {response.status_code}\n错误信息: {response.text[:200]}"
                    
                except requests.exceptions.Timeout:
                    return f"❌ 连接超时（{timeout}秒）"
                except Exception as e:
                    return f"❌ 连接失败: {str(e)}"
            
            def save_api_config_full(provider, endpoint, key, model, max_tokens, temperature, timeout, daily_limit, monthly_limit):
                """保存完整的API配置"""
                try:
                    if not all([provider, endpoint, key, model]):
                        return "❌ 请填写完整的配置信息", get_config_list()
                    
                    from src.bridge.api_config_manager import APIConfig
                    
                    provider_map = {
                        "OpenAI": "openai",
                        "DeepSeek": "deepseek",
                        "通义千问 (Qwen)": "qwen",
                        "Kimi": "kimi",
                        "Azure OpenAI": "azure"
                    }
                    
                    provider_key = provider_map.get(provider, provider.lower().replace(' ', '_'))
                    
                    config = APIConfig(
                        provider=provider_key,
                        api_endpoint=endpoint,
                        api_key=key,
                        model_name=model,
                        max_tokens=int(max_tokens) if max_tokens else 2000,
                        temperature=float(temperature) if temperature else 0.7,
                        timeout=int(timeout) if timeout else 30,
                        daily_limit=int(daily_limit) if daily_limit and daily_limit > 0 else None,
                        monthly_limit=int(monthly_limit) if monthly_limit and monthly_limit > 0 else None
                    )
                    
                    success = self.bridge_system.api_config_manager.save_config(config)
                    
                    if success:
                        return f"✅ 配置已保存: {provider}", get_config_list()
                    else:
                        return "❌ 保存失败，请查看日志", get_config_list()
                    
                except Exception as e:
                    logger.error(f"Error saving API config: {str(e)}")
                    return f"❌ 保存失败: {str(e)}", get_config_list()
            
            def delete_api_config(provider):
                """删除API配置"""
                try:
                    if not provider:
                        return "❌ 请选择提供商", get_config_list()
                    
                    provider_map = {
                        "OpenAI": "openai",
                        "DeepSeek": "deepseek",
                        "通义千问 (Qwen)": "qwen",
                        "Kimi": "kimi",
                        "Azure OpenAI": "azure"
                    }
                    
                    provider_key = provider_map.get(provider, provider.lower().replace(' ', '_'))
                    
                    success = self.bridge_system.api_config_manager.delete_config(provider_key)
                    
                    if success:
                        return f"✅ 已删除配置: {provider}", get_config_list()
                    else:
                        return "❌ 删除失败，配置可能不存在", get_config_list()
                    
                except Exception as e:
                    logger.error(f"Error deleting API config: {str(e)}")
                    return f"❌ 删除失败: {str(e)}", get_config_list()
            
            def get_config_list():
                """获取配置列表"""
                try:
                    configs = self.bridge_system.api_config_manager.list_configs()
                    
                    if not configs:
                        return pd.DataFrame(columns=["提供商", "端点", "模型", "状态"])
                    
                    data = []
                    for config in configs:
                        status = "✅ 活跃" if config.get('is_active', True) else "❌ 禁用"
                        data.append([
                            config['provider'],
                            config['api_endpoint'],
                            config['model_name'],
                            status
                        ])
                    
                    return pd.DataFrame(data, columns=["提供商", "端点", "模型", "状态"])
                    
                except Exception as e:
                    logger.error(f"Error getting config list: {str(e)}")
                    return pd.DataFrame(columns=["提供商", "端点", "模型", "状态"])
            
            def get_config_stats(provider, days):
                """获取配置使用统计"""
                try:
                    if provider == "全部":
                        stats = self.bridge_system.get_api_usage_stats(days=int(days))
                    else:
                        provider_map = {
                            "OpenAI": "openai",
                            "DeepSeek": "deepseek",
                            "通义千问 (Qwen)": "qwen",
                            "Kimi": "kimi",
                            "Azure OpenAI": "azure"
                        }
                        provider_key = provider_map.get(provider, provider.lower().replace(' ', '_'))
                        stats = self.bridge_system.get_api_usage_stats(provider=provider_key, days=int(days))
                    
                    if not stats or (isinstance(stats, dict) and not stats):
                        return "暂无统计数据"
                    
                    md = f"### API使用统计（最近{int(days)}天）\n\n"
                    
                    if 'providers' in stats:
                        # 多个提供商
                        for prov, data in stats['providers'].items():
                            md += f"#### {prov}\n\n"
                            md += f"- **总调用次数**: {data['total_calls']}\n"
                            md += f"- **成功次数**: {data['total_success']}\n"
                            md += f"- **成功率**: {data['success_rate']:.1%}\n"
                            md += f"- **总Token消耗**: {data['total_tokens']}\n"
                            md += f"- **平均响应时间**: {data['avg_response_time']:.2f}秒\n\n"
                    else:
                        # 单个提供商
                        md += f"- **提供商**: {stats.get('provider', 'N/A')}\n"
                        md += f"- **总调用次数**: {stats.get('total_calls', 0)}\n"
                        md += f"- **成功次数**: {stats.get('total_success', 0)}\n"
                        md += f"- **成功率**: {stats.get('success_rate', 0):.1%}\n"
                        md += f"- **总Token消耗**: {stats.get('total_tokens', 0)}\n"
                        md += f"- **平均响应时间**: {stats.get('avg_response_time', 0):.2f}秒\n"
                    
                    return md
                    
                except Exception as e:
                    logger.error(f"Error getting config stats: {str(e)}")
                    return f"获取统计失败: {str(e)}"
            
            def update_provider_dropdown():
                """更新提供商下拉列表（用于统计）"""
                try:
                    configs = self.bridge_system.api_config_manager.list_configs()
                    providers = ["全部"] + [c['provider'] for c in configs]
                    return gr.update(choices=providers, value="全部")
                except:
                    return gr.update(choices=["全部"], value="全部")
            
            # 绑定API配置事件
            config_provider.change(
                fn=load_provider_defaults,
                inputs=[config_provider],
                outputs=[config_endpoint, config_model]
            )
            
            config_test_btn.click(
                fn=test_api_config,
                inputs=[config_provider, config_endpoint, config_key, config_model, 
                       config_max_tokens, config_temperature, config_timeout],
                outputs=[config_operation_status]
            )
            
            config_save_btn.click(
                fn=save_api_config_full,
                inputs=[config_provider, config_endpoint, config_key, config_model,
                       config_max_tokens, config_temperature, config_timeout,
                       config_daily_limit, config_monthly_limit],
                outputs=[config_operation_status, config_list_display]
            )
            
            config_delete_btn.click(
                fn=delete_api_config,
                inputs=[config_provider],
                outputs=[config_operation_status, config_list_display]
            )
            
            config_refresh_btn.click(
                fn=get_config_list,
                outputs=[config_list_display]
            )
            
            stats_refresh_btn.click(
                fn=get_config_stats,
                inputs=[stats_provider_select, stats_period],
                outputs=[config_stats_display]
            )
            
            # 初始化配置列表
            app.load(
                fn=get_config_list,
                outputs=[config_list_display]
            )
        
        return app
    
    def launch(
        self,
        server_name: str = "0.0.0.0",
        server_port: int = 7860,
        share: bool = False
    ):
        """启动应用"""
        logger.info(f"Launching Gradio app on {server_name}:{server_port}")
        
        app = self.create_interface()
        
        app.launch(
            server_name=server_name,
            server_port=server_port,
            share=share,
            show_error=True
        )


def main():
    """主函数"""
    try:
        app = GradioApp()
        app.launch()
    except Exception as e:
        logger.error(f"Failed to start application: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
