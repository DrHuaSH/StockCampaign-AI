# 股票战役周期AI分析系统 --- 完整开发计划与需求设计书

**版本**: v1.0

**日期**: 2025-01

**架构**: 智能分层LLM + 手动桥接模式

**核心创新**:
本地Qwen3:8B处理80%常规任务，必要时桥接Web端LLM获取实时数据/复杂推理

------------------------------------------------------------------------

## 一、项目概述

### 1.1 核心定位

构建全球首个**智能分层**的个股战役周期分析系统，专门针对中国A股市场。系统通过解构股票历史数据，自动识别吸筹-拉升-派发的完整战役周期，提取"操盘DNA"存储至向量经验库，并智能判断当前所处阶段。

**关键差异化**:

- **智能分层架构**:
  本地Qwen3:8B处理80%常规分析，仅在数据缺失/复杂推理/低置信度时触发手动桥接

- **零API成本设计**:
  最大化本地处理，桥接模式通过用户手动复制粘贴实现，避免API费用

- **A股特色优化**:
  涨停基因、板块效应、资金流向、真实筹码数据（股东人数/机构持仓）

### 1.2 目标用户

- 个人投资者：管理5-20只自选股，需要周期定位辅助决策

- 量化研究者：验证战役周期理论，积累历史经验库

- 私募/资管：作为投研辅助工具，快速扫描全市场周期状态

### 1.3 核心功能

  ----------------------------------------------------------
  功能模块       说明                               优先级
  -------------- ---------------------------------- --------
  智能任务分类   自动判断本地处理 vs 桥接增强       P0

  战役解构引擎   HMM 4状态识别 + 战役分割           P0

  DNA经验库      向量存储 + 相似度匹配              P0

  手动桥接界面   双框交互（TO AI / FROM AI）        P0

  多源响应解析   自动检测来源，可靠提取结构化数据   P0

  可视化分析     战役时间线、特征雷达、监控列表     P1

  回测验证       历史战役识别准确率统计             P2
  ----------------------------------------------------------

------------------------------------------------------------------------

## 二、系统架构

### 2.1 整体架构图


    ┌─────────────────────────────────────────────────────────────────┐
    │                         用户交互层 (Gradio)                      │
    │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
    │  │  股票分析页  │  │  监控列表页  │  │  系统设置页  │             │
    │  │  ·智能分类   │  │  ·自选股    │  │  ·模型配置   │             │
    │  │  ·桥接助手   │  │  ·预警      │  │  ·数据管理   │             │
    │  │  ·结果融合   │  │  ·批量分析  │  │  ·经验库维护 │             │
    │  └─────────────┘  └─────────────┘  └─────────────┘             │
    ├─────────────────────────────────────────────────────────────────┤
    │                      智能路由层 (TaskClassifier)                 │
    │                                                                  │
    │   输入: 股票代码 + 本地数据上下文                                 │
    │   处理: 5维度评分 → 决策判断 → 工作流建议                         │
    │   输出: LOCAL_FULL / LOCAL_WITH_OPTION / BRIDGE_RECOMMENDED      │
    │         / BRIDGE_REQUIRED                                        │
    │                                                                  │
    │   维度权重: 数据完整(25%) + 历史经验(20%) + 信号一致(20%)          │
    │            + 模型能力(20%) + 任务复杂度(15%)                      │
    ├─────────────────────────────────────────────────────────────────┤
    │                      AI推理层 (Hybrid LLM)                       │
    │                                                                  │
    │  ┌─────────────────────┐      ┌─────────────────────────────┐  │
    │  │   Tier 1: 本地Qwen3:8B   │      │   Tier 2: Web端桥接 (手动)    │  │
    │  │   (Ollama本地部署)       │      │   ·Kimi (kimi.moonshot.cn)   │  │
    │  │                          │      │   ·通义千问 (tongyi.aliyun)  │  │
    │  │  自动处理:               │      │   ·DeepSeek (chat.deepseek)  │  │
    │  │  ·特征计算               │  ←──→│                              │  │
    │  │  ·HMM状态识别            │  桥接 │  触发条件:                   │  │
    │  │  ·案例匹配               │  提示 │  ·数据缺失(股东人数/机构持仓) │  │
    │  │  ·结构化报告生成         │  词   │  ·低置信度(<60%)             │  │
    │  │                          │      │  ·特征矛盾(>60%)             │  │
    │  │  占比: 80%场景           │      │  ·复杂多因子权衡             │  │
    │  │  成本: ¥0               │      │  占比: 20%场景               │  │
    │  └─────────────────────┘      │  成本: ¥0 (免费额度)           │  │
    │                               └─────────────────────────────┘  │
    ├─────────────────────────────────────────────────────────────────┤
    │                      核心引擎层 (Campaign Engine)                │
    │                                                                  │
    │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
    │  │  战役解构器     │  │  DNA提取器    │  │  经验库       │         │
    │  │  (HMM 4状态)   │  │  (5维特征)    │  │  (ChromaDB)  │         │
    │  │              │  │              │  │              │         │
    │  │ ·高斯HMM     │  │ ·价格签名     │  │ ·向量存储     │         │
    │  │ ·状态转移约束 │  │ ·成交量特征   │  │ ·相似度搜索   │         │
    │  │ ·战役分割算法 │  │ ·时间节奏     │  │ ·同板块优先   │         │
    │  │              │  │ ·筹码估算     │  │              │         │
    │  └──────────────┘  │ ·情绪标记     │  └──────────────┘         │
    │                     └──────────────┘                            │
    ├─────────────────────────────────────────────────────────────────┤
    │                      数据与特征层 (Data & Features)              │
    │                                                                  │
    │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
    │  │  数据获取      │  │  特征工程     │  │  数据缓存     │         │
    │  │              │  │  (70项)       │  │              │         │
    │  │ ·yfinance     │  │              │  │ ·SQLite元数据 │         │
    │  │   (港股/美股) │  │ ·价格行为20项 │  │ ·Parquet时序  │         │
    │  │ ·Tushare      │  │ ·成交量12项   │  │ ·ChromaDB向量 │         │
    │  │   (A股主力)   │  │ ·时间节奏10项 │  │              │         │
    │  │ ·Akshare      │  │ ·筹码估算6项  │  │ 智能缓存策略: │         │
    │  │   (备用)      │  │ ·A股特色22项  │  │ ·历史K线7天   │         │
    │  │              │  │              │  │ ·实时数据桥接 │         │
    │  └──────────────┘  └──────────────┘  └──────────────┘         │
    └─────────────────────────────────────────────────────────────────┘

### 2.2 技术栈

  ---------------------------------------------------------------------
  层级           技术选型                                版本/说明
  -------------- --------------------------------------- --------------
  **后端**       Python                                  3.11+

  **Web框架**    Gradio                                  4.0+ (快速UI)

  **本地LLM**    Ollama + Qwen3:8B                       支持工具调用

  **ML/AI**      hmmlearn, scikit-learn, chromadb        HMM+向量库

  **数据处理**   pandas, numpy, yfinance, tushare,       A股数据
                 akshare                                 

  **可视化**     Plotly                                  交互式图表

  **存储**       SQLite + Parquet + ChromaDB             三级存储
  ---------------------------------------------------------------------

------------------------------------------------------------------------

## 三、核心模块详细设计

### 3.1 智能任务分类器 (TaskClassifier)

**文件**: `src/classifier/task_classifier.py`

**核心职责**: 自动判断任务归属，最大化本地处理比例

**5维度评分算法**:

  ------------------------------------------------------------------------------------------------------------------------
  维度           权重           评分方法              关键指标
  -------------- -------------- --------------------- --------------------------------------------------------------------
  数据完整性     25%            5子项加权             K线跨度、特征覆盖、HMM有效性、案例质量、财务基础

  历史经验       20%            4子项加权             存储战役数、历史准确率、模型校准度、板块迁移

  信号一致性     20%            矛盾检测              价格vsHMM、成交量vs趋势、RSIvsMACD、短vs长期

  模型能力匹配   20%            8能力维度             结构化数据、模式匹配、中文金融、规则应用、多因子、实时、长程、创造

  任务复杂度     15%            5因子检测             多周期、事件窗口、政策敏感、异常波动、板块轮动
  ------------------------------------------------------------------------------------------------------------------------

