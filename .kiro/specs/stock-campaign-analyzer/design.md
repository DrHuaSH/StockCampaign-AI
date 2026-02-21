# 设计文档 - 股票战役周期AI分析系统

## Overview

股票战役周期AI分析系统是一个智能分层的个股战役周期分析平台，专门针对中国A股市场设计。系统通过隐马尔可夫模型（HMM）自动识别股票的完整战役周期（吸筹-拉升-派发），提取"操盘DNA"存储至向量经验库，并通过相似度匹配提供投资决策参考。

### 核心设计理念

1. **零API成本优先**: 本地Qwen3:8B处理80%常规分析任务，仅在必要时通过混合桥接系统触发外部AI增强
2. **智能分层架构**: TaskClassifier自动评估任务复杂度，动态路由至最优处理路径
3. **自我进化能力**: 通过预测验证反馈循环和参数自适应优化，系统随数据积累持续提升准确度
4. **A股市场优化**: 针对涨停板、板块联动、北向资金等A股特色设计专门特征和分析逻辑

### 技术栈

- **运行环境**: Python 3.11+, Docker容器化部署
- **本地LLM**: Ollama + Qwen3:8B (8B参数模型)
- **机器学习**: hmmlearn (HMM模型), scikit-learn (特征工程), optuna (贝叶斯优化)
- **向量数据库**: ChromaDB (Campaign DNA存储与检索)
- **数据源**: yfinance, tushare, akshare (多源容错)
- **数据存储**: SQLite (配置/监控列表), Parquet (历史数据), ChromaDB (向量库)
- **Web界面**: Gradio 4.0+
- **可视化**: Plotly (交互式图表)
- **部署平台**: Mac mini 4 (M4芯片, 16GB内存)


## Architecture

### 系统架构图

```mermaid
graph TB
    subgraph "用户界面层"
        UI[Gradio Web Interface]
        UI_Single[单股分析]
        UI_Watch[监控列表]
        UI_Bridge[桥接增强]
        UI_Experience[经验库管理]
        UI_Config[API配置]
    end

    subgraph "智能路由层"
        TC[TaskClassifier<br/>5维度评分器]
        TC --> |评分<0.7| LocalPath[本地处理路径]
        TC --> |评分>=0.7| BridgePath[桥接增强路径]
    end

    subgraph "本地AI处理层"
        LocalLLM[Ollama + Qwen3:8B]
        LocalLLM --> StageDesc[阶段描述生成]
        LocalLLM --> CaseCompare[案例对比分析]
        LocalLLM --> Advice[投资建议生成]
    end

    subgraph "混合桥接系统"
        BridgeMode{桥接模式}
        BridgeMode --> |手动模式| ManualBridge[手动桥接<br/>复制粘贴交互]
        BridgeMode --> |自动模式| AutoBridge[自动桥接<br/>API调用]
        
        ManualBridge --> ToAI[TO AI文本框]
        ManualBridge --> FromAI[FROM AI文本框]
        
        AutoBridge --> APIConfig[API配置管理]
        AutoBridge --> APICall[OpenAI兼容API调用]
        AutoBridge --> APIStats[使用统计仪表板]
        
        ResponseParser[BridgeResponseParser<br/>多源响应解析器]
        FromAI --> ResponseParser
        APICall --> ResponseParser
    end

    subgraph "核心分析引擎"
        DataFetcher[多源数据获取器<br/>yfinance/tushare/akshare]
        FeatureEngine[Feature_Engine<br/>70+特征提取]
        CampaignHMM[CampaignHMM<br/>4状态HMM模型]
        ExperienceDB[ExperienceDB<br/>ChromaDB向量库]
        
        DataFetcher --> FeatureEngine
        FeatureEngine --> CampaignHMM
        CampaignHMM --> DNAExtract[Campaign DNA提取]
        DNAExtract --> ExperienceDB
        ExperienceDB --> SimilarityMatch[相似度匹配]
    end

    subgraph "自我进化系统"
        PredTracker[预测结果跟踪器]
        FeedbackLoop[反馈循环]
        ParamOptimizer[参数优化器<br/>贝叶斯优化]
        IncrementalLearner[增量学习器]
        
        PredTracker --> FeedbackLoop
        FeedbackLoop --> ParamOptimizer
        ParamOptimizer --> ModelUpdate[模型更新]
        ModelUpdate --> IncrementalLearner
        IncrementalLearner --> CampaignHMM
        IncrementalLearner --> TC
    end

    subgraph "数据持久化层"
        SQLite[(SQLite<br/>配置/监控列表)]
        Parquet[(Parquet<br/>历史数据缓存)]
        ChromaDB[(ChromaDB<br/>向量库)]
        ConfigFile[(config.yaml<br/>系统配置)]
    end

    subgraph "可视化模块"
        VizModule[Visualization_Module]
        VizModule --> KlineChart[K线图+阶段标注]
        VizModule --> Timeline[战役时间线]
        VizModule --> RadarChart[特征雷达图]
        VizModule --> WaterfallChart[资金流向瀑布图]
    end

    UI --> TC
    TC --> DataFetcher
    CampaignHMM --> VizModule
    SimilarityMatch --> VizModule
    
    UI_Bridge --> BridgeMode
    ResponseParser --> CampaignHMM
    
    DataFetcher --> Parquet
    ExperienceDB --> ChromaDB
    UI_Watch --> SQLite
    UI_Config --> SQLite
    TC --> ConfigFile
    
    CampaignHMM --> PredTracker
```

