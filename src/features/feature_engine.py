"""
特征工程模块
提取70+项技术指标和A股特色特征
"""

import pandas as pd
import numpy as np
from typing import Optional, Dict, Any
from scipy import stats

from src.utils.log_manager import LogManager

logger = LogManager().get_logger(__name__)


class FeatureEngine:
    """特征工程引擎"""
    
    def __init__(self):
        """初始化特征引擎"""
        self.feature_names = []
    
    def extract_features(
        self,
        df: pd.DataFrame,
        stock_code: str
    ) -> pd.DataFrame:
        """
        提取所有特征
        
        Args:
            df: 股票历史数据 (OHLCV + A股特色)
            stock_code: 股票代码
        
        Returns:
            包含所有特征的DataFrame
        """
        logger.info(f"Extracting features for {stock_code}")
        
        # 复制数据避免修改原始数据
        features_df = df.copy()
        
        # 提取各类特征
        features_df = self.extract_technical_indicators(features_df)
        features_df = self.extract_advanced_indicators(features_df)
        features_df = self.extract_astock_features(features_df, stock_code)
        features_df = self.extract_fund_flow_features(features_df, stock_code)
        features_df = self.extract_chip_distribution_features(features_df)
        
        # 特征预处理
        features_df = self.handle_missing_values(features_df)
        features_df = self.normalize_features(features_df)
        
        logger.info(f"Extracted {len(self.feature_names)} features")
        return features_df
    
    def extract_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """提取基础技术指标（20项）"""
        
        # 移动平均线
        df['MA5'] = df['close'].rolling(window=5).mean()
        df['MA10'] = df['close'].rolling(window=10).mean()
        df['MA20'] = df['close'].rolling(window=20).mean()
        df['MA60'] = df['close'].rolling(window=60).mean()
        
        # 指数移动平均
        df['EMA12'] = df['close'].ewm(span=12, adjust=False).mean()
        df['EMA26'] = df['close'].ewm(span=26, adjust=False).mean()
        
        # MACD
        df['DIF'] = df['EMA12'] - df['EMA26']
        df['DEA'] = df['DIF'].ewm(span=9, adjust=False).mean()
        df['MACD'] = 2 * (df['DIF'] - df['DEA'])
        
        # RSI
        df['RSI6'] = self._calculate_rsi(df['close'], 6)
        df['RSI12'] = self._calculate_rsi(df['close'], 12)
        df['RSI24'] = self._calculate_rsi(df['close'], 24)
        
        # KDJ
        kdj = self._calculate_kdj(df)
        df['K'] = kdj['K']
        df['D'] = kdj['D']
        df['J'] = kdj['J']
        
        # 布林带
        bollinger = self._calculate_bollinger_bands(df['close'], 20, 2)
        df['BOLL_UPPER'] = bollinger['upper']
        df['BOLL_MIDDLE'] = bollinger['middle']
        df['BOLL_LOWER'] = bollinger['lower']
        df['BOLL_WIDTH'] = (bollinger['upper'] - bollinger['lower']) / bollinger['middle']
        
        # ATR (真实波动幅度)
        df['ATR'] = self._calculate_atr(df, 14)
        
        # OBV (能量潮)
        df['OBV'] = self._calculate_obv(df)
        
        return df
    
    def extract_advanced_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """提取高级技术指标（15项）"""
        
        # 威廉指标
        df['WR10'] = self._calculate_williams_r(df, 10)
        df['WR20'] = self._calculate_williams_r(df, 20)
        
        # CCI (顺势指标)
        df['CCI'] = self._calculate_cci(df, 14)
        
        # DMI
        dmi = self._calculate_dmi(df, 14)
        df['PLUS_DI'] = dmi['plus_di']
        df['MINUS_DI'] = dmi['minus_di']
        df['ADX'] = dmi['adx']
        
        # BRAR
        brar = self._calculate_brar(df, 26)
        df['AR'] = brar['ar']
        df['BR'] = brar['br']
        
        # 乖离率
        df['BIAS5'] = (df['close'] - df['MA5']) / df['MA5'] * 100
        df['BIAS10'] = (df['close'] - df['MA10']) / df['MA10'] * 100
        df['BIAS20'] = (df['close'] - df['MA20']) / df['MA20'] * 100
        
        # 心理线
        df['PSY12'] = self._calculate_psy(df, 12)
        
        # 换手率均值
        if 'turnover_rate' in df.columns:
            df['TURNOVER_5D'] = df['turnover_rate'].rolling(window=5).mean()
            df['TURNOVER_20D'] = df['turnover_rate'].rolling(window=20).mean()
        else:
            df['TURNOVER_5D'] = 0.0
            df['TURNOVER_20D'] = 0.0
        
        # 量比
        df['VOLUME_RATIO'] = self._calculate_volume_ratio(df)
        
        return df

    
    def extract_astock_features(
        self,
        df: pd.DataFrame,
        stock_code: str
    ) -> pd.DataFrame:
        """提取A股特色特征（20项）"""
        
        # 涨停基因特征
        if 'limit_up' in df.columns:
            # 历史涨停次数（20日窗口）
            df['LIMIT_UP_COUNT_20D'] = df['limit_up'].rolling(window=20).sum()
            
            # 涨停后5日收益率
            df['RETURN_AFTER_LIMIT_UP'] = 0.0
            limit_up_indices = df[df['limit_up'] == True].index
            for idx in limit_up_indices:
                if idx + 5 < len(df):
                    future_return = (df.loc[idx + 5, 'close'] - df.loc[idx, 'close']) / df.loc[idx, 'close']
                    df.loc[idx, 'RETURN_AFTER_LIMIT_UP'] = future_return
            
            # 连板次数（连续涨停）
            df['CONSECUTIVE_LIMIT_UP'] = self._calculate_consecutive_limit_up(df)
            
            # 涨停开板次数（涨停后又打开）
            df['LIMIT_UP_OPEN_COUNT'] = self._calculate_limit_up_open_count(df)
        else:
            df['LIMIT_UP_COUNT_20D'] = 0
            df['RETURN_AFTER_LIMIT_UP'] = 0.0
            df['CONSECUTIVE_LIMIT_UP'] = 0
            df['LIMIT_UP_OPEN_COUNT'] = 0
        
        # 板块效应特征（占位符，需要板块数据）
        df['SECTOR_RELATIVE_STRENGTH'] = 0.0  # 板块内相对强度
        df['SECTOR_CORRELATION'] = 0.0  # 板块联动系数
        df['SECTOR_LIMIT_UP_COUNT'] = 0  # 板块涨停家数
        
        # 市场情绪特征（占位符，需要市场数据）
        df['MARKET_LIMIT_UP_COUNT'] = 0  # 两市涨停数
        df['MARKET_LIMIT_DOWN_COUNT'] = 0  # 两市跌停数
        df['MARKET_SENTIMENT_INDEX'] = 0.0  # 市场情绪指数
        
        # 特殊标记
        df['IS_ST'] = stock_code.startswith('ST')  # ST标记
        df['IS_NEW_STOCK'] = False  # 次新股标记（简化）
        df['IS_STAR_MARKET'] = stock_code.startswith('688')  # 科创板标记
        
        # 流通盘特征（占位符）
        df['FLOAT_MARKET_CAP'] = 0.0  # 流通市值
        df['FLOAT_SHARES'] = 0.0  # 流通股本
        df['FLOAT_RATIO'] = 0.0  # 流通盘占比
        
        return df
    
    def extract_fund_flow_features(
        self,
        df: pd.DataFrame,
        stock_code: str
    ) -> pd.DataFrame:
        """提取资金流向特征（10项）"""
        
        # 主力资金特征
        if 'main_fund_flow' in df.columns:
            df['MAIN_FUND_NET_INFLOW'] = df['main_fund_flow']
            df['MAIN_FUND_NET_INFLOW_RATIO'] = df['main_fund_flow'] / df['amount']
        else:
            df['MAIN_FUND_NET_INFLOW'] = 0.0
            df['MAIN_FUND_NET_INFLOW_RATIO'] = 0.0
        
        # 北向资金特征
        if 'north_fund_flow' in df.columns:
            df['NORTH_FUND_INFLOW'] = df['north_fund_flow']
            df['NORTH_FUND_HOLDING_RATIO'] = 0.0  # 占位符
        else:
            df['NORTH_FUND_INFLOW'] = 0.0
            df['NORTH_FUND_HOLDING_RATIO'] = 0.0
        
        # 大单分析特征（基于成交额估算）
        df['BIG_ORDER_BUY'] = df['amount'] * 0.3  # 简化估算
        df['BIG_ORDER_SELL'] = df['amount'] * 0.25
        df['BIG_ORDER_NET'] = df['BIG_ORDER_BUY'] - df['BIG_ORDER_SELL']
        
        # 散户资金特征
        if 'retail_fund_flow' in df.columns:
            df['RETAIL_FUND_NET_INFLOW'] = df['retail_fund_flow']
            df['RETAIL_PARTICIPATION'] = abs(df['retail_fund_flow']) / df['amount']
        else:
            df['RETAIL_FUND_NET_INFLOW'] = 0.0
            df['RETAIL_PARTICIPATION'] = 0.0
        
        return df
    
    def extract_chip_distribution_features(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """提取筹码分布特征（5项）"""
        
        # 筹码集中度（90%成本集中度）
        df['CHIP_CONCENTRATION'] = self._calculate_chip_concentration(df, 90)
        
        # 获利盘比例
        df['PROFIT_RATIO'] = self._calculate_profit_ratio(df)
        
        # 平均持仓成本
        df['AVG_COST'] = self._calculate_avg_cost(df, 60)
        
        # 成本分布偏度和峰度
        cost_stats = self._calculate_cost_distribution_stats(df, 60)
        df['COST_SKEWNESS'] = cost_stats['skewness']
        df['COST_KURTOSIS'] = cost_stats['kurtosis']
        
        return df
    
    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """处理特征缺失值"""
        
        # 前向填充 (新版 pandas 使用 ffill() 方法)
        df = df.ffill()
        
        # 剩余缺失值用0填充
        df = df.fillna(0)
        
        return df
    
    def normalize_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """特征标准化（Z-score）"""
        
        # 获取所有数值列（排除日期和布尔列）
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        exclude_cols = ['date', 'open', 'high', 'low', 'close', 'volume', 'amount']
        
        feature_cols = [col for col in numeric_cols if col not in exclude_cols]
        
        # Z-score标准化
        for col in feature_cols:
            mean = df[col].mean()
            std = df[col].std()
            if std > 0:
                df[f'{col}_NORM'] = (df[col] - mean) / std
            else:
                df[f'{col}_NORM'] = 0
        
        # 更新特征名称列表
        self.feature_names = [f'{col}_NORM' for col in feature_cols]
        
        return df
    
    # ========== 辅助计算方法 ==========
    
    def _calculate_rsi(self, prices: pd.Series, period: int) -> pd.Series:
        """计算RSI指标"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def _calculate_kdj(self, df: pd.DataFrame, period: int = 9) -> Dict[str, pd.Series]:
        """计算KDJ指标"""
        low_min = df['low'].rolling(window=period).min()
        high_max = df['high'].rolling(window=period).max()
        
        rsv = (df['close'] - low_min) / (high_max - low_min) * 100
        
        k = rsv.ewm(com=2, adjust=False).mean()
        d = k.ewm(com=2, adjust=False).mean()
        j = 3 * k - 2 * d
        
        return {'K': k, 'D': d, 'J': j}
    
    def _calculate_bollinger_bands(
        self,
        prices: pd.Series,
        period: int,
        std_dev: float
    ) -> Dict[str, pd.Series]:
        """计算布林带"""
        middle = prices.rolling(window=period).mean()
        std = prices.rolling(window=period).std()
        
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)
        
        return {'upper': upper, 'middle': middle, 'lower': lower}
    
    def _calculate_atr(self, df: pd.DataFrame, period: int) -> pd.Series:
        """计算ATR（真实波动幅度）"""
        high_low = df['high'] - df['low']
        high_close = abs(df['high'] - df['close'].shift())
        low_close = abs(df['low'] - df['close'].shift())
        
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        
        return atr
    
    def _calculate_obv(self, df: pd.DataFrame) -> pd.Series:
        """计算OBV（能量潮）"""
        obv = (np.sign(df['close'].diff()) * df['volume']).fillna(0).cumsum()
        return obv
    
    def _calculate_williams_r(self, df: pd.DataFrame, period: int) -> pd.Series:
        """计算威廉指标"""
        high_max = df['high'].rolling(window=period).max()
        low_min = df['low'].rolling(window=period).min()
        
        wr = (high_max - df['close']) / (high_max - low_min) * -100
        return wr
    
    def _calculate_cci(self, df: pd.DataFrame, period: int) -> pd.Series:
        """计算CCI（顺势指标）"""
        tp = (df['high'] + df['low'] + df['close']) / 3
        ma = tp.rolling(window=period).mean()
        md = tp.rolling(window=period).apply(lambda x: np.abs(x - x.mean()).mean())
        
        cci = (tp - ma) / (0.015 * md)
        return cci

    
    def _calculate_dmi(self, df: pd.DataFrame, period: int) -> Dict[str, pd.Series]:
        """计算DMI指标"""
        # 计算+DM和-DM
        high_diff = df['high'].diff()
        low_diff = -df['low'].diff()
        
        plus_dm = high_diff.where((high_diff > low_diff) & (high_diff > 0), 0)
        minus_dm = low_diff.where((low_diff > high_diff) & (low_diff > 0), 0)
        
        # 计算TR
        tr = self._calculate_atr(df, 1)
        
        # 计算+DI和-DI
        plus_di = 100 * (plus_dm.rolling(window=period).sum() / tr.rolling(window=period).sum())
        minus_di = 100 * (minus_dm.rolling(window=period).sum() / tr.rolling(window=period).sum())
        
        # 计算ADX
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=period).mean()
        
        return {'plus_di': plus_di, 'minus_di': minus_di, 'adx': adx}
    
    def _calculate_brar(self, df: pd.DataFrame, period: int) -> Dict[str, pd.Series]:
        """计算BRAR指标"""
        # AR指标
        ar_numerator = (df['high'] - df['open']).rolling(window=period).sum()
        ar_denominator = (df['open'] - df['low']).rolling(window=period).sum()
        ar = (ar_numerator / ar_denominator) * 100
        
        # BR指标
        br_numerator = (df['high'] - df['close'].shift()).rolling(window=period).sum()
        br_denominator = (df['close'].shift() - df['low']).rolling(window=period).sum()
        br = (br_numerator / br_denominator) * 100
        
        return {'ar': ar, 'br': br}
    
    def _calculate_psy(self, df: pd.DataFrame, period: int) -> pd.Series:
        """计算心理线PSY"""
        up_days = (df['close'] > df['close'].shift()).rolling(window=period).sum()
        psy = (up_days / period) * 100
        return psy
    
    def _calculate_volume_ratio(self, df: pd.DataFrame) -> pd.Series:
        """计算量比"""
        avg_volume_5d = df['volume'].rolling(window=5).mean()
        volume_ratio = df['volume'] / avg_volume_5d
        return volume_ratio
    
    def _calculate_consecutive_limit_up(self, df: pd.DataFrame) -> pd.Series:
        """计算连续涨停次数"""
        consecutive = pd.Series(0, index=df.index)
        count = 0
        
        for i in range(len(df)):
            if df.iloc[i]['limit_up']:
                count += 1
            else:
                count = 0
            consecutive.iloc[i] = count
        
        return consecutive
    
    def _calculate_limit_up_open_count(self, df: pd.DataFrame) -> pd.Series:
        """计算涨停开板次数（20日窗口）"""
        # 简化实现：涨停后第二天未涨停视为开板
        limit_up_open = pd.Series(0, index=df.index)
        
        for i in range(1, len(df)):
            if df.iloc[i-1]['limit_up'] and not df.iloc[i]['limit_up']:
                limit_up_open.iloc[i] = 1
        
        return limit_up_open.rolling(window=20).sum()
    
    def _calculate_chip_concentration(
        self,
        df: pd.DataFrame,
        percentile: int
    ) -> pd.Series:
        """计算筹码集中度"""
        # 简化实现：使用价格波动范围估算
        window = 60
        price_range = df['high'].rolling(window=window).max() - df['low'].rolling(window=window).min()
        price_std = df['close'].rolling(window=window).std()
        
        concentration = 1 - (price_std / price_range)
        return concentration.fillna(0)
    
    def _calculate_profit_ratio(self, df: pd.DataFrame) -> pd.Series:
        """计算获利盘比例"""
        # 简化实现：当前价格高于60日均价的比例
        ma60 = df['close'].rolling(window=60).mean()
        profit_ratio = (df['close'] > ma60).astype(float)
        return profit_ratio
    
    def _calculate_avg_cost(self, df: pd.DataFrame, period: int) -> pd.Series:
        """计算平均持仓成本"""
        # 使用成交量加权平均价格
        vwap = (df['close'] * df['volume']).rolling(window=period).sum() / df['volume'].rolling(window=period).sum()
        return vwap
    
    def _calculate_cost_distribution_stats(
        self,
        df: pd.DataFrame,
        period: int
    ) -> Dict[str, pd.Series]:
        """计算成本分布的偏度和峰度"""
        
        def rolling_skew(x):
            if len(x) < 3:
                return 0
            return stats.skew(x)
        
        def rolling_kurt(x):
            if len(x) < 4:
                return 0
            return stats.kurtosis(x)
        
        skewness = df['close'].rolling(window=period).apply(rolling_skew)
        kurtosis = df['close'].rolling(window=period).apply(rolling_kurt)
        
        return {'skewness': skewness, 'kurtosis': kurtosis}
    
    def get_feature_vector(
        self,
        df: pd.DataFrame,
        index: int = -1
    ) -> np.ndarray:
        """
        获取指定索引的特征向量
        
        Args:
            df: 特征DataFrame
            index: 索引位置，默认-1（最后一行）
        
        Returns:
            特征向量（numpy数组）
        """
        if not self.feature_names:
            logger.warning("Feature names not set, using all numeric columns")
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            self.feature_names = [col for col in numeric_cols if col.endswith('_NORM')]
        
        feature_vector = df.iloc[index][self.feature_names].values
        return feature_vector.astype(np.float32)
    
    def get_feature_matrix(
        self,
        df: pd.DataFrame,
        start_index: int = 0,
        end_index: Optional[int] = None
    ) -> np.ndarray:
        """
        获取特征矩阵
        
        Args:
            df: 特征DataFrame
            start_index: 起始索引
            end_index: 结束索引
        
        Returns:
            特征矩阵（numpy数组）
        """
        if end_index is None:
            end_index = len(df)
        
        if not self.feature_names:
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            self.feature_names = [col for col in numeric_cols if col.endswith('_NORM')]
        
        feature_matrix = df.iloc[start_index:end_index][self.feature_names].values
        return feature_matrix.astype(np.float32)
