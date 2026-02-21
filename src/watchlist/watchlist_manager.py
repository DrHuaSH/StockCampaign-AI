"""
自选股监控列表管理器
支持添加、删除、查询自选股，并进行批量分析
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import json

from src.data.database_manager import DatabaseManager
from src.utils.log_manager import LogManager

logger = LogManager().get_logger(__name__)


@dataclass
class WatchlistStock:
    """监控列表股票数据模型"""
    
    stock_code: str
    stock_name: str
    sector: Optional[str] = None
    added_date: str = None
    notes: Optional[str] = None
    priority: int = 0  # 优先级 0-5
    
    def __post_init__(self):
        if self.added_date is None:
            self.added_date = datetime.now().strftime('%Y-%m-%d')
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    def to_json(self) -> str:
        """序列化为JSON"""
        return json.dumps(self.to_dict(), ensure_ascii=False)


class WatchlistManager:
    """自选股监控列表管理器"""
    
    def __init__(self, db_manager: DatabaseManager):
        """
        初始化监控列表管理器
        
        Args:
            db_manager: 数据库管理器
        """
        self.db_manager = db_manager
        logger.info("WatchlistManager initialized")
    
    def add_stock(
        self,
        stock_code: str,
        stock_name: str,
        sector: Optional[str] = None,
        notes: Optional[str] = None,
        priority: int = 0
    ) -> bool:
        """
        添加股票到监控列表
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            sector: 板块
            notes: 备注
            priority: 优先级 0-5
        
        Returns:
            是否添加成功
        """
        try:
            # 验证股票代码
            if not stock_code or stock_code is None:
                logger.error("Stock code cannot be empty or None")
                return False
            
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            # 检查是否已存在
            cursor.execute(
                'SELECT stock_code FROM watchlist WHERE stock_code = ?',
                (stock_code,)
            )
            
            if cursor.fetchone():
                logger.warning(f"Stock {stock_code} already in watchlist")
                return False
            
            # 添加到数据库
            cursor.execute('''
                INSERT INTO watchlist (
                    stock_code, stock_name, sector, notes, priority, added_at
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                stock_code,
                stock_name,
                sector,
                notes,
                priority,
                datetime.now().strftime('%Y-%m-%d')
            ))
            
            conn.commit()
            logger.info(f"Added stock to watchlist: {stock_code} ({stock_name})")
            return True
            
        except Exception as e:
            logger.error(f"Error adding stock to watchlist: {str(e)}")
            return False
    
    def remove_stock(self, stock_code: str) -> bool:
        """
        从监控列表移除股票
        
        Args:
            stock_code: 股票代码
        
        Returns:
            是否移除成功
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                'DELETE FROM watchlist WHERE stock_code = ?',
                (stock_code,)
            )
            
            if cursor.rowcount > 0:
                conn.commit()
                logger.info(f"Removed stock from watchlist: {stock_code}")
                return True
            else:
                logger.warning(f"Stock {stock_code} not found in watchlist")
                return False
                
        except Exception as e:
            logger.error(f"Error removing stock from watchlist: {str(e)}")
            return False
    
    def update_stock(
        self,
        stock_code: str,
        stock_name: Optional[str] = None,
        sector: Optional[str] = None,
        notes: Optional[str] = None,
        priority: Optional[int] = None
    ) -> bool:
        """
        更新监控列表中的股票信息
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            sector: 板块
            notes: 备注
            priority: 优先级
        
        Returns:
            是否更新成功
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            # 构建更新语句
            updates = []
            params = []
            
            if stock_name is not None:
                updates.append('stock_name = ?')
                params.append(stock_name)
            
            if sector is not None:
                updates.append('sector = ?')
                params.append(sector)
            
            if notes is not None:
                updates.append('notes = ?')
                params.append(notes)
            
            if priority is not None:
                updates.append('priority = ?')
                params.append(priority)
            
            if not updates:
                logger.warning("No fields to update")
                return False
            
            params.append(stock_code)
            
            cursor.execute(
                f"UPDATE watchlist SET {', '.join(updates)} WHERE stock_code = ?",
                params
            )
            
            if cursor.rowcount > 0:
                conn.commit()
                logger.info(f"Updated stock in watchlist: {stock_code}")
                return True
            else:
                logger.warning(f"Stock {stock_code} not found in watchlist")
                return False
                
        except Exception as e:
            logger.error(f"Error updating stock in watchlist: {str(e)}")
            return False
    
    def get_stock(self, stock_code: str) -> Optional[WatchlistStock]:
        """
        获取监控列表中的股票信息
        
        Args:
            stock_code: 股票代码
        
        Returns:
            股票信息，如果不存在返回None
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT stock_code, stock_name, sector, added_at, notes, priority
                FROM watchlist
                WHERE stock_code = ?
            ''', (stock_code,))
            
            row = cursor.fetchone()
            
            if row:
                return WatchlistStock(
                    stock_code=row[0],
                    stock_name=row[1],
                    sector=row[2],
                    added_date=row[3],
                    notes=row[4],
                    priority=row[5]
                )
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error getting stock from watchlist: {str(e)}")
            return None
    
    def get_all_stocks(
        self,
        sector: Optional[str] = None,
        min_priority: int = 0,
        limit: int = 20
    ) -> List[WatchlistStock]:
        """
        获取所有监控股票
        
        Args:
            sector: 板块过滤（可选）
            min_priority: 最小优先级
            limit: 最大返回数量
        
        Returns:
            股票列表
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            # 构建查询
            query = '''
                SELECT stock_code, stock_name, sector, added_at, notes, priority
                FROM watchlist
                WHERE priority >= ?
            '''
            params = [min_priority]
            
            if sector:
                query += ' AND sector = ?'
                params.append(sector)
            
            query += ' ORDER BY priority DESC, added_at DESC LIMIT ?'
            params.append(limit)
            
            cursor.execute(query, params)
            
            stocks = []
            for row in cursor.fetchall():
                stocks.append(WatchlistStock(
                    stock_code=row[0],
                    stock_name=row[1],
                    sector=row[2],
                    added_date=row[3],
                    notes=row[4],
                    priority=row[5]
                ))
            
            logger.info(f"Retrieved {len(stocks)} stocks from watchlist")
            return stocks
            
        except Exception as e:
            logger.error(f"Error getting stocks from watchlist: {str(e)}")
            return []
    
    def get_count(self) -> int:
        """
        获取监控列表中的股票数量
        
        Returns:
            股票数量
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM watchlist')
            count = cursor.fetchone()[0]
            
            return count
            
        except Exception as e:
            logger.error(f"Error getting watchlist count: {str(e)}")
            return 0
    
    def clear_all(self) -> bool:
        """
        清空监控列表
        
        Returns:
            是否清空成功
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM watchlist')
            conn.commit()
            
            logger.info("Cleared all stocks from watchlist")
            return True
            
        except Exception as e:
            logger.error(f"Error clearing watchlist: {str(e)}")
            return False
    
    def search_stocks(
        self,
        keyword: str,
        search_in: str = 'both'
    ) -> List[WatchlistStock]:
        """
        搜索监控列表中的股票
        
        Args:
            keyword: 搜索关键词
            search_in: 搜索范围 ('code', 'name', 'both')
        
        Returns:
            匹配的股票列表
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            if search_in == 'code':
                query = '''
                    SELECT stock_code, stock_name, sector, added_at, notes, priority
                    FROM watchlist
                    WHERE stock_code LIKE ?
                    ORDER BY priority DESC
                '''
                params = (f'%{keyword}%',)
            elif search_in == 'name':
                query = '''
                    SELECT stock_code, stock_name, sector, added_at, notes, priority
                    FROM watchlist
                    WHERE stock_name LIKE ?
                    ORDER BY priority DESC
                '''
                params = (f'%{keyword}%',)
            else:  # both
                query = '''
                    SELECT stock_code, stock_name, sector, added_at, notes, priority
                    FROM watchlist
                    WHERE stock_code LIKE ? OR stock_name LIKE ?
                    ORDER BY priority DESC
                '''
                params = (f'%{keyword}%', f'%{keyword}%')
            
            cursor.execute(query, params)
            
            stocks = []
            for row in cursor.fetchall():
                stocks.append(WatchlistStock(
                    stock_code=row[0],
                    stock_name=row[1],
                    sector=row[2],
                    added_date=row[3],
                    notes=row[4],
                    priority=row[5]
                ))
            
            logger.info(f"Found {len(stocks)} stocks matching '{keyword}'")
            return stocks
            
        except Exception as e:
            logger.error(f"Error searching watchlist: {str(e)}")
            return []
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取监控列表统计信息
        
        Returns:
            统计信息字典
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            # 总数
            cursor.execute('SELECT COUNT(*) FROM watchlist')
            total_count = cursor.fetchone()[0]
            
            # 按板块统计
            cursor.execute('''
                SELECT sector, COUNT(*)
                FROM watchlist
                GROUP BY sector
                ORDER BY COUNT(*) DESC
            ''')
            sector_distribution = dict(cursor.fetchall())
            
            # 按优先级统计
            cursor.execute('''
                SELECT priority, COUNT(*)
                FROM watchlist
                GROUP BY priority
                ORDER BY priority DESC
            ''')
            priority_distribution = dict(cursor.fetchall())
            
            return {
                'total_count': total_count,
                'sector_distribution': sector_distribution,
                'priority_distribution': priority_distribution
            }
            
        except Exception as e:
            logger.error(f"Error getting watchlist statistics: {str(e)}")
            return {
                'total_count': 0,
                'sector_distribution': {},
                'priority_distribution': {}
            }

    def filter_by_sector(self, sector: str) -> List[WatchlistStock]:
        """
        按板块过滤股票
        
        Args:
            sector: 板块名称
        
        Returns:
            匹配的股票列表
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT stock_code, stock_name, sector, added_at, notes, priority
                FROM watchlist
                WHERE sector = ?
                ORDER BY priority DESC
            ''', (sector,))
            
            stocks = []
            for row in cursor.fetchall():
                stocks.append(WatchlistStock(
                    stock_code=row[0],
                    stock_name=row[1],
                    sector=row[2],
                    added_date=row[3],
                    notes=row[4],
                    priority=row[5]
                ))
            
            logger.info(f"Found {len(stocks)} stocks in sector '{sector}'")
            return stocks
            
        except Exception as e:
            logger.error(f"Error filtering by sector: {str(e)}")
            return []
    
    def get_sector_distribution(self) -> Dict[str, int]:
        """
        获取板块分布
        
        Returns:
            板块到股票数量的映射
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT sector, COUNT(*)
                FROM watchlist
                GROUP BY sector
                ORDER BY COUNT(*) DESC
            ''')
            
            return dict(cursor.fetchall())
            
        except Exception as e:
            logger.error(f"Error getting sector distribution: {str(e)}")
            return {}
    
    def get_priority_distribution(self) -> Dict[int, int]:
        """
        获取优先级分布
        
        Returns:
            优先级到股票数量的映射
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT priority, COUNT(*)
                FROM watchlist
                GROUP BY priority
                ORDER BY priority DESC
            ''')
            
            return dict(cursor.fetchall())
            
        except Exception as e:
            logger.error(f"Error getting priority distribution: {str(e)}")
            return {}