### 架构分层说明

#### 1. 用户界面层 (Gradio Web Interface)
- 提供5个主要标签页：单股分析、监控列表、桥接增强、经验库管理、API配置
- 实时显示系统状态（LLM连接、数据库状态、API使用统计）
- 支持进度条和预计完成时间显示

#### 2. 智能路由层 (TaskClassifier)
- 5维度评分系统：数据完整性、推理复杂度、历史相似度、时间敏感性、置信度要求
- 动态阈值调整（默认0.7，可通过参数优化自动调整）
- 决策日志记录（用于后续优化反馈）

#### 3. 本地AI处理层 (Ollama + Qwen3:8B)
- 处理80%常规分析任务
- 专注于文本生成任务：阶段描述、案例对比、投资建议
- 超时保护机制（10秒超时警告）

#### 4. 混合桥接系统 (BridgeSystem)
- **手动模式**: 零API成本，用户复制粘贴交互
- **自动模式**: 便捷性优先，支持多提供商API配置
- 模式持久化存储，支持快速切换
- API密钥AES-256加密存储
- 使用统计与限额管理

#### 5. 核心分析引擎
- **数据获取**: 多源容错机制（主备切换）
- **特征工程**: 70+特征，包含A股特色指标
- **战役识别**: 4状态HMM模型（吸筹/拉升/派发/观望）
- **经验库**: ChromaDB向量存储，余弦相似度检索

#### 6. 自我进化系统
- **预测跟踪**: 记录预测结果，20日后验证准确性
- **反馈循环**: 用户标注+自动验证双重反馈
- **参数优化**: 贝叶斯优化HMM参数、TaskClassifier权重、特征权重
- **增量学习**: 新数据持续更新模型，无需全量重训练

#### 7. 数据持久化层
- **SQLite**: 轻量级关系数据库，存储配置、监控列表、预测记录
- **Parquet**: 列式存储，优化历史数据读取性能
- **ChromaDB**: 向量数据库，高效相似度检索
- **config.yaml**: 系统配置文件，支持热更新

#### 8. 可视化模块
- Plotly交互式图表
- 支持缩放、悬停、导出
- 多维度展示：K线+阶段、时间线、雷达图、瀑布图


## Components and Interfaces

### 1. TaskClassifier (智能任务分类器)

#### 职责
评估分析任务的复杂度，决定使用本地LLM还是触发桥接增强。

#### 接口

```python
class TaskClassifier:
    def evaluate_task(
        self,
        stock_code: str,
        data_completeness: float,
        historical_similarity: float,
        analysis_type: str
    ) -> TaskEvaluation:
        """
        评估任务复杂度
        
        Args:
            stock_code: 股票代码
            data_completeness: 数据完整性 (0-1)
            historical_similarity: 历史相似度 (0-1)
            analysis_type: 分析类型 ('stage_detection', 'similarity_match', 'advice_generation')
        
        Returns:
            TaskEvaluation: 包含综合评分、各维度得分、推荐路径
        """
        pass
    
    def update_weights(self, feedback_data: List[TaskFeedback]) -> None:
        """
        基于反馈数据更新5维度权重
        
        Args:
            feedback_data: 历史任务反馈列表
        """
        pass

@dataclass
class TaskEvaluation:
    overall_score: float  # 综合评分 (0-1)
    dimension_scores: Dict[str, float]  # 5维度得分
    recommended_path: str  # 'local' or 'bridge'
    reasoning: str  # 决策理由
    confidence: float  # 决策置信度
```

#### 5维度评分逻辑

1. **数据完整性** (0.25权重)
   - 缺失率 < 5%: 1.0分
   - 缺失率 5-15%: 0.7分
   - 缺失率 > 15%: 0.3分

2. **推理复杂度** (0.20权重)
   - 简单阶段判断: 0.3分
   - 相似度匹配: 0.6分
   - 复杂策略生成: 0.9分

3. **历史相似度** (0.20权重)
   - 最高相似度 > 0.8: 0.2分
   - 最高相似度 0.6-0.8: 0.5分
   - 最高相似度 < 0.6: 0.9分

4. **时间敏感性** (0.15权重)
   - 实时分析: 0.8分
   - 批量分析: 0.3分

