"""
ChromaDB向量数据库管理器 (ExperienceDB)

负责存储和检索历史战役DNA的向量数据。
"""

import json
import logging
import numpy as np
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict

try:
    import chromadb
    from chromadb.config import Settings
except ImportError:
    chromadb = None
    logger = logging.getLogger(__name__)
    logger.warning("ChromaDB未安装，向量数据库功能将不可用")


logger = logging.getLogger(__name__)


@dataclass
class CampaignDNA:
    """战役DNA数据模型"""
    symbol: str
    campaign_id: str
    start_date: str
    end_date: str
    duration_days: int
    total_return: float
    max_drawdown: float
    sector: str
    features: np.ndarray  # 70维特征向量
    
    # 可选字段
    limit_up_count: int = 0
    consecutive_limit_up: int = 0
    avg_volume_ratio: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（不包含numpy数组）"""
        data = asdict(self)
        data.pop('features', None)  # 移除features，单独处理
        return data
    
    def get_embedding(self) -> List[float]:
        """获取嵌入向量"""
        return self.features.tolist()


@dataclass
class SimilarCampaign:
    """相似战役数据模型"""
    campaign_dna: CampaignDNA
    similarity_score: float
    metadata: Dict[str, Any]


class ExperienceDB:
    """ChromaDB向量数据库管理器"""
    
    COLLECTION_NAME = "campaign_dna"
    
    def __init__(self, persist_directory: str = './data/chromadb'):
        """
        初始化ChromaDB向量数据库
        
        Args:
            persist_directory: 持久化存储目录
        """
        if chromadb is None:
            raise ImportError("ChromaDB未安装，请运行: pip install chromadb")
        
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        
        # 初始化ChromaDB客户端
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # 获取或创建集合
        self.collection = self.client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            metadata={"description": "股票战役周期DNA向量库"}
        )
        
        logger.info(f"ChromaDB初始化成功: {self.persist_directory}")
    
    def store_campaign_dna(
        self,
        campaign_dna: CampaignDNA,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        存储战役DNA
        
        Args:
            campaign_dna: 战役DNA对象
            metadata: 额外的元数据
        
        Returns:
            唯一标识符
        """
        try:
            # 生成唯一ID
            dna_id = f"{campaign_dna.symbol}_{campaign_dna.campaign_id}"
            
            # 准备元数据
            meta = campaign_dna.to_dict()
            if metadata:
                meta.update(metadata)
            
            # 转换数值类型为字符串（ChromaDB要求）
            meta = {k: str(v) if isinstance(v, (int, float)) else v 
                   for k, v in meta.items()}
            
            # 存储到ChromaDB
            self.collection.add(
                ids=[dna_id],
                embeddings=[campaign_dna.get_embedding()],
                metadatas=[meta],
                documents=[json.dumps(meta, ensure_ascii=False)]
            )
            
            logger.info(f"战役DNA已存储: {dna_id}")
            return dna_id
        except Exception as e:
            logger.error(f"存储战役DNA失败: {e}")
            raise
    
    def batch_store(
        self,
        campaign_dnas: List[CampaignDNA],
        metadatas: Optional[List[Dict[str, Any]]] = None
    ) -> List[str]:
        """
        批量存储战役DNA
        
        Args:
            campaign_dnas: 战役DNA列表
            metadatas: 元数据列表
        
        Returns:
            唯一标识符列表
        """
        if len(campaign_dnas) > 100:
            logger.warning(f"批量存储数量超过100个: {len(campaign_dnas)}，将分批处理")
        
        try:
            ids = []
            embeddings = []
            metas = []
            documents = []
            
            for i, dna in enumerate(campaign_dnas):
                dna_id = f"{dna.symbol}_{dna.campaign_id}"
                ids.append(dna_id)
                embeddings.append(dna.get_embedding())
                
                meta = dna.to_dict()
                if metadatas and i < len(metadatas):
                    meta.update(metadatas[i])
                
                # 转换数值类型
                meta = {k: str(v) if isinstance(v, (int, float)) else v 
                       for k, v in meta.items()}
                metas.append(meta)
                documents.append(json.dumps(meta, ensure_ascii=False))
            
            # 批量存储
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                metadatas=metas,
                documents=documents
            )
            
            logger.info(f"批量存储战役DNA: {len(ids)} 个")
            return ids
        except Exception as e:
            logger.error(f"批量存储战役DNA失败: {e}")
            raise
    
    def find_similar_campaigns(
        self,
        query_features: np.ndarray,
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[SimilarCampaign]:
        """
        查找相似战役
        
        Args:
            query_features: 查询特征向量
            top_k: 返回数量
            filters: 过滤条件（如 {"symbol": "600519.SH"}）
        
        Returns:
            相似战役列表（按相似度降序）
        """
        try:
            # 准备查询
            query_embedding = query_features.tolist()
            
            # 执行查询
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=filters
            )
            
            # 解析结果
            similar_campaigns = []
            if results['ids'] and len(results['ids'][0]) > 0:
                for i in range(len(results['ids'][0])):
                    # 提取元数据
                    metadata = results['metadatas'][0][i]
                    
                    # 重建CampaignDNA对象
                    # 注意：features需要从embedding重建
                    features = np.array(results['embeddings'][0][i]) if results.get('embeddings') else np.zeros(70)
                    
                    campaign_dna = CampaignDNA(
                        symbol=metadata.get('symbol', ''),
                        campaign_id=metadata.get('campaign_id', ''),
                        start_date=metadata.get('start_date', ''),
                        end_date=metadata.get('end_date', ''),
                        duration_days=int(metadata.get('duration_days', 0)),
                        total_return=float(metadata.get('total_return', 0.0)),
                        max_drawdown=float(metadata.get('max_drawdown', 0.0)),
                        sector=metadata.get('sector', ''),
                        features=features,
                        limit_up_count=int(metadata.get('limit_up_count', 0)),
                        consecutive_limit_up=int(metadata.get('consecutive_limit_up', 0)),
                        avg_volume_ratio=float(metadata.get('avg_volume_ratio', 0.0))
                    )
                    
                    # 计算相似度（距离转换为相似度）
                    distance = results['distances'][0][i]
                    similarity_score = 1.0 / (1.0 + distance)
                    
                    similar_campaigns.append(SimilarCampaign(
                        campaign_dna=campaign_dna,
                        similarity_score=similarity_score,
                        metadata=metadata
                    ))
            
            logger.info(f"找到 {len(similar_campaigns)} 个相似战役")
            return similar_campaigns
        except Exception as e:
            logger.error(f"查找相似战役失败: {e}")
            return []
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取数据库统计信息
        
        Returns:
            统计信息字典
        """
        try:
            count = self.collection.count()
            
            # 获取所有元数据进行统计
            if count > 0:
                results = self.collection.get(limit=count)
                metadatas = results['metadatas']
                
                # 统计板块分布
                sectors = {}
                total_return_sum = 0.0
                
                for meta in metadatas:
                    sector = meta.get('sector', 'Unknown')
                    sectors[sector] = sectors.get(sector, 0) + 1
                    total_return_sum += float(meta.get('total_return', 0.0))
                
                avg_return = total_return_sum / count if count > 0 else 0.0
                
                return {
                    'total_count': count,
                    'sector_distribution': sectors,
                    'avg_total_return': round(avg_return, 4),
                    'collection_name': self.COLLECTION_NAME
                }
            else:
                return {
                    'total_count': 0,
                    'sector_distribution': {},
                    'avg_total_return': 0.0,
                    'collection_name': self.COLLECTION_NAME
                }
        except Exception as e:
            logger.error(f"获取统计信息失败: {e}")
            return {'error': str(e)}
    
    def delete_by_id(self, dna_id: str) -> bool:
        """
        删除指定ID的战役DNA
        
        Args:
            dna_id: 战役DNA ID
        
        Returns:
            是否删除成功
        """
        try:
            self.collection.delete(ids=[dna_id])
            logger.info(f"战役DNA已删除: {dna_id}")
            return True
        except Exception as e:
            logger.error(f"删除战役DNA失败: {e}")
            return False
    
    def clear_all(self) -> bool:
        """
        清空所有数据
        
        Returns:
            是否成功
        """
        try:
            self.client.delete_collection(self.COLLECTION_NAME)
            self.collection = self.client.create_collection(
                name=self.COLLECTION_NAME,
                metadata={"description": "股票战役周期DNA向量库"}
            )
            logger.info("向量数据库已清空")
            return True
        except Exception as e:
            logger.error(f"清空向量数据库失败: {e}")
            return False


# 全局ExperienceDB实例
_experience_db: Optional[ExperienceDB] = None


def get_experience_db(persist_directory: str = './data/chromadb') -> ExperienceDB:
    """
    获取全局ExperienceDB实例（单例模式）
    
    Args:
        persist_directory: 持久化存储目录
    
    Returns:
        ExperienceDB实例
    """
    global _experience_db
    if _experience_db is None:
        _experience_db = ExperienceDB(persist_directory)
    return _experience_db