**决策阈值**:


    DECISION_THRESHOLDS = {
        'LOCAL_FULL': (75, 100),      # 本地独立完成
        'LOCAL_WITH_OPTION': (60, 75), # 本地+可选增强
        'BRIDGE_RECOMMENDED': (40, 60), # 建议桥接
        'BRIDGE_REQUIRED': (0, 40),    # 必须桥接
    }

**关键类定义**:


    class TaskClassifier:
        def classify(self, context: Dict) -> ClassificationResult:
            """
            主入口: 5维度评分 → 决策判断 → 工作流建议
            """
            scores = {
                'data_completeness': self._score_data_completeness(context),      # 0-100
                'historical_experience': self._score_historical_experience(context), # 0-100
                'signal_consistency': self._score_signal_consistency(context),      # 0-100
                'model_capability': self._score_model_capability(context),        # 0-100
                'task_complexity': self._score_task_complexity(context),            # 0-100 (简单度)
            }
            
            # 加权总分
            weights = [0.25, 0.20, 0.20, 0.20, 0.15]
            total_score = sum(s * w for s, w in zip(scores.values(), weights))
            
            # 硬约束检查（覆盖评分）
            hard = self._check_hard_constraints(context)
            
            # 决策
            decision = self._make_decision(total_score, hard, scores)
            
            return ClassificationResult(
                decision=decision,
                scores=scores,
                confidence_interval=self._calc_interval(scores, total_score),
                reasons=self._generate_reasons(scores, decision),
                risk_factors=self._identify_risks(scores, context),
                suggested_workflow=self._suggest_workflow(decision),
                estimated_cost=self._estimate_cost(decision),
                fallback_plan=self._generate_fallback(decision)
            )

**输出示例**:


    {
      "decision": "LOCAL_WITH_OPTION",
      "scores": {
        "data_completeness": 92,
        "historical_experience": 78,
        "signal_consistency": 45,
        "model_capability": 85,
        "task_complexity": 70
      },
      "confidence_interval": [65, 85],
      "reasons": [
        "✅ 数据完整性优秀(92%)",
        "✅ 历史经验丰富(78分)",
        "⚠️ 信号存在矛盾(45%)，价格高位但吸筹概率偏高",
        "✅ 任务与本地模型能力匹配(85%)"
      ],
      "risk_factors": [
        "特征矛盾可能导致误判",
        "建议通过可选桥接澄清筹码数据"
      ],
      "suggested_workflow": {
        "steps": [
          {"action": "local_pre", "desc": "本地预处理", "time": "5s"},
          {"action": "generate_option", "desc": "生成可选查询", "time": "1s"},
          {"action": "user_decide", "desc": "用户决定是否增强", "time": "用户控制"},
          {"action": "optional_bridge", "desc": "可选桥接查询", "time": "30-60s"}
        ],
        "estimated_total": "5秒 或 35-65秒"
      }
    }

------------------------------------------------------------------------

### 3.2 战役解构引擎 (CampaignHMM)

**文件**: `src/engine/campaign_hmm.py`

**核心职责**: 基于HMM识别4状态，分割完整战役周期

**状态定义**:

  ----------------------------------------------------------------------
  状态码   名称                特征                           持续时间
  -------- ------------------- ------------------------------ ----------
  0        choppy (无序震荡)   高波动、无趋势、随机游走       不定

  1        accumulation (吸筹) 低波动、底部抬升、缩量         60-120天

  2        markup (拉升)       趋势确立、放量突破、均线发散   20-60天

  3        distribution (派发) 高波动、量价背离、滞涨         30-90天
  ----------------------------------------------------------------------

**HMM配置**:


    HMM_CONFIG = {
        'n_components': 4,
        'covariance_type': 'full',
        'n_iter': 200,
        'init_params': '',
        'params': 'stmc',
        # 转移先验（基于战役逻辑）
        'startprob_': [0.4, 0.3, 0.2, 0.1],  # 更可能从震荡开始
        'transmat_': [
            [0.5, 0.3, 0.1, 0.1],   # 震荡→吸筹/保持
            [0.2, 0.5, 0.3, 0.0],   # 吸筹→拉升（不直接派发）
            [0.1, 0.0, 0.5, 0.4],   # 拉升→派发（不回吸筹）
            [0.3, 0.0, 0.0, 0.7],   # 派发→震荡
        ]
    }

**关键方法**:


    class CampaignHMM:
        def fit(self, features_df: pd.DataFrame) -> 'CampaignHMM':
            """训练HMM模型"""
            X = features_df[['returns', 'volatility_compression', 
                            'volume_trend', 'price_position', 'adx_14']].values
            self.model.fit(X)
            return self
        
        def predict(self, features_df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
            """预测隐藏状态"""
            X = features_df[self.feature_cols].values
            hidden_states = self.model.predict(X)
            state_probs = self.model.predict_proba(X)
            return hidden_states, state_probs
        
        def decode_campaigns(self, hidden_states: np.ndarray, 
                            dates: pd.DatetimeIndex) -> List[Dict]:
            """
            核心: 将状态序列解码为战役周期
            识别完整的 吸筹→拉升→派发 链条
            """
            campaigns = []
            phase_boundaries = self._detect_phase_boundaries(hidden_states, dates)
            
            # 寻找完整链条
            i = 0
            while i < len(phase_boundaries) - 2:
                # 寻找吸筹开始
                if phase_boundaries[i]['state'] != 'accumulation':
                    i += 1
                    continue
                
                # 寻找后续拉升和派发
                markup_idx = self._find_next_state(phase_boundaries, i, 'markup')
                if not markup_idx:
                    i += 1
                    continue
                
                dist_idx = self._find_next_state(phase_boundaries, markup_idx, 'distribution')
                if not dist_idx:
                    i += 1
                    continue
                
                # 组装战役
                campaign = {
                    'campaign_id': len(campaigns),
                    'start_date': phase_boundaries[i]['start_date'],
                    'end_date': phase_boundaries[dist_idx]['end_date'],
                    'phases': [
                        {'type': 'accumulation', ...},
                        {'type': 'markup', ...},
                        {'type': 'distribution', ...}
                    ],
                    'state_sequence': hidden_states[start_idx:end_idx+1]
                }
                
                if campaign['duration_days'] >= 30:  # 过滤短战役
                    campaigns.append(campaign)
                
                i = dist_idx + 1
            
            return campaigns

------------------------------------------------------------------------

### 3.3 DNA提取与经验库

**文件**: `src/engine/dna_extractor.py`, `src/engine/experience_db.py`

**DNA结构**:


    @dataclass
    class CampaignDNA:
        symbol: str
        campaign_id: int
        start_date: str
        end_date: str
        duration_days: int
        total_return: float
        max_drawdown: float
        phase_durations: Dict[str, int]      # 各阶段时长
        phase_returns: Dict[str, float]       # 各阶段收益
        signature: CampaignSignature          # 核心签名（用于匹配）
        feature_summary: Dict[str, float]     # 特征摘要

    @dataclass
    class CampaignSignature:
        price_pattern: np.ndarray              # 标准化价格曲线(50维)
        volatility_regime: str               # low/medium/high
        volume_signature: Dict[str, float]   # 成交量特征
        technical_state: Dict[str, Any]      # 技术指标状态
        estimated_chip_state: Dict[str, float]  # 筹码状态估算

**经验库 (ChromaDB)**:


    class ExperienceDatabase:
        def store(self, dna: CampaignDNA):
            """存储战役DNA"""
            embedding = self._build_embedding(dna.signature)  # 组合向量
            
            self.collection.add(
                ids=[f"{dna.symbol}_{dna.campaign_id}"],
                embeddings=[embedding.tolist()],
                metadatas=[{
                    'symbol': dna.symbol,
                    'sector': dna.sector,
                    'start_date': dna.start_date,
                    'total_return': dna.total_return,
                    'phase_durations': json.dumps(dna.phase_durations),
                }],
                documents=[json.dumps(dna.signature)]  # 可检索
            )
        
        def find_similar(self, current_signature: Dict, 
                         symbol: Optional[str] = None,
                         top_k: int = 5) -> List[Dict]:
            """相似度搜索"""
            query_embedding = self._build_embedding(current_signature)
            
            # 同股票优先，允许跨板块学习
            where_filter = {"symbol": symbol} if symbol else None
            
            results = self.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=top_k,
                where=where_filter
            )
            
            return self._format_results(results)
        
        def _build_embedding(self, signature: Dict) -> np.ndarray:
            """构建组合嵌入向量"""
            components = [
                np.array(signature['price_pattern']),           # 50维
                self._volatility_onehot(signature['volatility_regime']),  # 3维
                np.array([signature['volume_signature']['contraction_ratio'],
                         signature['volume_signature']['trend_strength']]),  # 2维
            ]
            embedding = np.concatenate(components)
            return embedding / np.linalg.norm(embedding)  # 归一化