5. **置信度要求** (0.20权重)
   - 用户明确要求高置信度: 0.9分
   - 常规分析: 0.4分

### 2. CampaignHMM (战役解构引擎)

#### 职责
使用隐马尔可夫模型识别股票的战役周期阶段。

#### 接口

```python
class CampaignHMM:
    def __init__(self, n_states: int = 4, n_iter: int = 100):
        """
        初始化HMM模型
        
        Args:
            n_states: 状态数量（默认4：吸筹/拉升/派发/观望）
            n_iter: EM算法迭代次数
        """
        pass
    
    def fit(self, features: np.ndarray, lengths: List[int]) -> None:
        """
        训练HMM模型
        
        Args:
            features: 特征矩阵 (n_samples, n_features)
            lengths: 每个序列的长度列表
        """
        pass
    
    def predict_states(
        self,
        features: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        预测状态序列
        
        Args:
            features: 特征矩阵 (n_samples, n_features)
        
        Returns:
            states: 状态序列 (n_samples,)
            probabilities: 状态概率矩阵 (n_samples, n_states)
        """
        pass
    
    def extract_campaigns(
        self,
        states: np.ndarray,
        dates: List[str],
        min_duration: int = 20
    ) -> List[Campaign]:
        """
        从状态序列中提取完整战役周期
        
        Args:
            states: 状态序列
            dates: 日期列表
            min_duration: 最小战役持续时间（交易日）
        
        Returns:
            campaigns: 完整战役列表
        """
        pass
    
    def update_model(
        self,
        new_features: np.ndarray,
        new_lengths: List[int]
    ) -> None:
        """
        增量更新模型（用于自我进化）
        
        Args:
            new_features: 新特征数据
            new_lengths: 新序列长度
        """
        pass

@dataclass
class Campaign:
    stock_code: str
    start_date: str
    end_date: str
    stages: List[str]  # 阶段序列 ['accumulation', 'markup', 'distribution']
    stage_dates: List[Tuple[str, str]]  # 每个阶段的起止日期
    returns: float  # 整个战役的收益率
    confidence: float  # 识别置信度
    features: np.ndarray  # 特征向量
```

#### HMM模型设计

**状态定义**:
- State 0: 吸筹期 (Accumulation) - 低波动、成交量温和、价格横盘
- State 1: 拉升期 (Markup) - 价格上涨、成交量放大、涨停频现
- State 2: 派发期 (Distribution) - 高位震荡、成交量巨大、价格滞涨
- State 3: 观望期 (Observation) - 无明显主力操作、随市场波动

**观测特征** (10维核心特征):
1. 价格变化率 (5日/10日/20日)
2. 成交量变化率 (5日/10日)
3. 波动率 (ATR标准化)
4. 涨停次数 (20日窗口)
5. 主力资金净流入比例
6. 筹码集中度变化

**状态转移矩阵初始化** (基于A股经验):
```
       吸筹  拉升  派发  观望
吸筹  [0.7, 0.2, 0.0, 0.1]
拉升  [0.0, 0.6, 0.3, 0.1]
派发  [0.0, 0.0, 0.5, 0.5]
观望  [0.3, 0.1, 0.0, 0.6]
```

### 3. ExperienceDB (DNA经验库)

#### 职责
存储和检索历史战役的特征向量（Campaign DNA）。

#### 接口

```python
class ExperienceDB:
    def __init__(self, persist_directory: str = "./data/chromadb"):
        """
        初始化ChromaDB向量数据库
        
        Args:
            persist_directory: 持久化存储目录
        """
        pass
    
    def store_campaign_dna(
        self,
        campaign: Campaign,
        metadata: Dict[str, Any]
    ) -> str:
        """
        存储战役DNA
        
        Args:
            campaign: 战役对象
            metadata: 元数据（股票代码、时间范围、收益率等）
        
        Returns:
            dna_id: 唯一标识符
        """
        pass
    
    def batch_store(
        self,
        campaigns: List[Campaign],
        metadatas: List[Dict[str, Any]]
    ) -> List[str]:
        """
        批量存储战役DNA
        
        Args:
            campaigns: 战役列表
            metadatas: 元数据列表
        
        Returns:
            dna_ids: 唯一标识符列表
        """
        pass
    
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
            filters: 过滤条件（如板块、时间范围）
        
        Returns:
            similar_campaigns: 相似战役列表（按相似度降序）
        """
        pass
    
    def get_statistics(self) -> DBStatistics:
        """
        获取数据库统计信息
        
        Returns:
            statistics: 包含总数、板块分布、平均收益率等
        """
        pass

@dataclass
class SimilarCampaign:
    campaign: Campaign
    similarity_score: float  # 余弦相似度 (0-1)
    key_feature_comparison: Dict[str, Tuple[float, float]]  # 关键特征对比
    metadata: Dict[str, Any]
```

### 4. BridgeSystem (混合桥接系统)

