"""
可视化模块
使用Plotly生成交互式图表
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import os

from src.utils.log_manager import LogManager

logger = LogManager().get_logger(__name__)


class VisualizationModule:
    """可视化模块 - 生成交互式图表"""
    
    # 阶段颜色映射
    STAGE_COLORS = {
        'accumulation': 'rgba(0, 128, 255, 0.2)',    # 蓝色 - 吸筹期
        'markup': 'rgba(255, 0, 0, 0.2)',            # 红色 - 拉升期
        'distribution': 'rgba(255, 165, 0, 0.2)',    # 橙色 - 派发期
        'observation': 'rgba(128, 128, 128, 0.2)'    # 灰色 - 观望期
    }
    
    STAGE_NAMES_CN = {
        'accumulation': '吸筹期',
        'markup': '拉升期',
        'distribution': '派发期',
        'observation': '观望期'
    }
    
    def __init__(self, output_dir: str = 'output/charts'):
        """
        初始化可视化模块
        
        Args:
            output_dir: 图表输出目录
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        logger.info(f"VisualizationModule initialized: output_dir={output_dir}")
    
    def plot_kline_with_campaigns(
        self,
        stock_code: str,
        stock_name: str,
        dates: List[str],
        ohlcv_data: np.ndarray,
        campaigns: List[Dict[str, Any]],
        current_stage: Optional[str] = None,
        show: bool = True
    ) -> go.Figure:
        """
        绘制K线图并叠加战役阶段标注
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            dates: 日期列表
            ohlcv_data: OHLCV数据 (N, 5)
            campaigns: 战役列表
            current_stage: 当前阶段（可选）
            show: 是否显示图表
        
        Returns:
            Plotly图表对象
        """
        logger.info(f"Plotting K-line chart for {stock_code}")
        
        # 创建子图（K线图 + 成交量）
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.03,
            row_heights=[0.7, 0.3],
            subplot_titles=(f'{stock_name} ({stock_code}) - 战役周期分析', '成交量')
        )
        
        # 1. 添加K线图
        fig.add_trace(
            go.Candlestick(
                x=dates,
                open=ohlcv_data[:, 0],
                high=ohlcv_data[:, 1],
                low=ohlcv_data[:, 2],
                close=ohlcv_data[:, 3],
                name='K线',
                increasing_line_color='red',
                decreasing_line_color='green'
            ),
            row=1, col=1
        )
        
        # 2. 添加成交量柱状图
        colors = [
            'red' if ohlcv_data[i, 3] >= ohlcv_data[i, 0] else 'green'
            for i in range(len(ohlcv_data))
        ]
        
        fig.add_trace(
            go.Bar(
                x=dates,
                y=ohlcv_data[:, 4],
                name='成交量',
                marker_color=colors,
                showlegend=False
            ),
            row=2, col=1
        )
        
        # 3. 添加战役阶段标注
        for campaign in campaigns:
            self._add_campaign_annotation(
                fig, campaign, dates, ohlcv_data
            )
        
        # 4. 如果有当前阶段，添加标注
        if current_stage:
            self._add_current_stage_marker(
                fig, current_stage, dates, ohlcv_data
            )
        
        # 5. 更新布局
        fig.update_layout(
            title=f'{stock_name} ({stock_code}) - 战役周期分析',
            xaxis_title='日期',
            yaxis_title='价格',
            xaxis2_title='日期',
            yaxis2_title='成交量',
            height=800,
            hovermode='x unified',
            xaxis_rangeslider_visible=False
        )
        
        # 6. 显示或保存
        if show:
            fig.show()
        
        return fig
    
    def _add_campaign_annotation(
        self,
        fig: go.Figure,
        campaign: Dict[str, Any],
        dates: List[str],
        ohlcv_data: np.ndarray
    ) -> None:
        """添加战役阶段标注"""
        start_date = campaign.get('start_date')
        end_date = campaign.get('end_date')
        
        # 获取各阶段时间范围
        accumulation_range = campaign.get('accumulation_range', [])
        markup_range = campaign.get('markup_range', [])
        distribution_range = campaign.get('distribution_range', [])
        
        # 添加各阶段的背景色块
        for stage, date_range in [
            ('accumulation', accumulation_range),
            ('markup', markup_range),
            ('distribution', distribution_range)
        ]:
            if len(date_range) >= 2:
                fig.add_vrect(
                    x0=date_range[0],
                    x1=date_range[1],
                    fillcolor=self.STAGE_COLORS[stage],
                    layer='below',
                    line_width=0,
                    annotation_text=self.STAGE_NAMES_CN[stage],
                    annotation_position='top left',
                    row=1, col=1
                )
    
    def _add_current_stage_marker(
        self,
        fig: go.Figure,
        stage: str,
        dates: List[str],
        ohlcv_data: np.ndarray
    ) -> None:
        """添加当前阶段标记"""
        # 在最后一个交易日添加标记
        last_date = dates[-1]
        last_price = ohlcv_data[-1, 3]  # 收盘价
        
        stage_cn = self.STAGE_NAMES_CN.get(stage, stage)
        
        fig.add_annotation(
            x=last_date,
            y=last_price,
            text=f'当前: {stage_cn}',
            showarrow=True,
            arrowhead=2,
            arrowsize=1,
            arrowwidth=2,
            arrowcolor='red',
            ax=50,
            ay=-50,
            bgcolor='yellow',
            opacity=0.8,
            row=1, col=1
        )
    
    def plot_campaign_timeline(
        self,
        campaigns: List[Dict[str, Any]],
        stock_code: str,
        stock_name: str,
        show: bool = True
    ) -> go.Figure:
        """
        绘制战役时间线图
        
        Args:
            campaigns: 战役列表
            stock_code: 股票代码
            stock_name: 股票名称
            show: 是否显示图表
        
        Returns:
            Plotly图表对象
        """
        logger.info(f"Plotting campaign timeline for {stock_code}")
        
        if not campaigns:
            logger.warning("No campaigns to plot")
            return go.Figure()
        
        fig = go.Figure()
        
        # 为每个战役添加时间线
        for i, campaign in enumerate(campaigns):
            start_date = campaign.get('start_date', '')
            end_date = campaign.get('end_date', '')
            total_return = campaign.get('total_return', 0.0)
            
            # 颜色根据收益率决定
            color = 'green' if total_return > 0 else 'red'
            
            # 添加时间线条
            fig.add_trace(go.Scatter(
                x=[start_date, end_date],
                y=[i, i],
                mode='lines+markers+text',
                name=f'战役 {i+1}',
                line=dict(color=color, width=10),
                marker=dict(size=12),
                text=['开始', '结束'],
                textposition='top center',
                hovertemplate=(
                    f'<b>战役 {i+1}</b><br>'
                    f'开始: {start_date}<br>'
                    f'结束: {end_date}<br>'
                    f'收益率: {total_return:.2%}<br>'
                    '<extra></extra>'
                )
            ))
            
            # 添加收益率标注
            mid_date = pd.to_datetime(start_date) + (
                pd.to_datetime(end_date) - pd.to_datetime(start_date)
            ) / 2
            
            fig.add_annotation(
                x=mid_date.strftime('%Y-%m-%d'),
                y=i,
                text=f'{total_return:.1%}',
                showarrow=False,
                yshift=20,
                font=dict(size=12, color=color)
            )
        
        # 更新布局
        fig.update_layout(
            title=f'{stock_name} ({stock_code}) - 历史战役时间线',
            xaxis_title='日期',
            yaxis_title='战役序号',
            height=400 + len(campaigns) * 50,
            showlegend=False,
            hovermode='closest'
        )
        
        fig.update_yaxes(
            tickmode='array',
            tickvals=list(range(len(campaigns))),
            ticktext=[f'战役 {i+1}' for i in range(len(campaigns))]
        )
        
        if show:
            fig.show()
        
        return fig
    
    def plot_feature_radar(
        self,
        current_features: Dict[str, float],
        similar_cases: List[Dict[str, Any]],
        stock_code: str,
        show: bool = True
    ) -> go.Figure:
        """
        绘制特征雷达图
        
        Args:
            current_features: 当前股票特征
            similar_cases: 相似案例列表
            stock_code: 股票代码
            show: 是否显示图表
        
        Returns:
            Plotly图表对象
        """
        logger.info(f"Plotting feature radar chart for {stock_code}")
        
        fig = go.Figure()
        
        # 特征名称
        feature_names = list(current_features.keys())
        
        # 添加当前股票的雷达图
        fig.add_trace(go.Scatterpolar(
            r=list(current_features.values()),
            theta=feature_names,
            fill='toself',
            name=f'当前 ({stock_code})',
            line_color='red'
        ))
        
        # 添加相似案例的雷达图
        colors = ['blue', 'green', 'orange']
        for i, case in enumerate(similar_cases[:3]):
            case_features = case.get('features', {})
            if case_features:
                fig.add_trace(go.Scatterpolar(
                    r=[case_features.get(f, 0) for f in feature_names],
                    theta=feature_names,
                    fill='toself',
                    name=f"案例 {i+1} ({case.get('stock_code', 'N/A')})",
                    line_color=colors[i],
                    opacity=0.6
                ))
        
        # 更新布局
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 1]
                )
            ),
            title=f'{stock_code} - 特征对比雷达图',
            showlegend=True,
            height=600
        )
        
        if show:
            fig.show()
        
        return fig

    
    def plot_fund_flow_waterfall(
        self,
        fund_flow_data: Dict[str, float],
        stock_code: str,
        stock_name: str,
        show: bool = True
    ) -> go.Figure:
        """
        绘制资金流向瀑布图
        
        Args:
            fund_flow_data: 资金流向数据 {
                'main_force': 1000000,
                'northbound': 500000,
                'retail': -300000,
                ...
            }
            stock_code: 股票代码
            stock_name: 股票名称
            show: 是否显示图表
        
        Returns:
            Plotly图表对象
        """
        logger.info(f"Plotting fund flow waterfall for {stock_code}")
        
        # 准备数据
        categories = []
        values = []
        colors = []
        
        category_names = {
            'main_force': '主力资金',
            'northbound': '北向资金',
            'big_orders': '大单资金',
            'retail': '散户资金',
            'total': '净流入'
        }
        
        # 计算总流入
        total_flow = sum(fund_flow_data.values())
        
        # 添加各类资金
        for key, name in category_names.items():
            if key == 'total':
                categories.append(name)
                values.append(total_flow)
                colors.append('blue' if total_flow > 0 else 'red')
            elif key in fund_flow_data:
                categories.append(name)
                value = fund_flow_data[key]
                values.append(value)
                colors.append('green' if value > 0 else 'red')
        
        # 创建瀑布图
        fig = go.Figure(go.Waterfall(
            name='资金流向',
            orientation='v',
            measure=['relative'] * (len(categories) - 1) + ['total'],
            x=categories,
            y=values,
            text=[f'{v/10000:.2f}万' for v in values],
            textposition='outside',
            connector={'line': {'color': 'rgb(63, 63, 63)'}},
            increasing={'marker': {'color': 'green'}},
            decreasing={'marker': {'color': 'red'}},
            totals={'marker': {'color': 'blue'}}
        ))
        
        # 更新布局
        fig.update_layout(
            title=f'{stock_name} ({stock_code}) - 资金流向分析',
            xaxis_title='资金类型',
            yaxis_title='流入金额（元）',
            height=500,
            showlegend=False
        )
        
        if show:
            fig.show()
        
        return fig
    
    def export_chart(
        self,
        fig: go.Figure,
        filename: str,
        format: str = 'png',
        width: int = 1920,
        height: int = 1080
    ) -> str:
        """
        导出图表
        
        Args:
            fig: Plotly图表对象
            filename: 文件名（不含扩展名）
            format: 格式（png, jpg, svg, html）
            width: 宽度（像素）
            height: 高度（像素）
        
        Returns:
            导出文件路径
        """
        output_path = os.path.join(self.output_dir, f'{filename}.{format}')
        
        try:
            if format == 'html':
                fig.write_html(output_path)
            else:
                fig.write_image(
                    output_path,
                    format=format,
                    width=width,
                    height=height
                )
            
            logger.info(f"Chart exported to {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error exporting chart: {str(e)}")
            raise
    
    def export_batch(
        self,
        charts: Dict[str, go.Figure],
        prefix: str = '',
        format: str = 'png'
    ) -> List[str]:
        """
        批量导出图表
        
        Args:
            charts: 图表字典 {'chart_name': fig}
            prefix: 文件名前缀
            format: 格式
        
        Returns:
            导出文件路径列表
        """
        exported_files = []
        
        for name, fig in charts.items():
            filename = f'{prefix}_{name}' if prefix else name
            try:
                output_path = self.export_chart(fig, filename, format)
                exported_files.append(output_path)
            except Exception as e:
                logger.error(f"Failed to export {name}: {str(e)}")
        
        logger.info(f"Batch export completed: {len(exported_files)} files")
        return exported_files
    
    def create_dashboard(
        self,
        stock_code: str,
        stock_name: str,
        dates: List[str],
        ohlcv_data: np.ndarray,
        campaigns: List[Dict[str, Any]],
        current_stage: str,
        key_features: Dict[str, float],
        similar_cases: List[Dict[str, Any]],
        fund_flow_data: Dict[str, float],
        show: bool = True
    ) -> go.Figure:
        """
        创建综合仪表板
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            dates: 日期列表
            ohlcv_data: OHLCV数据
            campaigns: 战役列表
            current_stage: 当前阶段
            key_features: 关键特征
            similar_cases: 相似案例
            fund_flow_data: 资金流向数据
            show: 是否显示
        
        Returns:
            Plotly图表对象
        """
        logger.info(f"Creating dashboard for {stock_code}")
        
        # 创建子图布局
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=(
                'K线图与战役阶段',
                '战役时间线',
                '特征雷达图',
                '资金流向'
            ),
            specs=[
                [{'type': 'xy'}, {'type': 'xy'}],
                [{'type': 'polar'}, {'type': 'xy'}]
            ],
            vertical_spacing=0.1,
            horizontal_spacing=0.1
        )
        
        # 1. K线图（简化版）
        fig.add_trace(
            go.Candlestick(
                x=dates[-60:],  # 最近60天
                open=ohlcv_data[-60:, 0],
                high=ohlcv_data[-60:, 1],
                low=ohlcv_data[-60:, 2],
                close=ohlcv_data[-60:, 3],
                name='K线',
                showlegend=False
            ),
            row=1, col=1
        )
        
        # 2. 战役时间线（简化版）
        for i, campaign in enumerate(campaigns[-5:]):  # 最近5个战役
            start_date = campaign.get('start_date', '')
            end_date = campaign.get('end_date', '')
            total_return = campaign.get('total_return', 0.0)
            color = 'green' if total_return > 0 else 'red'
            
            fig.add_trace(
                go.Scatter(
                    x=[start_date, end_date],
                    y=[i, i],
                    mode='lines+markers',
                    line=dict(color=color, width=8),
                    showlegend=False
                ),
                row=1, col=2
            )
        
        # 3. 特征雷达图
        feature_names = list(key_features.keys())
        fig.add_trace(
            go.Scatterpolar(
                r=list(key_features.values()),
                theta=feature_names,
                fill='toself',
                name='当前',
                showlegend=False
            ),
            row=2, col=1
        )
        
        # 4. 资金流向
        categories = list(fund_flow_data.keys())
        values = list(fund_flow_data.values())
        colors = ['green' if v > 0 else 'red' for v in values]
        
        fig.add_trace(
            go.Bar(
                x=categories,
                y=values,
                marker_color=colors,
                showlegend=False
            ),
            row=2, col=2
        )
        
        # 更新布局
        fig.update_layout(
            title=f'{stock_name} ({stock_code}) - 综合分析仪表板',
            height=1000,
            showlegend=False
        )
        
        if show:
            fig.show()
        
        return fig