------------------------------------------------------------------------

### 3.4 手动桥接系统 (核心创新)

**文件**: `src/bridge/bridge_system.py`, `src/web/bridge_interface.py`

**核心设计**: 双框交互模式，零API成本使用Web端LLM能力

**架构**:


    ┌─────────────────────────────────────────────────────────────┐
    │  系统层: 生成分层提示词 → 用户复制 → Web端LLM处理 → 用户粘贴   │
    │         ↑___________________________________________↓       │
    │                    (手动桥接循环)                            │
    ├─────────────────────────────────────────────────────────────┤
    │  智能拆分:                                                   │
    │  ·本地可处理部分 → 本地Qwen3:8B预处理（特征/历史/HMM）        │
    │  ·需桥接部分 → 生成针对性查询（实时数据/复杂推理）              │
    ├─────────────────────────────────────────────────────────────┤
    │  查询类型:                                                   │
    │  1. realtime_quote: 当前股价、涨跌幅、成交量、PE/PB          │
    │  2. fund_flow: 主力净流入、散户变化、融资融券、龙虎榜          │
    │  3. chip_structure: 股东人数、机构持仓、筹码集中度             │
    │  4. financial_quick: 营收利润、毛利率、ROE、现金流             │
    │  5. comprehensive: 综合战役判断（低置信度时）                 │
    └─────────────────────────────────────────────────────────────┘

**提示词生成器**:


    class BridgePromptGenerator:
        TEMPLATES = {
            'chip_structure': """查询股票 {symbol} 最新筹码分布数据：

    【本地预处理结果】
    价格位置: {price_position:.1%} (0=低位, 1=高位)
    HMM判断: 吸筹概率{hmm_prob_accumulation:.0%}
    技术形态: {technical_description}

    请查询并提供以下信息（标注数据来源和日期）：
    1. 最新股东人数及较上季度变化（百分比）
    2. 机构持仓比例（基金/北向/社保）及季度变化
    3. 人均持股金额变化趋势
    4. 近期是否有重要股东增减持公告
    5. 筹码集中度指标（如有）

    要求：

    - 每项数据标注来源（如"来自东方财富2024年三季报"）

    - 如数据不可用，明确说明"未获取到"

    - 基于数据判断：当前筹码趋于集中还是分散？机构在进场还是离场？

    输出格式建议：

    ```json

    {{
      "holder_count": 数值,
      "holder_change_percent": 小数,
      "institution_ratio": 小数,
      "data_sources": ["来源1", "来源2"],
      "judgment": "筹码趋于集中/分散，机构进场/离场"
    }}

    ```"""

        }
        
        def generate(self, query_type: str, context: Dict, 
                     local_preprocessing: Dict) -> str:
            """生成完整桥接提示词"""
            template = self.TEMPLATES[query_type]
            
            # 融合本地预处理结果
            filled = template.format(
                symbol=context['symbol'],
                price_position=context['features']['price_position'],
                hmm_prob_accumulation=context['hmm_probs'][0],
                technical_description=self._describe_technical(context),

                **local_preprocessing

            )
            
            return filled

**多源响应解析器** (详见第3.5节)

------------------------------------------------------------------------

### 3.5 多源响应解析器 (BridgeResponseParser)

**文件**: `src/parser/bridge_response_parser.py`

**核心职责**: 自动检测来源，可靠提取结构化数据，幻觉检测