#### 职责
管理本地LLM与外部AI的交互，支持手动和自动两种模式。

#### 接口

```python
class BridgeSystem:
    def __init__(self, config_manager: ConfigManager):
        """
        初始化桥接系统
        
        Args:
            config_manager: 配置管理器
        """
        pass
    
    def get_current_mode(self) -> str:
        """
        获取当前桥接模式
        
        Returns:
            mode: 'manual' or 'auto'
        """
        pass
    
    def set_mode(self, mode: str) -> None:
        """
        设置桥接模式
        
        Args:
            mode: 'manual' or 'auto'
        """
        pass
    
    def generate_prompt(
        self,
        task_type: str,
        context_data: Dict[str, Any]
    ) -> str:
        """
        生成发送给外部AI的提示词
        
        Args:
            task_type: 任务类型
            context_data: 上下文数据
        
        Returns:
            prompt: 格式化的提示词
        """
        pass
    
    def manual_bridge(
        self,
        prompt: str
    ) -> Tuple[str, str]:
        """
        手动桥接模式
        
        Args:
            prompt: 生成的提示词
        
        Returns:
            to_ai_text: 显示在TO AI文本框的内容
            clipboard_text: 复制到剪贴板的内容
        """
        pass
    
    def auto_bridge(
        self,
        prompt: str,
        api_config: APIConfig
    ) -> BridgeResponse:
        """
        自动桥接模式
        
        Args:
            prompt: 生成的提示词
            api_config: API配置
        
        Returns:
            response: 桥接响应对象
        """
        pass
    
    def validate_api_config(self, api_config: APIConfig) -> bool:
        """
        验证API配置有效性
        
        Args:
            api_config: API配置
        
        Returns:
            is_valid: 配置是否有效
        """
        pass

@dataclass
class APIConfig:
    provider: str  # 'openai', 'azure', 'deepseek', 'qwen', 'kimi'
    endpoint: str  # API端点URL
    api_key: str  # API密钥（加密存储）
    model_name: str  # 模型名称
    max_tokens: int = 4000
    temperature: float = 0.7

@dataclass
class BridgeResponse:
    success: bool
    raw_response: str
    parsed_data: Optional[Dict[str, Any]]
    error_message: Optional[str]
    tokens_used: int
    response_time: float  # 秒
```

### 5. BridgeResponseParser (多源响应解析器)

#### 职责
解析来自不同AI模型的响应格式，提取结构化数据。

#### 接口

```python
class BridgeResponseParser:
    def parse(self, response_text: str) -> ParsedResponse:
        """
        解析AI响应
        
        Args:
            response_text: 原始响应文本
        
        Returns:
            parsed_response: 解析后的结构化数据
        """
        pass
    
    def detect_source(self, response_text: str) -> str:
        """
        检测响应来源
        
        Args:
            response_text: 原始响应文本
        
        Returns:
            source: 'claude', 'gpt', 'gemini', 'qwen', 'unknown'
        """
        pass
    
    def extract_json(self, response_text: str) -> Optional[Dict[str, Any]]:
        """
        提取JSON代码块
        
        Args:
            response_text: 原始响应文本
        
        Returns:
            json_data: 提取的JSON数据，失败返回None
        """
        pass
    
    def extract_table(self, response_text: str) -> Optional[pd.DataFrame]:
        """
        提取Markdown表格
        
        Args:
            response_text: 原始响应文本
        
        Returns:
            dataframe: 提取的表格数据，失败返回None
        """
        pass
    
    def validate_required_fields(
        self,
        data: Dict[str, Any],
        required_fields: List[str]
    ) -> Tuple[bool, List[str]]:
        """
        验证必填字段
        
        Args:
            data: 解析后的数据
            required_fields: 必填字段列表
        
        Returns:
            is_valid: 是否有效
            missing_fields: 缺失字段列表
        """
        pass

@dataclass
class ParsedResponse:
    success: bool
    data: Optional[Dict[str, Any]]
    format_type: str  # 'json', 'table', 'list', 'text'
    source: str  # AI来源
    validation_errors: List[str]
```

### 6. Feature_Engine (特征工程模块)

#### 职责
从股票历史数据中提取70+项技术指标和A股特色特征。

#### 接口

```python
class FeatureEngine:
    def extract_features(
        self,
        df: pd.DataFrame,
        stock_code: str
    ) -> pd.DataFrame:
        """
        提取所有特征
        
        Args:
            df: 股票历史数据 (OHLCV)
            stock_code: 股票代码
        
        Returns:
            features_df: 包含所有特征的DataFrame
        """
        pass
    
    def extract_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """提取基础技术指标"""
        pass
    
    def extract_astock_features(
        self,
        df: pd.DataFrame,
        stock_code: str
    ) -> pd.DataFrame:
        """提取A股特色特征"""
        pass
    
    def extract_fund_flow_features(
        self,
        df: pd.DataFrame,
        stock_code: str
    ) -> pd.DataFrame:
        """提取资金流向特征"""
        pass
    
    def extract_chip_distribution_features(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """提取筹码分布特征"""
        pass
    
    def normalize_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """特征标准化（Z-score）"""
        pass
```

