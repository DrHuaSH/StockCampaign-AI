"""
数据库备份与清理管理器
支持数据库备份、恢复和定期清理
"""

import os
import shutil
import zipfile
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from pathlib import Path

from src.data.database_manager import DatabaseManager
from src.utils.log_manager import LogManager

logger = LogManager().get_logger(__name__)


class BackupManager:
    """数据库备份与清理管理器"""
    
    def __init__(
        self,
        db_manager: DatabaseManager,
        backup_dir: str = "backups",
        max_backups: int = 10
    ):
        """
        初始化备份管理器
        
        Args:
            db_manager: 数据库管理器
            backup_dir: 备份目录
            max_backups: 最大备份数量
        """
        self.db_manager = db_manager
        self.backup_dir = backup_dir
        self.max_backups = max_backups
        
        # 创建备份目录
        os.makedirs(backup_dir, exist_ok=True)
        
        logger.info(f"BackupManager initialized: backup_dir={backup_dir}, max_backups={max_backups}")
    
    def create_backup(self, backup_name: Optional[str] = None) -> str:
        """
        创建数据库备份
        
        Args:
            backup_name: 备份名称（可选，默认使用时间戳）
        
        Returns:
            备份文件路径
        """
        try:
            # 生成备份文件名
            if backup_name is None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup_name = f"backup_{timestamp}"
            
            backup_path = os.path.join(self.backup_dir, f"{backup_name}.zip")
            
            logger.info(f"Creating backup: {backup_path}")
            
            # 创建ZIP文件
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # 备份SQLite数据库
                db_path = self.db_manager.db_path
                if os.path.exists(db_path):
                    zipf.write(db_path, os.path.basename(db_path))
                    logger.info(f"Added database to backup: {db_path}")
                
                # 备份ChromaDB数据（如果存在）
                chroma_dir = "data/chromadb"
                if os.path.exists(chroma_dir):
                    for root, dirs, files in os.walk(chroma_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, "data")
                            zipf.write(file_path, arcname)
                    logger.info(f"Added ChromaDB to backup: {chroma_dir}")
                
                # 备份配置文件
                config_file = "config/config.yaml"
                if os.path.exists(config_file):
                    zipf.write(config_file, "config.yaml")
                    logger.info(f"Added config to backup: {config_file}")
            
            logger.info(f"Backup created successfully: {backup_path}")
            
            # 清理旧备份
            self._cleanup_old_backups()
            
            return backup_path
            
        except Exception as e:
            logger.error(f"Error creating backup: {str(e)}")
            raise
    
    def restore_backup(self, backup_path: str, overwrite: bool = True) -> bool:
        """
        恢复数据库备份

        Args:
            backup_path: 备份文件路径
            overwrite: 是否覆盖现有数据库

        Returns:
            是否恢复成功
        """
        try:
            if not os.path.exists(backup_path):
                logger.error(f"Backup file not found: {backup_path}")
                return False

            if not overwrite and os.path.exists(self.db_manager.db_path):
                logger.warning("Database exists and overwrite=False")
                return False

            logger.info(f"Restoring backup: {backup_path}")

            # 创建临时目录
            temp_dir = os.path.join(self.backup_dir, "temp_restore")
            os.makedirs(temp_dir, exist_ok=True)

            try:
                # 解压备份文件
                with zipfile.ZipFile(backup_path, 'r') as zipf:
                    zipf.extractall(temp_dir)

                # 恢复SQLite数据库
                db_name = os.path.basename(self.db_manager.db_path)
                temp_db_path = os.path.join(temp_dir, db_name)

                if os.path.exists(temp_db_path):
                    # 备份当前数据库
                    if os.path.exists(self.db_manager.db_path):
                        current_backup = f"{self.db_manager.db_path}.before_restore"
                        shutil.copy2(self.db_manager.db_path, current_backup)
                        logger.info(f"Current database backed up to: {current_backup}")

                    # 恢复数据库
                    shutil.copy2(temp_db_path, self.db_manager.db_path)
                    logger.info(f"Database restored: {self.db_manager.db_path}")

                # 恢复ChromaDB数据
                temp_chroma_dir = os.path.join(temp_dir, "chromadb")
                chroma_dir = "data/chromadb"

                if os.path.exists(temp_chroma_dir):
                    # 备份当前ChromaDB
                    if os.path.exists(chroma_dir):
                        current_chroma_backup = f"{chroma_dir}.before_restore"
                        if os.path.exists(current_chroma_backup):
                            shutil.rmtree(current_chroma_backup)
                        shutil.copytree(chroma_dir, current_chroma_backup)
                        logger.info(f"Current ChromaDB backed up to: {current_chroma_backup}")

                        # 删除当前ChromaDB
                        shutil.rmtree(chroma_dir)

                    # 恢复ChromaDB
                    shutil.copytree(temp_chroma_dir, chroma_dir)
                    logger.info(f"ChromaDB restored: {chroma_dir}")

                # 恢复配置文件
                temp_config = os.path.join(temp_dir, "config.yaml")
                config_file = "config/config.yaml"

                if os.path.exists(temp_config):
                    # 备份当前配置
                    if os.path.exists(config_file):
                        current_config_backup = f"{config_file}.before_restore"
                        shutil.copy2(config_file, current_config_backup)
                        logger.info(f"Current config backed up to: {current_config_backup}")

                    # 恢复配置
                    os.makedirs(os.path.dirname(config_file), exist_ok=True)
                    shutil.copy2(temp_config, config_file)
                    logger.info(f"Config restored: {config_file}")

                logger.info("Backup restored successfully")
                return True

            finally:
                # 清理临时目录
                if os.path.exists(temp_dir):
                    shutil.rmtree(temp_dir)

        except Exception as e:
            logger.error(f"Error restoring backup: {str(e)}")
            return False

    
    def list_backups(self) -> List[dict]:
        """
        列出所有备份
        
        Returns:
            备份列表，每个备份包含名称、路径、大小、创建时间
        """
        backups = []
        
        try:
            for filename in os.listdir(self.backup_dir):
                if filename.endswith('.zip'):
                    filepath = os.path.join(self.backup_dir, filename)
                    stat = os.stat(filepath)
                    
                    backups.append({
                        'name': filename,
                        'path': filepath,
                        'size': stat.st_size,
                        'size_mb': round(stat.st_size / (1024 * 1024), 2),
                        'created_at': datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S')
                    })
            
            # 按创建时间排序
            backups.sort(key=lambda x: x['created_at'], reverse=True)
            
        except Exception as e:
            logger.error(f"Error listing backups: {str(e)}")
        
        return backups
    
    def delete_backup(self, backup_path: str) -> bool:
        """
        删除指定备份
        
        Args:
            backup_path: 备份文件路径
        
        Returns:
            是否删除成功
        """
        try:
            if os.path.exists(backup_path):
                os.remove(backup_path)
                logger.info(f"Backup deleted: {backup_path}")
                return True
            else:
                logger.warning(f"Backup not found: {backup_path}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting backup: {str(e)}")
            return False
    
    def _cleanup_old_backups(self):
        """清理旧备份，保留最新的N个"""
        try:
            backups = self.list_backups()
            
            if len(backups) > self.max_backups:
                # 删除多余的旧备份
                for backup in backups[self.max_backups:]:
                    self.delete_backup(backup['path'])
                    logger.info(f"Old backup cleaned up: {backup['name']}")
                    
        except Exception as e:
            logger.error(f"Error cleaning up old backups: {str(e)}")
    
    def cleanup_old_backups(self, days: Optional[int] = None, max_count: Optional[int] = None) -> int:
        """
        清理旧备份
        
        Args:
            days: 保留天数（可选）
            max_count: 最大保留数量（可选）
        
        Returns:
            删除的备份数量
        """
        try:
            deleted_count = 0
            backups = self.list_backups()
            
            if days is not None:
                # 按天数清理
                cutoff_date = datetime.now() - timedelta(days=days)
                for backup in backups:
                    backup_date = datetime.strptime(backup['created_at'], '%Y-%m-%d %H:%M:%S')
                    if backup_date < cutoff_date:
                        if self.delete_backup(backup['path']):
                            deleted_count += 1
            
            if max_count is not None:
                # 按数量清理
                if len(backups) > max_count:
                    for backup in backups[max_count:]:
                        if self.delete_backup(backup['path']):
                            deleted_count += 1
            
            logger.info(f"Cleaned up {deleted_count} old backups")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Error cleaning up old backups: {str(e)}")
            return 0
    
    def cleanup_old_data(self, days: int = 365) -> dict:
        """
        清理超过指定天数的历史数据
        
        Args:
            days: 保留天数
        
        Returns:
            清理统计信息
        """
        try:
            cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            
            logger.info(f"Cleaning up data older than {cutoff_date}")
            
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            stats = {
                'campaigns_deleted': 0,
                'predictions_deleted': 0,
                'classifications_deleted': 0
            }
            
            # 清理旧的战役记录
            cursor.execute('''
                DELETE FROM campaigns
                WHERE end_date < ?
            ''', (cutoff_date,))
            stats['campaigns_deleted'] = cursor.rowcount
            
            # 清理旧的预测记录
            cursor.execute('''
                DELETE FROM predictions
                WHERE prediction_date < ?
            ''', (cutoff_date,))
            stats['predictions_deleted'] = cursor.rowcount
            
            # 清理旧的分类决策记录
            cursor.execute('''
                DELETE FROM task_classifications
                WHERE created_at < ?
            ''', (cutoff_date,))
            stats['classifications_deleted'] = cursor.rowcount
            
            conn.commit()
            
            logger.info(f"Data cleanup completed: {stats}")
            
            # 执行VACUUM优化数据库
            cursor.execute('VACUUM')
            logger.info("Database vacuumed")
            
            return stats
            
        except Exception as e:
            logger.error(f"Error cleaning up old data: {str(e)}")
            return {}
    
    def clean_old_data(self, days: int, tables: Optional[List[str]] = None) -> int:
        """
        清理超过指定天数的历史数据（支持指定表）
        
        Args:
            days: 保留天数
            tables: 要清理的表列表（可选，默认清理所有表）
        
        Returns:
            删除的总行数
        """
        try:
            cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            
            logger.info(f"Cleaning up data older than {cutoff_date}")
            
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            total_deleted = 0
            
            # 定义可清理的表
            cleanable_tables = {
                'campaigns': 'end_date',
                'predictions': 'prediction_date',
                'task_classifications': 'created_at',
                'cache_data': 'created_at',
                'temp_data': 'created_at'
            }
            
            # 如果指定了表，只清理这些表
            if tables:
                tables_to_clean = {k: v for k, v in cleanable_tables.items() if k in tables}
            else:
                tables_to_clean = cleanable_tables
            
            # 清理每个表
            for table, date_column in tables_to_clean.items():
                try:
                    cursor.execute(f'''
                        DELETE FROM {table}
                        WHERE {date_column} < ?
                    ''', (cutoff_date,))
                    deleted = cursor.rowcount
                    total_deleted += deleted
                    logger.info(f"Deleted {deleted} rows from {table}")
                except Exception as e:
                    logger.warning(f"Could not clean table {table}: {str(e)}")
            
            conn.commit()
            
            logger.info(f"Data cleanup completed: {total_deleted} rows deleted")
            
            # 执行VACUUM优化数据库
            cursor.execute('VACUUM')
            logger.info("Database vacuumed")
            
            return total_deleted
            
        except Exception as e:
            logger.error(f"Error cleaning up old data: {str(e)}")
            return 0
    def cleanup_old_backups(self, days: Optional[int] = None, max_count: Optional[int] = None) -> int:
        """
        清理旧备份

        Args:
            days: 保留天数（可选）
            max_count: 最大保留数量（可选）

        Returns:
            删除的备份数量
        """
        try:
            deleted_count = 0
            backups = self.list_backups()

            if days is not None:
                # 按天数清理
                cutoff_date = datetime.now() - timedelta(days=days)
                for backup in backups:
                    backup_date = datetime.strptime(backup['created_at'], '%Y-%m-%d %H:%M:%S')
                    if backup_date < cutoff_date:
                        if self.delete_backup(backup['path']):
                            deleted_count += 1

            if max_count is not None:
                # 按数量清理
                if len(backups) > max_count:
                    for backup in backups[max_count:]:
                        if self.delete_backup(backup['path']):
                            deleted_count += 1

            logger.info(f"Cleaned up {deleted_count} old backups")
            return deleted_count

        except Exception as e:
            logger.error(f"Error cleaning up old backups: {str(e)}")
            return 0

    def clean_old_data(self, days: int, tables: Optional[List[str]] = None) -> int:
        """
        清理超过指定天数的历史数据

        Args:
            days: 保留天数
            tables: 要清理的表列表（可选，默认清理所有表）

        Returns:
            删除的总行数
        """
        try:
            cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')

            logger.info(f"Cleaning up data older than {cutoff_date}")

            conn = self.db_manager.get_connection()
            cursor = conn.cursor()

            total_deleted = 0

            # 定义可清理的表
            cleanable_tables = {
                'campaigns': 'end_date',
                'predictions': 'prediction_date',
                'task_classifications': 'created_at',
                'cache_data': 'created_at',
                'temp_data': 'created_at'
            }

            # 如果指定了表，只清理这些表
            if tables:
                tables_to_clean = {k: v for k, v in cleanable_tables.items() if k in tables}
            else:
                tables_to_clean = cleanable_tables

            # 清理每个表
            for table, date_column in tables_to_clean.items():
                try:
                    cursor.execute(f'''
                        DELETE FROM {table}
                        WHERE {date_column} < ?
                    ''', (cutoff_date,))
                    deleted = cursor.rowcount
                    total_deleted += deleted
                    logger.info(f"Deleted {deleted} rows from {table}")
                except Exception as e:
                    logger.warning(f"Could not clean table {table}: {str(e)}")

            conn.commit()

            logger.info(f"Data cleanup completed: {total_deleted} rows deleted")

            # 执行VACUUM优化数据库
            cursor.execute('VACUUM')
            logger.info("Database vacuumed")

            return total_deleted

        except Exception as e:
            logger.error(f"Error cleaning up old data: {str(e)}")
            return 0

    
    def get_database_size(self) -> int:
        """
        获取数据库大小（字节）

        Returns:
            数据库大小（字节）
        """
        try:
            if os.path.exists(self.db_manager.db_path):
                return os.path.getsize(self.db_manager.db_path)
            return 0

        except Exception as e:
            logger.error(f"Error getting database size: {str(e)}")
            return 0

    def get_table_sizes(self) -> Dict[str, int]:
        """
        获取各表的大小

        Returns:
            表名到大小（字节）的映射
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()

            # 获取所有表名
            cursor.execute('''
                SELECT name FROM sqlite_master
                WHERE type='table' AND name NOT LIKE 'sqlite_%'
            ''')
            tables = [row[0] for row in cursor.fetchall()]

            table_sizes = {}
            for table in tables:
                cursor.execute(f'SELECT COUNT(*) FROM {table}')
                row_count = cursor.fetchone()[0]

                # 估算表大小（每行约1KB）
                estimated_size = row_count * 1024
                table_sizes[table] = estimated_size

            return table_sizes

        except Exception as e:
            logger.error(f"Error getting table sizes: {str(e)}")
            return {}
    
    def schedule_auto_backup(self, interval: str = 'weekly', day_of_week: int = 1) -> bool:
        """
        设置自动备份计划（需要配合定时任务使用）
        
        Args:
            interval: 备份间隔（'daily', 'weekly', 'monthly'）
            day_of_week: 星期几备份（0-6，0=周一）
        
        Returns:
            是否设置成功
        """
        # 这个方法提供接口，实际的定时任务需要在外部实现
        # 例如使用cron或Windows任务计划程序
        logger.info(f"Auto backup schedule set: interval={interval}, day_of_week={day_of_week}")
        return True
    
    def check_backup_needed(self, interval_days: int) -> bool:
        """
        检查是否需要备份
        
        Args:
            interval_days: 备份间隔天数
        
        Returns:
            是否需要备份
        """
        try:
            backups = self.list_backups()
            
            if not backups:
                return True
            
            last_backup_time = datetime.strptime(backups[0]['created_at'], '%Y-%m-%d %H:%M:%S')
            days_since_backup = (datetime.now() - last_backup_time).days
            
            return days_since_backup >= interval_days
            
        except Exception as e:
            logger.error(f"Error checking backup needed: {str(e)}")
            return True
    
    def auto_backup(self) -> Optional[str]:
        """
        执行自动备份
        
        Returns:
            备份文件路径，如果不需要备份返回None
        """
        try:
            # 检查是否需要备份（默认7天间隔）
            if self.check_backup_needed(interval_days=7):
                logger.info("Auto backup triggered")
                return self.create_backup()
            else:
                logger.info("Auto backup not needed")
                return None
                
        except Exception as e:
            logger.error(f"Error in auto backup: {str(e)}")
            return None
    
    def verify_backup(self, backup_path: str) -> bool:
        """
        验证备份文件完整性
        
        Args:
            backup_path: 备份文件路径
        
        Returns:
            备份是否有效
        """
        try:
            if not os.path.exists(backup_path):
                return False
            
            # 尝试打开ZIP文件
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                # 测试ZIP文件完整性
                bad_file = zipf.testzip()
                if bad_file:
                    logger.error(f"Corrupted file in backup: {bad_file}")
                    return False
                
                # 检查是否包含数据库文件
                file_list = zipf.namelist()
                has_db = any(f.endswith('.db') for f in file_list)
                
                if not has_db:
                    logger.error("No database file found in backup")
                    return False
            
            logger.info(f"Backup verified: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error verifying backup: {str(e)}")
            return False
    
    def get_database_size(self) -> int:
        """
        获取数据库大小（字节）
        
        Returns:
            数据库大小（字节）
        """
        try:
            if os.path.exists(self.db_manager.db_path):
                return os.path.getsize(self.db_manager.db_path)
            return 0
            
        except Exception as e:
            logger.error(f"Error getting database size: {str(e)}")
            return 0
    
    def get_table_sizes(self) -> Dict[str, int]:
        """
        获取各表的大小
        
        Returns:
            表名到大小（字节）的映射
        """
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            
            # 获取所有表名
            cursor.execute('''
                SELECT name FROM sqlite_master
                WHERE type='table' AND name NOT LIKE 'sqlite_%'
            ''')
            tables = [row[0] for row in cursor.fetchall()]
            
            table_sizes = {}
            for table in tables:
                cursor.execute(f'SELECT COUNT(*) FROM {table}')
                row_count = cursor.fetchone()[0]
                
                # 估算表大小（每行约1KB）
                estimated_size = row_count * 1024
                table_sizes[table] = estimated_size
            
            return table_sizes
            
        except Exception as e:
            logger.error(f"Error getting table sizes: {str(e)}")
            return {}
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取备份统计信息
        
        Returns:
            统计信息字典
        """
        try:
            backups = self.list_backups()
            db_size = self.get_database_size()
            
            return {
                'database_size': db_size,
                'database_size_mb': round(db_size / (1024 * 1024), 2),
                'backup_count': len(backups),
                'last_backup_time': backups[0]['created_at'] if backups else None,
                'total_backup_size': sum(b['size'] for b in backups),
                'total_backup_size_mb': round(sum(b['size'] for b in backups) / (1024 * 1024), 2)
            }
            
        except Exception as e:
            logger.error(f"Error getting statistics: {str(e)}")
            return {
                'database_size': 0,
                'backup_count': 0,
                'last_backup_time': None
            }