**支持的Web端LLM**:

  ------------------------------------------------------------------------------------------------
  来源          检测特征                                解析策略                 优先级
  ------------- --------------------------------------- ------------------------ -----------------
  Kimi          "Kimi"、月之暗面、\`\`\`json+来源标注   JSON优先→表格→关键词     1

  通义千问      "通义"、阿里云、【】格式、**加粗**      【】格式→\*\*格式→JSON   2

  DeepSeek      "DeepSeek"、推理+结论结构、代码块       结论提取→JSON→关键词     3

  Claude        "Claude"、Anthropic、XML标签、###       XML→Markdown→JSON        4

  ChatGPT       "ChatGPT"、OpenAI、编号列表             JSON→编号→键值对         5
  ------------------------------------------------------------------------------------------------

**解析流程**:


    class BridgeResponseParser:
        def parse(self, raw_response: str, query_type: str,
                  expected_schema: Dict,
                  source_hint: Optional[str] = None) -> ParsedBridgeResult:
            
            # 1. 自动检测来源
            source = self._detect_source(raw_response, source_hint)
            
            # 2. 预处理与分段
            cleaned, segments = self._preprocess(raw_response, source)
            
            # 3. 源特定解析
            parser_func = self.source_parsers.get(source, self._parse_generic)
            extracted, method = parser_func(cleaned, segments, query_type)
            
            # 4. 后处理（标准化）
            normalized = self._normalize(extracted, expected_schema)
            
            # 5. 质量评估
            quality = self._assess_quality(normalized, expected_schema, raw_response)
            
            # 6. 幻觉检测
            alerts = self._detect_hallucinations(normalized, query_type, raw_response)
            
            # 7. 计算置信度
            confidence = self._calculate_confidence(extracted, quality, alerts, method)
            
            return ParsedBridgeResult(...)
        
        def _detect_source(self, raw: str, hint: Optional[str]) -> BridgeSource:
            """多特征检测"""
            if hint:
                return self._hint_to_source(hint)
            
            # 特征匹配
            signatures = {
                BridgeSource.KIMI: ['Kimi', '月之暗面', 'Moonshot', '来源：'],
                BridgeSource.TONGYI: ['通义', '阿里云', '【', '**'],
                BridgeSource.DEEPSEEK: ['DeepSeek', '深度求索', '综上所述'],
                BridgeSource.CLAUDE: ['Claude', 'Anthropic', '<field>', '###'],
                BridgeSource.CHATGPT: ['ChatGPT', 'OpenAI', '1.', '2.'],
            }
            
            scores = {source: sum(1 for sig in sigs if sig in raw) 
                      for source, sigs in signatures.items()}
            return max(scores, key=scores.get) if max(scores.values()) > 0 else BridgeSource.UNKNOWN

**幻觉检测规则**:


    HALLUCINATION_RULES = {
        'price_sanity': {
            'check': lambda e: 0.01 <= e.get('current_price', 0) <= 10000,
            'alert': '股价超出A股合理范围'
        },
        'volume_sanity': {
            'check': lambda e: 0 <= e.get('volume', 0) <= 1e15,
            'alert': '成交量异常'
        },
        'pe_sanity': {
            'check': lambda e: -1000 <= e.get('pe_ratio', 0) <= 1000,
            'alert': 'PE值异常'
        },
        'holder_change_sanity': {
            'check': lambda e: -50 <= e.get('holder_change_percent', 0) <= 50,
            'alert': '股东人数变化幅度异常'
        },
        'price_change_consistency': {
            'check': lambda e, raw: not ('涨停' in raw and e.get('change_percent', 0) < 0.05),
            'alert': '提到涨停但涨跌幅<5%，矛盾'
        },
        'source_attribution': {
            'check': lambda raw: bool(re.search(r'来源[：:]|来自|数据', raw)),
            'alert': '未声明数据来源，可能为模型推测'
        }
    }

------------------------------------------------------------------------

### 3.6 特征工程 (70项+A股特色)

**文件**: `src/features/feature_engine.py` 及子模块

**特征分类**:

  --------------------------------------------------------------------------------------------------------------------------
  类别           数量           关键特征                                                               数据来源
  -------------- -------------- ---------------------------------------------------------------------- ---------------------
  价格行为       20项           ATR、ADX、价格位置、突破质量、回调深度、涨停基因、缺口频率、均线排列   本地K线

  成交量         12项           量趋势、量价相关、放量位置、换手率、量价背离、VWAP                     本地K线

  时间节奏       10项           阶段时长、关键日效应、财报窗口、节气效应                               本地K线+日历

  筹码估算       6项            机构持仓比（yfinance）、价格推断获利盘、波动推断锁定度                 本地+估算

  A股特色        22项           涨停基因（连板天数、封板强度）、板块排名、资金流向估算、龙虎榜痕迹     本地K线+桥接
  --------------------------------------------------------------------------------------------------------------------------

**A股特色特征详解**:


    class AShareFeatureEngine:
        def extract_limit_up_genes(self, df: pd.DataFrame) -> Dict:
            """涨停基因特征"""
            returns = df['Close'].pct_change()
            
            # 检测涨停日（10% for 主板/ST, 20% for 科创板/创业板）
            limit_up_threshold = self._get_limit_threshold(df)  # 根据股票代码判断
            
            limit_up_days = (returns >= limit_up_threshold).sum()
            
            # 连板检测
            consecutive_limits = self._detect_consecutive_limits(returns, limit_up_threshold)
            max_consecutive = max(consecutive_limits) if consecutive_limits else 0
            
            # 封板强度（如有分钟数据）
            seal_strength = self._estimate_seal_strength(df) if 'intraday' in df else None
            
            return {
                'limit_up_count_20d': limit_up_days,
                'max_consecutive_limit': max_consecutive,
                'avg_consecutive': np.mean(consecutive_limits) if consecutive_limits else 0,
                'seal_strength': seal_strength,  # 0-1
                'limit_up_genes_score': min(100, limit_up_days * 10 + max_consecutive * 20),
            }
        
        def extract_sector_effect(self, symbol: str, df: pd.DataFrame) -> Dict:
            """板块效应特征（需桥接或本地缓存）"""
            sector = self._get_sector(symbol)  # 行业分类
            
            # 板块近期排名（需桥接获取）
            sector_rank = None  # 由桥接查询填充
            
            # 相对板块强弱
            # 需桥接获取板块指数数据
            
            return {
                'sector': sector,
                'sector_rank': sector_rank,  # 1-31
                'relative_strength': None,   # 个股涨幅/板块涨幅
            }

------------------------------------------------------------------------

## 四、前端界面设计

### 4.1 主界面布局


    ┌─────────────────────────────────────────────────────────────────┐
    │  📈 股票战役周期AI分析系统 — 智能分层版                          │
    │  [股票代码输入] [分析按钮] [模式选择: 智能分层/全自动/全手动]      │
    ├─────────────────────────────────────────────────────────────────┤
    │  🤖 智能分类决策面板 (动态显示)                                  │
    │  ┌─────────────────────────────────────────────────────────────┐ │
    │  │  决策: 🟡 本地+可选增强  预估置信度: 65%                     │ │
    │  │  理由: ✅数据完整(92%) ✅历史经验(78%) ⚠️信号矛盾(45%)       │ │
    │  │  [查看详情] [调整阈值] [强制桥接]                            │ │
    │  └─────────────────────────────────────────────────────────────┘ │
    ├─────────────────────────────────────────────────────────────────┤
    │  📊 可视化区 (根据决策动态显示)                                   │
    │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
    │  │  战役时间线   │  │  当前状态     │  │  相似案例     │        │
    │  │  (K线+状态色) │  │  (仪表盘)     │  │  (Top5)      │        │
    │  └──────────────┘  └──────────────┘  └──────────────┘        │
    ├─────────────────────────────────────────────────────────────────┤
    │  🔗 桥接助手区 (决策为桥接时展开)                                │
    │  ┌─────────────────────────────────────────────────────────────┐ │
    │  │  📤 TO AI (点击复制到Kimi/通义/DeepSeek)                    │ │
    │  │  ┌─────────────────────────────────────────────────────┐   │ │
    │  │  │ [生成的针对性查询提示词，含本地预处理结果]            │   │ │
    │  │  │                                                      │   │ │
    │  │  │ 查询: 股东人数与机构持仓 (建议优先)                    │   │ │
    │  │  │ [📋 复制] [📋 复制全部3个查询]                         │   │ │
    │  │  └─────────────────────────────────────────────────────┘   │ │
    │  │                                                              │ │
    │  │  📥 FROM AI (粘贴回答后自动解析)                            │ │
    │  │  ┌─────────────────────────────────────────────────────┐   │ │
    │  │  │ [粘贴AI回答...]  [📎 上传截图]                       │   │ │
    │  │  │ [✅ 提交解析] [🧹 清空]                              │   │ │
    │  │  └─────────────────────────────────────────────────────┘   │ │
    │  │                                                              │ │
    │  │  📋 解析结果预览 (解析后显示)                               │ │
    │  │  来源: Kimi | 方法: kimi_json | 置信度: 88%                 │ │
    │  │  提取数据: {holder_count: 12.5万, institution_ratio: 62.3%} │ │
    │  │  幻觉检测: ✅ 通过                                          │ │
    │  │  [确认使用] [编辑修正] [重新解析]                          │ │
    │  └─────────────────────────────────────────────────────────────┘ │
    ├─────────────────────────────────────────────────────────────────┤
    │  📋 最终融合结果 (本地+桥接数据融合后)                            │
    │  阶段判断: [拉升期中期]  融合置信度: 78%                         │
    │  数据源: 技术指标(本地) | 筹码数据(Kimi@2024Q3) | 资金流向(本地)  │
    │  [查看完整溯源] [保存到经验库] [生成交易计划]                    │
    ├─────────────────────────────────────────────────────────────────┤
    │  📑 分析历史与监控                                               │
    │  [近期分析记录表格] [自选股监控列表] [预警设置]                   │
    └─────────────────────────────────────────────────────────────────┘

### 4.2 关键交互流程

**场景A: 本地完整处理 (80%场景)**


    用户输入: 600519.SH (贵州茅台，有丰富历史数据)
        ↓
    TaskClassifier: 

      - 数据完整度: 95% (5年K线+70项特征+10个历史战役)

      - 历史经验: 85分 (10个存储战役，准确率78%)

      - 信号一致性: 82% (无明显矛盾)

      - 决策: LOCAL_FULL

        ↓
    系统自动:
      1. Qwen3:8B计算特征 (2秒)
      2. HMM识别状态 (1秒)
      3. 匹配相似案例 (1秒)
      4. 生成完整报告 (3秒)
        ↓
    用户看到: 直接展示分析结果，无需任何桥接操作

**场景B: 本地+可选增强 (15%场景)**


    用户输入: 000001.SZ (平安银行，有历史但信号矛盾)
        ↓
    TaskClassifier:

      - 数据完整度: 88%

      - 信号一致性: 45% (价格高位但HMM显示吸筹概率30%)

      - 决策: LOCAL_WITH_OPTION

        ↓
    系统显示:

      - 本地预处理结果 (HMM概率分布)

      - 可选增强查询: "查询最新股东人数验证筹码集中度"

        ↓
    用户选择: [立即查看本地结果] 或 [执行增强查询]
        ↓
    如选择增强:

      - 显示TO AI框，生成针对性提示词

      - 用户复制到Kimi，粘贴回答

      - 系统解析并融合，置信度从65%→82%

**场景C: 必须桥接 (5%场景)**


    用户输入: 688xxx.SH (科创板新股，无历史数据)
        ↓
    TaskClassifier:

      - 数据完整度: 35% (仅3个月K线，无历史战役)

      - 历史经验: 10分 (首次分析)

      - 决策: BRIDGE_REQUIRED

        ↓
    系统显示:

      - 阻塞提示: "必须完成以下查询才能分析"

      - 分步查询:

        1. 查询公司基本面与行业地位
        2. 查询最新筹码分布与机构持仓  
        3. 查询板块热度与政策环境
        ↓
    用户逐条执行桥接查询
        ↓
    系统融合所有桥接结果，建立初始DNA，存入经验库

------------------------------------------------------------------------

## 五、开发计划 (8周)

### Week 1: 基础设施 (数据层)

  -------------------------------------------------------------------------------------
  任务                           输出                    验收标准
  ------------------------------ ----------------------- ------------------------------
  项目结构搭建                   完整目录结构            可运行空应用

  yfinance/Tushare/Akshare集成   data/fetcher.py         可获取A股/港股/美股数据

  本地缓存系统                   SQLite+Parquet存储      7天缓存策略生效

  基础特征计算 (30项)            features/price\_\*.py   价格+成交量特征正确
  -------------------------------------------------------------------------------------

### Week 2: HMM引擎 (核心)

  -------------------------------------------------------------------
  任务             输出                 验收标准
  ---------------- -------------------- -----------------------------
  HMM 4状态模型    campaign_hmm.py      可识别4状态，转移矩阵合理

  战役分割算法     decode_campaigns()   识别完整吸筹→拉升→派发链条

  可视化验证       战役时间线图         AAPL/茅台等有明显战役结构

  基础DNA提取      dna_extractor.py     提取的DNA结构完整
  -------------------------------------------------------------------

### Week 3: 经验库与相似度

  -------------------------------------------------------------------
  任务            输出                  验收标准
  --------------- --------------------- -----------------------------
  ChromaDB集成    experience_db.py      可存储/检索向量

  嵌入向量构建    \_build_embedding()   50维价格+3维波动+2维成交量

  相似度匹配      find_similar()        同股票案例相似度\>80%

  跨板块学习      sector_transfer       同板块案例可迁移
  -------------------------------------------------------------------

### Week 4: 智能分类器 (核心创新)

  -------------------------------------------------------------
  任务            输出                   验收标准
  --------------- ---------------------- ----------------------
  5维度评分算法   task_classifier.py     各维度评分0-100合理

  决策逻辑        \_make_decision()      4类决策边界清晰

  工作流建议      \_suggest_workflow()   每类决策有明确步骤

  前端集成        分类决策面板           实时显示决策和理由
  -------------------------------------------------------------

### Week 5: 桥接系统 (核心创新)

  ---------------------------------------------------------------------
  任务           输出                         验收标准
  -------------- ---------------------------- -------------------------
  提示词生成器   bridge_prompt_generator.py   5类查询模板完整

  双框界面       bridge_interface.py          TO AI / FROM AI交互流畅

  基础解析器     bridge_response_parser.py    可提取JSON/表格/关键词

  端到端测试     完整桥接流程                 用户可复制粘贴完成分析
  ---------------------------------------------------------------------

### Week 6: 多源解析与质控

  ---------------------------------------------------------------------
  任务         输出                        验收标准
  ------------ --------------------------- ----------------------------
  多源检测     \_detect_source()           自动识别Kimi/通义/Claude等

  源特定解析   5个parse\_\*方法            各源有针对性策略

  幻觉检测     \_detect_hallucinations()   数值异常/矛盾/无来源检测

  质量评估     \_assess_quality()          完整度/准确性/时效性评分
  ---------------------------------------------------------------------

### Week 7: 融合与优化

  --------------------------------------------------------------
  任务           输出                    验收标准
  -------------- ----------------------- -----------------------
  结果融合引擎   fusion_engine.py        本地+桥接结果加权融合

  冲突解决       \_resolve_conflicts()   不一致时给出判断逻辑

  数据溯源       完整溯源显示            每字段标注来源和时点

  性能优化       缓存策略优化            重复查询命中缓存
  --------------------------------------------------------------

### Week 8: 前端完善与测试

  --------------------------------------------------------------
  任务         输出                 验收标准
  ------------ -------------------- ----------------------------
  可视化优化   Plotly图表           战役时间线、雷达图、仪表盘

  监控列表     watchlist.py         自选股批量分析、预警

  回测验证     backtest.py          历史战役识别准确率\>70%

  文档完善     README + 使用指南    新用户可独立部署使用
  --------------------------------------------------------------

------------------------------------------------------------------------

## 六、核心类定义汇总

### 6.1 数据类


    # src/models/data_models.py

    from dataclasses import dataclass
    from typing import Dict, List, Optional, Any
    import numpy as np
    from datetime import datetime
    from enum import Enum

    class DecisionType(Enum):
        LOCAL_FULL = "local_full"
        LOCAL_WITH_OPTION = "local_with_option"
        BRIDGE_RECOMMENDED = "bridge_recommended"
        BRIDGE_REQUIRED = "bridge_required"

    class BridgeSource(Enum):
        KIMI = "kimi"
        TONGYI = "tongyi"
        DEEPSEEK = "deepseek"
        CLAUDE = "claude"
        CHATGPT = "chatgpt"
        UNKNOWN = "unknown"

    @dataclass
    class ClassificationResult:
        decision: DecisionType
        scores: Dict[str, float]
        confidence_interval: tuple
        reasons: List[str]
        risk_factors: List[str]
        suggested_workflow: Dict
        estimated_cost: Dict
        fallback_plan: str

    @dataclass
    class CampaignDNA:
        symbol: str
        campaign_id: int
        start_date: str
        end_date: str
        duration_days: int
        total_return: float
        max_drawdown: float
        phase_durations: Dict[str, int]
        phase_returns: Dict[str, float]
        signature: Dict[str, Any]
        feature_summary: Dict[str, float]
        sector: Optional[str] = None

    @dataclass
    class ParsedBridgeResult:
        source: BridgeSource
        query_type: str
        extracted_data: Dict[str, Any]
        raw_segments: Dict[str, str]
        confidence: float
        data_quality: Dict[str, Any]
        hallucination_alerts: List[str]
        timestamp: datetime
        parsing_method: str

    @dataclass
    class FusionResult:
        stage: str
        confidence: float
        reasoning: str
        local_contribution: Dict
        bridge_contributions: List[Dict]
        data_sources: List[str]
        conflict_notes: List[str]
        final_judgment: str

### 6.2 核心接口类


    # src/interfaces/core_interfaces.py

    class ITaskClassifier:
        def classify(self, context: Dict) -> ClassificationResult: ...

    class ICampaignHMM:
        def fit(self, features: pd.DataFrame) -> 'ICampaignHMM': ...
        def predict(self, features: pd.DataFrame) -> tuple: ...
        def decode_campaigns(self, states: np.ndarray, dates: pd.DatetimeIndex) -> List[Dict]: ...

    class IExperienceDB:
        def store(self, dna: CampaignDNA) -> None: ...
        def find_similar(self, signature: Dict, symbol: Optional[str], top_k: int) -> List[Dict]: ...

    class IBridgePromptGenerator:
        def generate(self, query_type: str, context: Dict, local_pre: Dict) -> str: ...

    class IBridgeResponseParser:
        def parse(self, raw: str, query_type: str, expected: Dict, source_hint: Optional[str]) -> ParsedBridgeResult: ...

    class IFusionEngine:
        def fuse(self, local: Dict, bridge_results: List[ParsedBridgeResult]) -> FusionResult: ...

------------------------------------------------------------------------

## 七、验收标准

### 7.1 功能验收

  --------------------------------------------------------------------------------------------------------
  测试场景            输入                       期望输出                        通过标准
  ------------------- -------------------------- ------------------------------- -------------------------
  本地完整分析        600519.SH (茅台，5年数据)  直接显示战役时间线+阶段判断     5秒内出结果，无桥接提示

  可选增强            000001.SZ                  显示本地结果+可选桥接按钮       用户可选择是否增强
                      (平安银行，信号矛盾)                                       

  必须桥接            688xxx.SH                  阻塞提示，要求完成3步查询       未完成查询无法继续
                      (新股，3个月数据)                                          

  桥接解析            Kimi回答（股东人数JSON）   解析出结构化数据，置信度\>80%   幻觉检测通过

  结果融合            本地+HMM 65% + Kimi筹码    融合置信度78%，标注数据来源     冲突解决合理
                      85%                                                        
  --------------------------------------------------------------------------------------------------------

### 7.2 性能指标

  -----------------------------------------------------
  指标             目标         测试方法
  ---------------- ------------ -----------------------
  本地处理占比     \>80%        100只历史完整股票测试

  平均响应时间     \<5秒 (本地) 本地全流程计时

  桥接解析准确率   \>85%        50个真实Kimi回答测试

  幻觉检测召回率   \>90%        人工标注20个异常回答

  战役识别准确率   \>70%        历史战役回测验证
  -----------------------------------------------------

------------------------------------------------------------------------

## 八、部署指南

### 8.1 环境要求


    # 硬件

    - CPU: 8核+

    - 内存: 16GB+

    - 显卡: 8GB显存 (RTX 3060 12GB或更高，用于Qwen3:8B)

    - 存储: 50GB SSD

    # 软件

    - Python 3.11+

    - Ollama (本地LLM服务)

    - Git (克隆仓库)

### 8.2 快速启动


    # 1. 克隆项目

    git clone https://github.com/yourname/stock-campaign-analyzer.git
    cd stock-campaign-analyzer

    # 2. 安装依赖

    pip install -r requirements.txt

    # 3. 下载Qwen3:8B

    ollama pull qwen3:8b

    # 4. 配置数据API (可选，有免费额度)

    export TUSHARE_TOKEN=your_token_here

    # 5. 启动

    python src/main.py

    # 6. 访问

    # 浏览器打开 http://localhost:7860

### 8.3 使用流程


    1. 输入股票代码 (如 600519.SH)
    2. 系统自动分类决策 (显示在顶部面板)
    3. 如为LOCAL_FULL: 直接查看分析结果
    4. 如为桥接模式: 
       a. 复制TO AI框内容到Kimi (kimi.moonshot.cn)
       b. 粘贴AI回答到FROM AI框
       c. 点击解析，确认数据质量
       d. 查看融合结果
    5. 保存到经验库，加入监控列表

------------------------------------------------------------------------

这份完整设计书涵盖了从架构到实现的全部细节，大模型开发者可以直接基于此进行开发。需要我补充任何特定模块的伪代码、测试用例，或者部署配置的详细步骤吗？

------------------------------------------------------------------------

**Kimi:**

我来为您定制Mac mini
4最低配的简化安装方案，只需要打开Docker、双击脚本、浏览器访问三步。

------------------------------------------------------------------------

# Mac mini 4 最低配专用安装方案

## 一、硬件适配说明

  -------------------------------------------------------
  配置项   Mac mini 4最低配  适配策略
  -------- ----------------- ----------------------------
  芯片     Apple M4 (10核)   使用CPU模式，M4性能足够

  内存     16GB              精简服务，控制并发

  存储     256GB SSD         数据定期清理，外接硬盘可选

  GPU      10核集成GPU       不使用CUDA，纯CPU推理
  -------------------------------------------------------

**关键决策**: 不使用GPU加速，Qwen3:8B通过Apple Silicon
CPU运行，速度可接受（约5-10秒/请求）

------------------------------------------------------------------------

## 二、三步使用流程


    第一步: 打开Docker Desktop (点击Dock图标)
        ↓
    第二步: 双击 "启动股票分析系统.command" 脚本
        ↓
    第三步: 浏览器自动打开 http://localhost:7860

------------------------------------------------------------------------

## 三、详细安装步骤

### 3.1 安装Docker Desktop


    # 1. 下载Docker Desktop for Mac (Apple Silicon)

    # 访问: https://www.docker.com/products/docker-desktop

    # 点击 "Download for Mac - Apple Chip"

    # 2. 安装

    # 双击下载的 Docker.dmg

    # 将Docker图标拖到Applications

    # 3. 首次启动配置

    # 打开Docker Desktop

    # Settings -> General:

    #   ☑️ Start Docker Desktop when you log in

    #   ☐ Open Docker Dashboard when Docker Desktop starts (取消，减少干扰)

    #   ☑️ Use Virtualization framework

    #   ☑️ Use Rosetta for x86/amd64 emulation

### 3.2 创建项目文件夹


    # 在"文稿"中创建项目文件夹

    mkdir -p ~/Documents/StockAnalyzer
    cd ~/Documents/StockAnalyzer

    # 创建必要文件（见下方）

### 3.3 创建核心文件

**文件1: docker-compose.yml**


    # ~/Documents/StockAnalyzer/docker-compose.yml

    version: '3.8'

    services:
      ollama:
        image: ollama/ollama:latest
        container_name: stock-ollama
        # Mac M4使用CPU模式（稳定可靠）
        environment:

          - OLLAMA_CPU_ONLY=1

          - OLLAMA_NUM_THREADS=8

        volumes:

          - ollama_data:/root/.ollama

        ports:

          - "11434:11434"

        # M4优化: 限制内存使用
        deploy:
          resources:
            limits:
              memory: 8G
            reservations:
              memory: 4G

      app:
        build:
          context: .
          dockerfile: Dockerfile.mac
        container_name: stock-app
        ports:

          - "7860:7860"

        volumes:

          - ./data:/app/data

          - ./config:/app/config

        environment:

          - OLLAMA_HOST=http://ollama:11434

          - GRADIO_SERVER_NAME=0.0.0.0

          - GRADIO_SERVER_PORT=7860

          - SYSTEM_MEMORY_LIMIT=12G

        depends_on:

          - ollama

        # 等待Ollama就绪后自动拉取模型
        command: >
          sh -c "
            echo '⏳ 等待Ollama服务就绪...' &&
            sleep 10 &&
            echo '⬇️ 下载Qwen3:8B模型（首次约5-10分钟）...' &&
            curl -X POST http://ollama:11434/api/pull -d '{\"name\": \"qwen3:8b\"}' &&
            echo '✅ 模型就绪，启动应用...' &&
            python src/main.py
          "
        deploy:
          resources:
            limits:
              memory: 4G

      # 可选: 轻量级ChromaDB
      chroma:
        image: chromadb/chroma:latest
        container_name: stock-chroma
        volumes:

          - chroma_data:/chroma/chroma

        environment:

          - IS_PERSISTENT=TRUE

          - PERSIST_DIRECTORY=/chroma/chroma

          - ANONYMIZED_TELEMETRY=FALSE

        deploy:
          resources:
            limits:
              memory: 1G

    volumes:
      ollama_data:
      chroma_data:

**文件2: Dockerfile.mac**


    # ~/Documents/StockAnalyzer/Dockerfile.mac

    FROM --platform=linux/arm64 python:3.11-slim

    WORKDIR /app

    # 安装系统依赖

    RUN apt-get update && apt-get install -y \
        gcc g++ git curl \
        && rm -rf /var/lib/apt/lists/*

    # 安装Python依赖（预编译包加速）

    COPY requirements-mac.txt .
    RUN pip install --no-cache-dir -r requirements-mac.txt

    # 复制代码

    COPY . .

    # 创建目录

    RUN mkdir -p data/cache data/experience logs config

    EXPOSE 7860

    CMD ["python", "src/main.py"]

**文件3: requirements-mac.txt**


    # 精简依赖，适配Mac M4

    numpy==1.26.4
    pandas==2.1.4
    scipy==1.11.4

    # 数据处理

    yfinance==0.2.28
    akshare==1.11.0  # 国内数据，无需Tushare积分

    # ML/AI（纯CPU版本）

    hmmlearn==0.3.0
    scikit-learn==1.3.2
    chromadb==0.4.18
    sentence-transformers==2.2.2 --no-deps  # 精简依赖

    # LLM

    ollama==0.1.8
    openai==1.6.0

    # Web

    gradio==4.12.0
    plotly==5.18.0

    # 工具

    python-dotenv==1.0.0
    pyyaml==6.0.1
    requests==2.31.0
    pyperclip==1.8.2

**文件4: 启动脚本 (关键)**


    #!/bin/bash

    # ~/Documents/StockAnalyzer/启动股票分析系统.command

    # 获取脚本所在目录

    cd "$(dirname "$0")"

    # 打开终端窗口并执行

    osascript <<EOF
    tell application "Terminal"
        do script "
            cd '$(pwd)'
            echo '🚀 启动股票战役周期分析系统...'
            echo ''
            echo '步骤1: 检查Docker...'
            if ! docker info > /dev/null 2>&1; then
                echo '❌ Docker未运行，请先打开Docker Desktop'
                echo '   等待Docker启动后，再次运行此脚本'
                exit 1
            fi
            echo '✅ Docker运行正常'
            echo ''
            echo '步骤2: 启动服务...'
            echo '   首次启动将下载约5GB数据（模型+镜像）'
            echo '   请保持网络连接，等待10-15分钟'
            echo ''
            docker-compose up --build -d
            echo ''
            echo '⏳ 等待服务就绪...'
            sleep 30
            echo '✅ 系统启动完成！'
            echo ''
            echo '🌐 正在打开浏览器...'
            open http://localhost:7860
            echo ''
            echo '📝 后续操作:'
            echo '   - 浏览器中使用系统'
            echo '   - 分析股票如: AAPL, 600519.SH, 000001.SZ'
            echo '   - 完成后在此窗口按 Ctrl+C 停止服务'
            echo ''
            docker-compose logs -f app
        "
        activate
    end tell
    EOF

**文件5: 停止脚本**


    #!/bin/bash

    # ~/Documents/StockAnalyzer/停止系统.command

    cd "$(dirname "$0")"

    osascript <<EOF
    tell application "Terminal"
        do script "
            cd '$(pwd)'
            echo '🛑 停止股票分析系统...'
            docker-compose down
            echo '✅ 已停止，数据已保存'
            echo '   下次启动将保留所有历史分析'
        "
        activate
    end tell
    EOF

**文件6: 简化版配置**


    # ~/Documents/StockAnalyzer/config/settings.yaml

    # Mac mini 4优化配置

    system:
      name: "股票战役周期分析系统"
      version: "1.0.0-mac"
      
      # 内存优化
      max_memory_gb: 12
      cache_strategy: "lite"  # 精简缓存
      
      # 并发控制
      max_concurrent: 1  # 单任务，避免内存压力
      
      # 数据保留
      max_cache_days: 30  # 30天自动清理
      max_campaigns_per_stock: 10  # 每股票最多保留10个战役

    data:
      # 数据源优先级
      sources:

        - yfinance    # 美股/港股

        - akshare     # A股（免费，无需积分）

      
      # 默认设置
      default_period: "3y"  # 3年（减少内存占用）
      default_interval: "1d"
      
      # 缓存路径
      cache_dir: "/app/data/cache"

    llm:
      # 本地Ollama
      local_model: "qwen3:8b"
      ollama_host: "http://ollama:11434"
      
      # 性能优化
      temperature: 0.3
      max_tokens: 1500  # 减少生成长度，加速响应
      
      # 桥接阈值
      bridge_threshold: 60
      
      # 支持的桥接源（手动模式）
      bridge_sources:

        - name: "kimi"

          url: "https://kimi.moonshot.cn"
          description: "Moonshot Kimi，推荐"

        - name: "tongyi"

          url: "https://tongyi.aliyun.com"
          description: "阿里通义千问"

        - name: "deepseek"

          url: "https://chat.deepseek.com"
          description: "DeepSeek"

    features:
      # 精简特征集（70项->50项，加速计算）
      enabled_categories:

        - price      # 价格行为（保留核心15项）

        - volume     # 成交量（保留核心10项）

        - time       # 时间节奏（保留核心8项）

        - chip_estimate  # 筹码估算（保留核心6项）

        # 移除: A股特色复杂特征（需要桥接获取）

    web:
      # Gradio优化
      share: false  # 仅本地访问
      server_name: "0.0.0.0"
      server_port: 7860
      
      # 界面简化
      show_tech_details: false  # 默认隐藏技术细节
      default_view: "simple"    # 简洁视图

### 3.4 创建源代码

**最小可运行版本** (`src/main.py`):


    #!/usr/bin/env python3

    """
    股票战役周期AI分析系统 - Mac mini 4优化版
    """

    import os
    import sys
    import gradio as gr
    import pandas as pd
    import numpy as np
    from datetime import datetime
    import json

    # 确保目录存在

    os.makedirs('data/cache', exist_ok=True)
    os.makedirs('data/experience', exist_ok=True)
    os.makedirs('logs', exist_ok=True)

    # 简化版系统（适配Mac M4）

    class SimpleStockAnalyzer:
        def __init__(self):
            self.ollama_host = os.getenv('OLLAMA_HOST', 'http://localhost:11434')
            self.check_ollama()
            
        def check_ollama(self):
            """检查Ollama连接"""
            import requests
            try:
                r = requests.get(f"{self.ollama_host}/api/tags", timeout=5)
                if r.status_code == 200:
                    models = r.json().get('models', [])
                    has_qwen = any('qwen' in m.get('name', '').lower() for m in models)
                    if has_qwen:
                        print("✅ Ollama连接正常，Qwen模型已加载")
                    else:
                        print("⏳ Ollama正常，正在等待模型下载...")
                else:
                    print("⚠️ Ollama响应异常")
            except Exception as e:
                print(f"❌ Ollama连接失败: {e}")
        
        def analyze(self, symbol):
            """简化分析流程"""
            # 1. 获取数据
            df = self.fetch_data(symbol)
            if df is None:
                return "数据获取失败", None
            
            # 2. 基础特征
            features = self.calc_features(df)
            
            # 3. 简单趋势判断（替代HMM）
            trend = self.simple_trend_analysis(df, features)
            
            # 4. 生成桥接提示词
            bridge_prompt = self.generate_bridge_prompt(symbol, df, features, trend)
            
            # 5. 返回结果
            chart = self.plot_price(df, trend)
            
            result = f"""

    ## 分析结果: {symbol}

    ### 趋势判断

    - 当前趋势: {trend['direction']}

    - 置信度: {trend['confidence']}%

    - 建议: {trend['suggestion']}

    ### 关键指标

    - 当前价格: ¥{trend['current_price']:.2f}

    - 20日均线: ¥{trend['ma20']:.2f}

    - 60日均线: ¥{trend['ma60']:.2f}

    - RSI(14): {trend['rsi']:.1f}

    ### 下一步

    系统建议 **{trend['recommendation']}** 处理方案
    """
            
            return result, chart, bridge_prompt
        
        def fetch_data(self, symbol):
            """获取数据（使用yfinance）"""
            try:
                import yfinance as yf
                ticker = yf.Ticker(symbol)
                df = ticker.history(period="3y")
                return df
            except Exception as e:
                print(f"数据获取失败: {e}")
                return None
        
        def calc_features(self, df):
            """计算基础特征"""
            features = {}
            
            # 价格
            features['returns'] = df['Close'].pct_change()
            features['ma20'] = df['Close'].rolling(20).mean()
            features['ma60'] = df['Close'].rolling(60).mean()
            
            # RSI
            delta = df['Close'].diff()
            gain = delta.where(delta > 0, 0).rolling(14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
            rs = gain / loss
            features['rsi'] = 100 - (100 / (1 + rs))
            
            # 成交量
            features['volume_ma'] = df['Volume'].rolling(20).mean()
            
            return features
        
        def simple_trend_analysis(self, df, features):
            """简化趋势分析（替代完整HMM）"""
            close = df['Close'].iloc[-1]
            ma20 = features['ma20'].iloc[-1]
            ma60 = features['ma60'].iloc[-1]
            rsi = features['rsi'].iloc[-1]
            
            # 趋势判断
            if close > ma20 > ma60:
                direction = "上升趋势"
                confidence = 70
                suggestion = "可能处于拉升期"
                recommendation = "LOCAL_WITH_OPTION"  # 建议本地+可选增强
            elif close < ma20 < ma60:
                direction = "下降趋势"
                confidence = 65
                suggestion = "可能处于派发期或下跌"
                recommendation = "BRIDGE_RECOMMENDED"  # 建议桥接确认
            else:
                direction = "震荡整理"
                confidence = 50
                suggestion = "可能处于吸筹期或洗盘期，信号不明确"
                recommendation = "BRIDGE_REQUIRED"  # 建议必须桥接
            
            return {
                'direction': direction,
                'confidence': confidence,
                'suggestion': suggestion,
                'recommendation': recommendation,
                'current_price': close,
                'ma20': ma20,
                'ma60': ma60,
                'rsi': rsi
            }
        
        def generate_bridge_prompt(self, symbol, df, features, trend):
            """生成桥接提示词"""
            
            recent = df.tail(20)
            price_change = (recent['Close'].iloc[-1] / recent['Close'].iloc[0] - 1) * 100
            
            prompt = f"""请深度分析股票 {symbol} 的战役周期阶段：

    【技术形态】

    - 当前价格: ¥{trend['current_price']:.2f}

    - 20日均线: ¥{trend['ma20']:.2f} ({'上方' if trend['current_price'] > trend['ma20'] else '下方'})

    - 60日均线: ¥{trend['ma60']:.2f}

    - RSI(14): {trend['rsi']:.1f} ({'超买' if trend['rsi'] > 70 else '超卖' if trend['rsi'] < 30 else '中性'})

    - 近20日涨跌: {price_change:+.2f}%

    【初步判断】
    系统初步判断: {trend['direction']}，置信度{trend['confidence']}%

    【需要确认】
    1. 当前股东人数及季度变化趋势
    2. 机构持仓比例变化
    3. 近期资金流向（主力/散户）
    4. 所属板块热度排名
    5. 重要公告或催化剂

    请给出：
    1. 明确的战役阶段判断（吸筹/洗盘/拉升/派发）
    2. 置信度及关键依据
    3. 与历史相似案例的对比
    4. 未来1-2周关键观察信号
    5. 风险提示

    输出格式建议包含JSON数据块便于解析。
    """
            return prompt
        
        def plot_price(self, df, trend):
            """绘制价格图"""
            import plotly.graph_objects as go
            
            fig = go.Figure()
            
            # K线
            fig.add_trace(go.Scatter(
                x=df.index, y=df['Close'],
                mode='lines',
                name='收盘价',
                line=dict(color='blue', width=1)
            ))
            
            # 均线
            fig.add_trace(go.Scatter(
                x=df.index, y=trend['ma20'],
                mode='lines',
                name='MA20',
                line=dict(color='orange', width=1)
            ))
            
            fig.add_trace(go.Scatter(
                x=df.index, y=trend['ma60'],
                mode='lines',
                name='MA60',
                line=dict(color='green', width=1)
            ))
            
            fig.update_layout(
                title=f"价格走势 - 初步判断: {trend['direction']}",
                height=400,
                showlegend=True
            )
            
            return fig

    # 创建Gradio界面

    def create_ui():
        analyzer = SimpleStockAnalyzer()
        
        with gr.Blocks(title="股票战役周期分析系统", theme=gr.themes.Soft()) as demo:
            gr.Markdown("# 📈 股票战役周期分析系统")
            gr.Markdown("Mac mini 4优化版 | 本地Qwen3:8B + 手动桥接模式")
            
            with gr.Row():
                symbol_input = gr.Textbox(
                    label="股票代码",
                    placeholder="输入如: AAPL, 600519.SH, 000001.SZ",
                    value="600519.SH"
                )
                analyze_btn = gr.Button("🔍 分析", variant="primary")
            
            with gr.Row():
                with gr.Column(scale=2):
                    result_output = gr.Markdown(label="分析结果")
                    price_chart = gr.Plot(label="价格走势")
                
                with gr.Column(scale=1):
                    gr.Markdown("### 🔗 手动桥接")
                    bridge_prompt = gr.Textbox(
                        label="复制到Kimi/通义/DeepSeek",
                        lines=10,
                        interactive=True
                    )
                    gr.Markdown("""

    **使用流程:**

    1. 复制上方提示词
    2. 打开 [Kimi](https://kimi.moonshot.cn) 粘贴
    3. 将AI回答粘贴回下方
    4. 点击解析获取最终结果
    """)
                    bridge_response = gr.Textbox(
                        label="粘贴AI回答",
                        lines=5,
                        placeholder="在此粘贴AI的完整回答..."
                    )
                    parse_btn = gr.Button("✅ 解析桥接结果")
                    final_result = gr.Markdown(label="融合结果")
            
            # 事件绑定
            def on_analyze(symbol):
                result, chart, prompt = analyzer.analyze(symbol)
                return result, chart, prompt
            
            analyze_btn.click(
                fn=on_analyze,
                inputs=symbol_input,
                outputs=[result_output, price_chart, bridge_prompt]
            )
            
            # 桥接解析（简化版）
            def on_parse(response):
                return f"✅ 已解析桥接结果（完整版需开发）\n\n原始回答长度: {len(response)} 字符"
            
            parse_btn.click(
                fn=on_parse,
                inputs=bridge_response,
                outputs=final_result
            )
            
            gr.Markdown("---")
            gr.Markdown("💡 **提示**: 首次使用建议输入 **600519.SH** (贵州茅台) 或 **AAPL** (苹果) 测试")
        
        return demo

    if __name__ == "__main__":
        print("🚀 启动股票战役周期分析系统...")
        print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("📝 日志: logs/app.log")
        
        demo = create_ui()
        demo.launch(
            server_name="0.0.0.0",
            server_port=7860,
            show_error=True
        )

### 3.5 设置脚本权限


    # 在Terminal中执行

    cd ~/Documents/StockAnalyzer

    # 设置脚本可执行

    chmod +x "启动股票分析系统.command"
    chmod +x "停止系统.command"

    # 创建图标（可选）

    # 右键.command文件 -> 显示简介 -> 粘贴图标

------------------------------------------------------------------------

## 四、使用流程

### 首次使用


    1. 打开 "启动台" -> 找到 "Docker" -> 点击启动
       （等待Docker状态栏图标显示🐳）

    2. 打开 "访达" -> "文稿" -> "StockAnalyzer"

       -> 双击 "启动股票分析系统.command"

    3. 自动打开终端，显示启动日志
       （首次约10-15分钟下载模型）

    4. 浏览器自动打开 http://localhost:7860
       （如未自动打开，手动访问）

    5. 输入股票代码，开始使用

### 日常使用


    1. 确保Docker运行（状态栏有🐳图标）

    2. 双击 "启动股票分析系统.command"

    3. 浏览器自动打开，开始使用

    4. 完成后:

       - 方式A: 关闭终端窗口（自动停止）

       - 方式B: 双击 "停止系统.command"（优雅停止）

### 关闭系统

\`\`\`

方式

------------------------------------------------------------------------