#### 特征列表 (70+项)

**基础技术指标 (20项)**:
- 移动平均线: MA5, MA10, MA20, MA60
- 指数移动平均: EMA12, EMA26
- MACD: DIF, DEA, MACD柱
- RSI: RSI6, RSI12, RSI24
- KDJ: K值, D值, J值
- 布林带: 上轨, 中轨, 下轨, 带宽
- ATR: 真实波动幅度
- OBV: 能量潮指标

**高级技术指标 (15项)**:
- 威廉指标: WR10, WR20
- CCI: 顺势指标
- DMI: +DI, -DI, ADX
- BRAR: AR, BR
- 乖离率: BIAS5, BIAS10, BIAS20
- 心理线: PSY12
- 换手率: 5日均值, 20日均值
- 量比: 当日量比

**A股特色特征 (20项)**:
- 涨停基因: 历史涨停次数, 涨停后5日收益率, 连板次数, 涨停开板次数
- 板块效应: 板块内相对强度, 板块联动系数, 板块涨停家数
- 市场情绪: 两市涨停数, 两市跌停数, 市场情绪指数
- 特殊标记: ST标记, 次新股标记, 科创板标记
- 流通盘: 流通市值, 流通股本, 流通盘占比

**资金流向特征 (10项)**:
- 主力资金: 主力净流入, 主力净流入占比
- 北向资金: 北向资金流入, 北向资金持股比例
- 大单分析: 大单买入额, 大单卖出额, 大单净额
- 散户资金: 散户净流入, 散户参与度

**筹码分布特征 (5项)**:
- 筹码集中度: 90%成本集中度
- 获利盘比例
- 平均持仓成本
- 成本分布偏度
- 成本分布峰度

### 7. ParameterOptimizer (参数优化器)

#### 职责
基于历史预测结果，自动优化模型参数。

#### 接口

```python
class ParameterOptimizer:
    def __init__(self, optimization_method: str = 'bayesian'):
        """
        初始化参数优化器
        
        Args:
            optimization_method: 'bayesian' or 'grid_search'
        """
        pass
    
    def optimize_hmm_parameters(
        self,
        training_data: List[Campaign],
        validation_data: List[Campaign]
    ) -> HMMParameters:
        """
        优化HMM模型参数
        
        Args:
            training_data: 训练数据
            validation_data: 验证数据
        
        Returns:
            optimized_params: 优化后的参数
        """
        pass
    
    def optimize_classifier_weights(
        self,
        feedback_data: List[TaskFeedback]
    ) -> np.ndarray:
        """
        优化TaskClassifier的5维度权重
        
        Args:
            feedback_data: 任务反馈数据
        
        Returns:
            optimized_weights: 优化后的权重向量
        """
        pass
    
    def optimize_feature_weights(
        self,
        campaigns: List[Campaign],
        accuracy_scores: List[float]
    ) -> Dict[str, float]:
        """
        优化特征权重
        
        Args:
            campaigns: 战役列表
            accuracy_scores: 对应的准确率评分
        
        Returns:
            feature_weights: 特征权重字典
        """
        pass
    
    def validate_parameters(
        self,
        new_params: Any,
        test_data: List[Campaign]
    ) -> float:
        """
        在测试集上验证新参数性能
        
        Args:
            new_params: 新参数
            test_data: 测试数据
        
        Returns:
            performance_score: 性能评分
        """
        pass

@dataclass
class HMMParameters:
    n_states: int
    n_iter: int
    transition_matrix: np.ndarray
    emission_params: Dict[str, Any]
    performance_score: float
    version: str
```

### 8. PredictionTracker (预测结果跟踪器)

#### 职责
跟踪预测结果并验证准确性。

#### 接口

```python
class PredictionTracker:
    def record_prediction(
        self,
        stock_code: str,
        predicted_stage: str,
        confidence: float,
        features: np.ndarray
    ) -> str:
        """
        记录预测结果
        
        Args:
            stock_code: 股票代码
            predicted_stage: 预测阶段
            confidence: 置信度
            features: 特征向量
        
        Returns:
            prediction_id: 预测记录ID
        """
        pass
    
    def verify_predictions(self) -> List[PredictionResult]:
        """
        验证到期的预测结果（20个交易日后）
        
        Returns:
            results: 验证结果列表
        """
        pass
    
    def calculate_accuracy(
        self,
        filters: Optional[Dict[str, Any]] = None
    ) -> AccuracyMetrics:
        """
        计算预测准确率
        
        Args:
            filters: 过滤条件（按阶段、板块、置信度区间）
        
        Returns:
            metrics: 准确率指标
        """
        pass
    
    def get_prediction_history(
        self,
        stock_code: Optional[str] = None,
        limit: int = 100
    ) -> List[PredictionRecord]:
        """
        获取预测历史记录
        
        Args:
            stock_code: 股票代码（可选）
            limit: 返回数量限制
        
        Returns:
            records: 预测记录列表
        """
        pass

@dataclass
class PredictionResult:
    prediction_id: str
    stock_code: str
    predicted_stage: str
    actual_stage: str
    is_correct: bool
    confidence: float
    prediction_date: str
    verification_date: str

@dataclass
class AccuracyMetrics:
    overall_accuracy: float
    accuracy_by_stage: Dict[str, float]
    accuracy_by_confidence: Dict[str, float]  # 按置信度区间
    accuracy_by_sector: Dict[str, float]
    total_predictions: int
    correct_predictions: int
```


