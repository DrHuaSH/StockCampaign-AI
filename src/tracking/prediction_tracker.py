"""
预测跟踪器 - 记录和验证预测结果

功能:
1. 记录预测(股票代码、预测阶段、置信度、特征向量)
2. 20个交易日后自动验证
3. 计算准确率统计
4. 用户反馈管理
5. 生成质量报告
"""

import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
import numpy as np
from pathlib import Path


@dataclass
class PredictionRecord:
    """预测记录数据类"""
    id: Optional[int] = None
    stock_code: str = ""
    stock_name: str = ""
    prediction_date: str = ""  # YYYY-MM-DD
    predicted_stage: str = ""  # 吸筹/拉升/派发/观望
    confidence: float = 0.0
    feature_vector: str = ""  # JSON序列化的特征向量
    
    # 验证相关字段
    verified: bool = False
    verification_date: Optional[str] = None
    actual_stage: Optional[str] = None
    is_correct: Optional[bool] = None
    return_5d: Optional[float] = None
    return_10d: Optional[float] = None
    return_20d: Optional[float] = None
    
    # 用户反馈
    user_feedback: Optional[str] = None  # correct/incorrect/partial
    user_comment: Optional[str] = None
    
    # 元数据
    sector: Optional[str] = None
    created_at: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PredictionRecord':
        """从字典创建"""
        return cls(**data)