## Data Models

### 数据库设计

#### SQLite数据库结构

```sql
-- 用户配置表
CREATE TABLE user_config (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 自选股监控列表
CREATE TABLE watchlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    stock_name TEXT,
    sector TEXT,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    priority INTEGER DEFAULT 0,
    notes TEXT,
    UNIQUE(stock_code)
);

-- API配置表（密钥加密存储）
CREATE TABLE api_configs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    provider TEXT NOT NULL,
    endpoint TEXT NOT NULL,
    api_key_encrypted BLOB NOT NULL,
    model_name TEXT NOT NULL,
    max_tokens INTEGER DEFAULT 4000,
    temperature REAL DEFAULT 0.7,
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- API使用统计表
CREATE TABLE api_usage_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    api_config_id INTEGER,
    call_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    success BOOLEAN,
    tokens_used INTEGER,
    response_time REAL,
    error_message TEXT,
    FOREIGN KEY (api_config_id) REFERENCES api_configs(id)
);

-- 预测记录表
CREATE TABLE predictions (
    id TEXT PRIMARY KEY,
    stock_code TEXT NOT NULL,
    predicted_stage TEXT NOT NULL,
    confidence REAL NOT NULL,
    prediction_date TEXT NOT NULL,
    verification_date TEXT,
    actual_stage TEXT,
    is_correct BOOLEAN,
    features_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 任务分类决策日志
CREATE TABLE task_classification_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    task_type TEXT NOT NULL,
    overall_score REAL NOT NULL,
    dimension_scores_json TEXT NOT NULL,
    recommended_path TEXT NOT NULL,
    actual_path TEXT,
    success BOOLEAN,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 模型参数版本表
CREATE TABLE model_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version TEXT NOT NULL UNIQUE,
    model_type TEXT NOT NULL,  -- 'hmm', 'classifier', 'feature_weights'
    parameters_json TEXT NOT NULL,
    performance_score REAL,
    is_active BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT
);

-- 战役分析历史表
CREATE TABLE campaign_analysis_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    analysis_date TEXT NOT NULL,
    current_stage TEXT NOT NULL,
    confidence REAL NOT NULL,
    similar_campaigns_json TEXT,
    analysis_result_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### ChromaDB集合设计

```python
# Campaign DNA向量集合
collection_name = "campaign_dna"

# 元数据结构
metadata_schema = {
    "stock_code": str,          # 股票代码
    "stock_name": str,          # 股票名称
    "sector": str,              # 所属板块
    "start_date": str,          # 战役开始日期
    "end_date": str,            # 战役结束日期
    "duration_days": int,       # 持续天数
    "campaign_type": str,       # 战役类型（快速拉升/缓慢吸筹等）
    "total_return": float,      # 总收益率
    "max_drawdown": float,      # 最大回撤
    "limit_up_count": int,      # 涨停次数
    "avg_volume_ratio": float,  # 平均量比
    "created_at": str           # 创建时间
}

# 向量维度：70维特征向量
embedding_dimension = 70
```

#### Parquet文件结构

```python
# 股票历史数据缓存
# 文件路径: ./data/parquet/{stock_code}.parquet

parquet_schema = {
    "date": "datetime64[ns]",
    "open": "float64",
    "high": "float64",
    "low": "float64",
    "close": "float64",
    "volume": "int64",
    "amount": "float64",
    "turnover_rate": "float64",
    "limit_up": "bool",
    "limit_down": "bool",
    "sector": "str",
    "north_fund_flow": "float64",
    "main_fund_flow": "float64",
    "retail_fund_flow": "float64",
    "cached_at": "datetime64[ns]"
}
```

### 核心数据类

#### Campaign (战役周期)

```python
@dataclass
class Campaign:
    """战役周期数据模型"""
    
    # 基本信息
    campaign_id: str
    stock_code: str
    stock_name: str
    sector: str
    
    # 时间范围
    start_date: str
    end_date: str
    duration_days: int
    
    # 阶段信息
    stages: List[str]  # ['accumulation', 'markup', 'distribution']
    stage_dates: List[Tuple[str, str]]  # 每个阶段的起止日期
    stage_durations: List[int]  # 每个阶段的持续天数
    
    # 收益指标
    total_return: float  # 总收益率
    stage_returns: List[float]  # 各阶段收益率
    max_drawdown: float  # 最大回撤
    sharpe_ratio: float  # 夏普比率
    
    # 特征数据
    features: np.ndarray  # 70维特征向量
    feature_names: List[str]
    
    # A股特色指标
    limit_up_count: int  # 涨停次数
    consecutive_limit_up: int  # 最大连板数
    avg_volume_ratio: float  # 平均量比
    main_fund_net_inflow: float  # 主力资金净流入
    north_fund_net_inflow: float  # 北向资金净流入
    
    # 置信度
    confidence: float  # 识别置信度 (0-1)
    
    # 元数据
    created_at: str
    updated_at: str
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    def to_json(self) -> str:
        """序列化为JSON"""
        data = self.to_dict()
        data['features'] = self.features.tolist()
        return json.dumps(data, ensure_ascii=False)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'Campaign':
        """从JSON反序列化"""
        data = json.loads(json_str)
        data['features'] = np.array(data['features'])
        return cls(**data)
```

#### TaskEvaluation (任务评估结果)

```python
@dataclass
class TaskEvaluation:
    """任务评估结果数据模型"""
    
    # 综合评分
    overall_score: float  # 0-1范围
    
    # 5维度评分
    dimension_scores: Dict[str, float]  # {
    #     'data_completeness': 0.9,
    #     'reasoning_complexity': 0.6,
    #     'historical_similarity': 0.4,
    #     'time_sensitivity': 0.3,
    #     'confidence_requirement': 0.7
    # }
    
    # 决策结果
    recommended_path: str  # 'local' or 'bridge'
    reasoning: str  # 决策理由
    confidence: float  # 决策置信度
    
    # 元数据
    stock_code: str
    task_type: str
    timestamp: str
    
    def should_use_bridge(self, threshold: float = 0.7) -> bool:
        """判断是否应该使用桥接模式"""
        return self.overall_score >= threshold
```

#### SimilarCampaign (相似战役)

```python
@dataclass
class SimilarCampaign:
    """相似战役数据模型"""
    
    # 战役信息
    campaign: Campaign
    
    # 相似度
    similarity_score: float  # 余弦相似度 (0-1)
    
    # 关键特征对比
    key_feature_comparison: Dict[str, Tuple[float, float]]  # {
    #     'MA20': (10.5, 12.3),  # (当前值, 历史值)
    #     'RSI': (65.2, 68.1),
    #     'limit_up_count': (3, 4)
    # }
    
    # 元数据
    metadata: Dict[str, Any]
    
    def get_feature_difference(self, feature_name: str) -> float:
        """计算特征差异"""
        if feature_name in self.key_feature_comparison:
            current, historical = self.key_feature_comparison[feature_name]
            return abs(current - historical)
        return 0.0
```

#### APIConfig (API配置)

```python
@dataclass
class APIConfig:
    """API配置数据模型"""
    
    # 基本信息
    config_id: Optional[int] = None
    provider: str = 'openai'  # 'openai', 'azure', 'deepseek', 'qwen', 'kimi'
    
    # 连接信息
    endpoint: str = 'https://api.openai.com/v1'
    api_key: str = ''  # 明文（内存中），加密存储到数据库
    model_name: str = 'gpt-4'
    
    # 参数配置
    max_tokens: int = 4000
    temperature: float = 0.7
    top_p: float = 1.0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    
    # 状态
    is_active: bool = True
    
    # 时间戳
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    
    def encrypt_api_key(self, encryption_key: bytes) -> bytes:
        """加密API密钥"""
        from cryptography.fernet import Fernet
        f = Fernet(encryption_key)
        return f.encrypt(self.api_key.encode())
    
    @staticmethod
    def decrypt_api_key(encrypted_key: bytes, encryption_key: bytes) -> str:
        """解密API密钥"""
        from cryptography.fernet import Fernet
        f = Fernet(encryption_key)
        return f.decrypt(encrypted_key).decode()
```

#### PredictionRecord (预测记录)

```python
@dataclass
class PredictionRecord:
    """预测记录数据模型"""
    
    # 唯一标识
    prediction_id: str
    
    # 股票信息
    stock_code: str
    stock_name: str
    sector: str
    
    # 预测信息
    predicted_stage: str  # 'accumulation', 'markup', 'distribution', 'observation'
    confidence: float
    prediction_date: str
    
    # 验证信息
    verification_date: Optional[str] = None
    actual_stage: Optional[str] = None
    is_correct: Optional[bool] = None
    
    # 特征数据
    features: np.ndarray = None
    feature_snapshot: Dict[str, float] = None  # 关键特征快照
    
    # 后续走势
    subsequent_returns: Optional[Dict[str, float]] = None  # {
    #     '5d': 0.05,
    #     '10d': 0.12,
    #     '20d': 0.18
    # }
    
    # 元数据
    created_at: str = None
    
    def verify(self, actual_stage: str, verification_date: str) -> None:
        """验证预测结果"""
        self.actual_stage = actual_stage
        self.verification_date = verification_date
        self.is_correct = (self.predicted_stage == actual_stage)