class PredictionTracker:
    """
    预测跟踪器
    
    负责记录预测、验证准确性、统计分析
    """
    
    def __init__(self, db_path: str = "data/stock_analysis.db"):
        """
        初始化预测跟踪器
        
        Args:
            db_path: 数据库路径
        """
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """初始化数据库表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建预测记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prediction_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL,
                stock_name TEXT,
                prediction_date TEXT NOT NULL,
                predicted_stage TEXT NOT NULL,
                confidence REAL NOT NULL,
                feature_vector TEXT,
                
                verified INTEGER DEFAULT 0,
                verification_date TEXT,
                actual_stage TEXT,
                is_correct INTEGER,
                return_5d REAL,
                return_10d REAL,
                return_20d REAL,
                
                user_feedback TEXT,
                user_comment TEXT,
                
                sector TEXT,
                created_at TEXT NOT NULL
            )
        """)
        
        # 创建索引
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_prediction_date 
            ON prediction_records(prediction_date)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_stock_code 
            ON prediction_records(stock_code)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_verified 
            ON prediction_records(verified)
        """)
        
        conn.commit()
        conn.close()
    
    def create_prediction(
        self,
        stock_code: str,
        stock_name: str,
        predicted_stage: str,
        confidence: float,
        feature_vector: np.ndarray,
        sector: Optional[str] = None
    ) -> int:
        """
        创建预测记录
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            predicted_stage: 预测阶段
            confidence: 置信度
            feature_vector: 特征向量
            sector: 板块
            
        Returns:
            预测记录ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 序列化特征向量
        feature_json = json.dumps(feature_vector.tolist())
        
        now = datetime.now()
        prediction_date = now.strftime("%Y-%m-%d")
        created_at = now.strftime("%Y-%m-%d %H:%M:%S")
        
        try:
            cursor.execute("""
                INSERT INTO prediction_records
                (stock_code, stock_name, prediction_date, predicted_stage, 
                 confidence, feature_vector, sector, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                stock_code, stock_name, prediction_date, predicted_stage,
                confidence, feature_json, sector, created_at
            ))
            
            record_id = cursor.lastrowid
            conn.commit()
            return record_id
            
        finally:
            conn.close()
    
    def get_prediction(self, record_id: int) -> Optional[PredictionRecord]:
        """
        获取预测记录
        
        Args:
            record_id: 记录ID
            
        Returns:
            预测记录,不存在返回None
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM prediction_records WHERE id = ?
            """, (record_id,))
            
            row = cursor.fetchone()
            if row:
                return PredictionRecord(**dict(row))
            return None
            
        finally:
            conn.close()
    
    def get_predictions_by_stock(
        self,
        stock_code: str,
        limit: int = 10
    ) -> List[PredictionRecord]:
        """
        获取指定股票的预测记录
        
        Args:
            stock_code: 股票代码
            limit: 返回数量限制
            
        Returns:
            预测记录列表
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM prediction_records 
                WHERE stock_code = ?
                ORDER BY prediction_date DESC
                LIMIT ?
            """, (stock_code, limit))
            
            rows = cursor.fetchall()
            return [PredictionRecord(**dict(row)) for row in rows]
            
        finally:
            conn.close()
    
    def get_unverified_predictions(
        self,
        days_ago: int = 20
    ) -> List[PredictionRecord]:
        """
        获取需要验证的预测记录
        
        Args:
            days_ago: 多少天前的预测需要验证
            
        Returns:
            待验证的预测记录列表
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            # 计算截止日期
            cutoff_date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
            
            cursor.execute("""
                SELECT * FROM prediction_records 
                WHERE verified = 0 AND prediction_date <= ?
                ORDER BY prediction_date ASC
            """, (cutoff_date,))
            
            rows = cursor.fetchall()
            return [PredictionRecord(**dict(row)) for row in rows]
            
        finally:
            conn.close()
    
    def update_verification(
        self,
        record_id: int,
        actual_stage: str,
        is_correct: bool,
        return_5d: Optional[float] = None,
        return_10d: Optional[float] = None,
        return_20d: Optional[float] = None
    ) -> bool:
        """
        更新预测验证结果
        
        Args:
            record_id: 记录ID
            actual_stage: 实际阶段
            is_correct: 是否正确
            return_5d: 5日收益率
            return_10d: 10日收益率
            return_20d: 20日收益率
            
        Returns:
            是否更新成功
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            verification_date = datetime.now().strftime("%Y-%m-%d")
            
            cursor.execute("""
                UPDATE prediction_records
                SET verified = 1,
                    verification_date = ?,
                    actual_stage = ?,
                    is_correct = ?,
                    return_5d = ?,
                    return_10d = ?,
                    return_20d = ?
                WHERE id = ?
            """, (
                verification_date, actual_stage, int(is_correct),
                return_5d, return_10d, return_20d, record_id
            ))
            
            conn.commit()
            return cursor.rowcount > 0
            
        finally:
            conn.close()
    
    def add_user_feedback(
        self,
        record_id: int,
        feedback: str,
        comment: Optional[str] = None
    ) -> bool:
        """
        添加用户反馈
        
        Args:
            record_id: 记录ID
            feedback: 反馈类型(correct/incorrect/partial)
            comment: 反馈评论
            
        Returns:
            是否添加成功
        """
        if feedback not in ['correct', 'incorrect', 'partial']:
            raise ValueError(f"Invalid feedback: {feedback}")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE prediction_records
                SET user_feedback = ?,
                    user_comment = ?
                WHERE id = ?
            """, (feedback, comment, record_id))
            
            conn.commit()
            return cursor.rowcount > 0
            
        finally:
            conn.close()
    
    def get_accuracy_stats(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        获取准确率统计
        
        Args:
            start_date: 开始日期(YYYY-MM-DD)
            end_date: 结束日期(YYYY-MM-DD)
            
        Returns:
            统计信息字典
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # 构建查询条件
            where_clause = "WHERE verified = 1"
            params = []
            
            if start_date:
                where_clause += " AND prediction_date >= ?"
                params.append(start_date)
            if end_date:
                where_clause += " AND prediction_date <= ?"
                params.append(end_date)
            
            # 整体准确率
            cursor.execute(f"""
                SELECT 
                    COUNT(*) as total,
                    SUM(is_correct) as correct,
                    AVG(confidence) as avg_confidence
                FROM prediction_records
                {where_clause}
            """, params)
            
            row = cursor.fetchone()
            total = row[0] or 0
            correct = row[1] or 0
            avg_confidence = row[2] or 0.0
            
            overall_accuracy = (correct / total * 100) if total > 0 else 0.0
            
            # 按阶段统计
            cursor.execute(f"""
                SELECT 
                    predicted_stage,
                    COUNT(*) as total,
                    SUM(is_correct) as correct
                FROM prediction_records
                {where_clause}
                GROUP BY predicted_stage
            """, params)
            
            by_stage = {}
            for row in cursor.fetchall():
                stage, stage_total, stage_correct = row
                stage_correct = stage_correct or 0
                accuracy = (stage_correct / stage_total * 100) if stage_total > 0 else 0.0
                by_stage[stage] = {
                    'total': stage_total,
                    'correct': stage_correct,
                    'accuracy': accuracy
                }
            
            # 按置信度区间统计
            cursor.execute(f"""
                SELECT 
                    CASE 
                        WHEN confidence >= 0.8 THEN 'high'
                        WHEN confidence >= 0.6 THEN 'medium'
                        ELSE 'low'
                    END as conf_level,
                    COUNT(*) as total,
                    SUM(is_correct) as correct
                FROM prediction_records
                {where_clause}
                GROUP BY conf_level
            """, params)
            
            by_confidence = {}
            for row in cursor.fetchall():
                level, level_total, level_correct = row
                level_correct = level_correct or 0
                accuracy = (level_correct / level_total * 100) if level_total > 0 else 0.0
                by_confidence[level] = {
                    'total': level_total,
                    'correct': level_correct,
                    'accuracy': accuracy
                }
            
            # 按板块统计
            cursor.execute(f"""
                SELECT 
                    sector,
                    COUNT(*) as total,
                    SUM(is_correct) as correct
                FROM prediction_records
                {where_clause} AND sector IS NOT NULL
                GROUP BY sector
            """, params)
            
            by_sector = {}
            for row in cursor.fetchall():
                sector, sector_total, sector_correct = row
                sector_correct = sector_correct or 0
                accuracy = (sector_correct / sector_total * 100) if sector_total > 0 else 0.0
                by_sector[sector] = {
                    'total': sector_total,
                    'correct': sector_correct,
                    'accuracy': accuracy
                }
            
            return {
                'overall': {
                    'total': total,
                    'correct': correct,
                    'accuracy': overall_accuracy,
                    'avg_confidence': avg_confidence
                },
                'by_stage': by_stage,
                'by_confidence': by_confidence,
                'by_sector': by_sector
            }
            
        finally:
            conn.close()
    
    def get_recent_predictions(
        self,
        days: int = 30,
        limit: int = 100
    ) -> List[PredictionRecord]:
        """
        获取最近的预测记录
        
        Args:
            days: 最近多少天
            limit: 返回数量限制
            
        Returns:
            预测记录列表
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
            
            cursor.execute("""
                SELECT * FROM prediction_records 
                WHERE prediction_date >= ?
                ORDER BY prediction_date DESC, created_at DESC
                LIMIT ?
            """, (cutoff_date, limit))
            
            rows = cursor.fetchall()
            return [PredictionRecord(**dict(row)) for row in rows]
            
        finally:
            conn.close()
    
    def delete_old_predictions(self, days: int = 365) -> int:
        """
        删除旧的预测记录
        
        Args:
            days: 保留最近多少天的记录
            
        Returns:
            删除的记录数
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
            
            cursor.execute("""
                DELETE FROM prediction_records 
                WHERE prediction_date < ?
            """, (cutoff_date,))
            
            deleted = cursor.rowcount
            conn.commit()
            return deleted
            
        finally:
            conn.close()