```

#### ModelVersion (模型版本)

```python
@dataclass
class ModelVersion:
    """模型版本数据模型"""
    
    # 版本信息
    version: str  # 格式: v1.0.0
    model_type: str  # 'hmm', 'classifier', 'feature_weights'
    
    # 参数
    parameters: Dict[str, Any]
    
    # 性能指标
    performance_score: float
    accuracy_metrics: Dict[str, float]  # {
    #     'overall_accuracy': 0.75,
    #     'precision': 0.72,
    #     'recall': 0.78,
    #     'f1_score': 0.75
    # }
    
    # 训练信息
    training_samples: int
    validation_samples: int
    training_date: str
    
    # 状态
    is_active: bool
    
    # 备注
    notes: str
    
    # 时间戳
    created_at: str
    
    def compare_with(self, other: 'ModelVersion') -> Dict[str, float]:
        """与另一个版本比较性能"""
        return {
            'performance_diff': self.performance_score - other.performance_score,
            'accuracy_diff': (
                self.accuracy_metrics.get('overall_accuracy', 0) -
                other.accuracy_metrics.get('overall_accuracy', 0)
            )
        }
```

#### BridgeResponse (桥接响应)

```python
@dataclass
class BridgeResponse:
    """桥接响应数据模型"""
    
    # 响应状态
    success: bool
    
    # 原始响应
    raw_response: str
    
    # 解析后的数据
    parsed_data: Optional[Dict[str, Any]]
    
    # 错误信息
    error_message: Optional[str]
    
    # 使用统计
    tokens_used: int
    response_time: float  # 秒
    
    # 元数据
    provider: str
    model_name: str
    timestamp: str
    
    def get_stage_prediction(self) -> Optional[str]:
        """从解析数据中提取阶段预测"""
        if self.parsed_data:
            return self.parsed_data.get('stage') or self.parsed_data.get('predicted_stage')
        return None
    
    def get_confidence(self) -> Optional[float]:
        """从解析数据中提取置信度"""
        if self.parsed_data:
            return self.parsed_data.get('confidence')
        return None
```

### 配置文件结构

#### config.yaml

```yaml
# 系统配置文件

# 本地LLM配置
local_llm:
  provider: ollama
  host: localhost
  port: 11434
  model: qwen3:8b
  timeout: 10  # 秒

# TaskClassifier配置
task_classifier:
  threshold: 0.7
  dimension_weights:
    data_completeness: 0.25
    reasoning_complexity: 0.20
    historical_similarity: 0.20
    time_sensitivity: 0.15
    confidence_requirement: 0.20

# HMM模型配置
hmm_model:
  n_states: 4
  n_iter: 100
  min_campaign_duration: 20  # 最小战役持续天数
  covariance_type: diag

# 特征工程配置
feature_engine:
  technical_indicators:
    - MA5, MA10, MA20, MA60
    - EMA12, EMA26
    - MACD, RSI, KDJ
    - BOLL, ATR, OBV
  astock_features:
    - limit_up_count
    - sector_correlation
    - north_fund_flow
    - chip_concentration
  normalization: zscore

# ExperienceDB配置
experience_db:
  persist_directory: ./data/chromadb
  collection_name: campaign_dna
  similarity_top_k: 10
  similarity_threshold: 0.6

# 数据获取配置
data_fetcher:
  primary_source: tushare
  fallback_sources:
    - akshare
    - yfinance
  cache_expiry_days: 7
  retry_attempts: 3

# 缓存配置
cache:
  parquet_directory: ./data/parquet
  sqlite_path: ./data/campaign_analyzer.db
  max_memory_gb: 12

# 桥接系统配置
bridge_system:
  default_mode: manual  # manual or auto
  api_call_limits:
    daily_max_calls: 100
    monthly_max_tokens: 1000000

# 参数优化配置
parameter_optimizer:
  optimization_method: bayesian  # bayesian or grid_search
  min_samples_for_optimization: 100
  optimization_frequency_days: 7
  performance_improvement_threshold: 0.05

# 预测跟踪配置
prediction_tracker:
  verification_delay_days: 20
  accuracy_warning_threshold: 0.6

# 日志配置
logging:
  level: INFO
  file_path: ./logs/campaign_analyzer.log
  rotation: daily
  retention_days: 30

# 性能配置
performance:
  max_parallel_stocks: 10
  feature_cache_enabled: true
  use_multiprocessing: true
```

