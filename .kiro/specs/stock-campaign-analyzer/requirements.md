# 需求文档 - 股票战役周期AI分析系统

## 简介

股票战役周期AI分析系统（Campaign Cycle Analyzer）是一个智能分层的个股战役周期分析系统，专门针对中国A股市场。系统通过解构股票历史数据，自动识别吸筹-拉升-派发的完整战役周期，提取"操盘DNA"存储至向量经验库，并智能判断当前所处阶段。系统采用零API成本设计，最大化本地处理能力（Qwen3:8B处理80%常规分析），仅在数据缺失、复杂推理或低置信度时通过手动桥接模式触发增强分析。

## 术语表

- **System**: 股票战役周期AI分析系统
- **TaskClassifier**: 智能任务分类器，负责评估任务复杂度并决定处理路径
- **CampaignHMM**: 战役解构引擎，使用隐马尔可夫模型识别战役周期
- **ExperienceDB**: DNA经验库，基于向量数据库存储历史战役特征
- **BridgeSystem**: 手动桥接系统，提供本地LLM与外部AI的交互接口
- **BridgeResponseParser**: 多源响应解析器，解析不同AI来源的响应
- **Campaign**: 战役周期，包含吸筹、拉升、派发三个完整阶段
- **Local_LLM**: 本地大语言模型（Ollama + Qwen3:8B）
- **A_Share_Market**: 中国A股市场
- **Feature_Engine**: 特征工程模块，提取70+项技术和A股特色指标
- **Visualization_Module**: 可视化分析模块
- **Stock_Watchlist**: 用户自选股监控列表
- **Campaign_DNA**: 战役DNA，提取的战役特征向量
- **Bridge_Mode**: 桥接模式，通过用户手动复制粘贴实现AI增强
- **Confidence_Score**: 置信度评分，用于判断是否需要桥接增强

## 需求

### 需求 1: 智能任务分类与路由

**用户故事:** 作为系统用户，我希望系统能自动判断任务复杂度并选择最优处理路径，以便在保证分析质量的同时最小化外部API调用成本。

#### 验收标准

1. THE TaskClassifier SHALL 评估每个分析任务的5个维度（数据完整性、推理复杂度、历史相似度、时间敏感性、置信度要求）
2. WHEN 任务综合评分低于阈值（<0.7），THE TaskClassifier SHALL 将任务路由至Local_LLM进行处理
3. WHEN 任务综合评分高于阈值（>=0.7），THE TaskClassifier SHALL 触发Bridge_Mode并提示用户进行手动桥接
4. THE TaskClassifier SHALL 记录每次分类决策及其评分详情至日志
5. THE TaskClassifier SHALL 在30毫秒内完成单次任务分类

### 需求 2: 战役周期识别与解构

**用户故事:** 作为投资者，我希望系统能自动识别股票的完整战役周期（吸筹-拉升-派发），以便我了解主力操盘节奏。

#### 验收标准

1. THE CampaignHMM SHALL 使用4状态隐马尔可夫模型（吸筹、拉升、派发、观望）识别战役阶段
2. WHEN 输入股票历史数据，THE CampaignHMM SHALL 输出每日所属状态及状态转移概率
3. THE CampaignHMM SHALL 识别完整战役周期（包含吸筹→拉升→派发的完整序列）
4. WHEN 战役周期持续时间少于20个交易日，THE CampaignHMM SHALL 标记为无效战役并过滤
5. THE CampaignHMM SHALL 为每个识别的战役计算置信度评分（0-1范围）
6. THE CampaignHMM SHALL 在处理单只股票250个交易日数据时完成时间不超过2秒

### 需求 3: 战役DNA提取与存储

**用户故事:** 作为系统，我需要提取并存储历史战役的特征向量，以便后续进行相似度匹配和经验学习。

#### 验收标准

1. THE Feature_Engine SHALL 从每个战役周期提取70项以上特征（包括技术指标、A股特色指标、资金流向）
2. THE Feature_Engine SHALL 提取A股特色特征（涨停次数、板块联动系数、北向资金流入比例、真实筹码集中度）
3. THE ExperienceDB SHALL 将Campaign_DNA以向量形式存储至ChromaDB
4. THE ExperienceDB SHALL 为每个Campaign_DNA关联元数据（股票代码、时间范围、收益率、战役类型）
5. WHEN 存储Campaign_DNA，THE ExperienceDB SHALL 生成唯一标识符并返回存储确认
6. THE ExperienceDB SHALL 支持批量存储操作（单次最多100个Campaign_DNA）

### 需求 4: 相似战役匹配与检索

**用户故事:** 作为投资者，我希望系统能找到与当前股票走势相似的历史战役案例，以便参考历史经验做出决策。

#### 验收标准

1. WHEN 用户请求相似战役匹配，THE ExperienceDB SHALL 计算当前股票特征向量与历史Campaign_DNA的余弦相似度
2. THE ExperienceDB SHALL 返回相似度最高的前10个历史战役案例
3. THE ExperienceDB SHALL 为每个匹配结果提供相似度评分（0-1范围）和关键特征对比
4. WHEN 相似度最高的案例评分低于0.6，THE System SHALL 提示用户"无高度相似历史案例"
5. THE ExperienceDB SHALL 在500毫秒内完成单次相似度检索（数据库包含10000个Campaign_DNA）

### 需求 5: 混合桥接系统（手动/自动模式）

**用户故事:** 作为系统用户，当本地LLM无法处理复杂任务时，我希望可以选择手动复制粘贴或自动API调用的方式与外部AI交互，以便在零成本和便捷性之间灵活选择。

#### 验收标准

1. THE BridgeSystem SHALL 提供模式切换按钮（"手动模式" / "自动模式"）
2. THE BridgeSystem SHALL 持久化保存用户选择的桥接模式（存储至配置文件）
3. WHEN 用户首次使用系统，THE BridgeSystem SHALL 默认使用手动模式

#### 手动模式验收标准

4. WHEN 处于手动模式且TaskClassifier触发Bridge_Mode，THE BridgeSystem SHALL 在界面显示"TO AI"文本框，包含格式化的提示词和上下文数据
5. THE BridgeSystem SHALL 提供"复制到剪贴板"按钮，一键复制"TO AI"内容
6. THE BridgeSystem SHALL 显示"FROM AI"文本框，供用户粘贴外部AI响应
7. WHEN 用户粘贴响应并点击"解析"，THE BridgeResponseParser SHALL 自动检测响应来源（Claude、GPT、Gemini等）
8. THE BridgeResponseParser SHALL 从响应中提取结构化数据（JSON、表格、列表）
9. WHEN 解析失败，THE BridgeResponseParser SHALL 提示用户"响应格式无法识别，请检查内容完整性"并允许重试

#### 自动模式验收标准

10. WHEN 用户切换至自动模式，THE BridgeSystem SHALL 显示API配置面板
11. THE BridgeSystem SHALL 提供输入框用于配置OpenAI兼容API（API端点URL、API密钥、模型名称）
12. THE BridgeSystem SHALL 支持配置多个API提供商（OpenAI、Azure OpenAI、DeepSeek、通义千问、Kimi等）
13. THE BridgeSystem SHALL 验证API配置有效性（测试连接并显示结果）
14. THE BridgeSystem SHALL 加密存储API密钥（使用AES-256加密）
15. WHEN 处于自动模式且TaskClassifier触发Bridge_Mode，THE BridgeSystem SHALL 自动调用配置的API
16. THE BridgeSystem SHALL 在界面显示API调用状态（调用中、成功、失败）
17. THE BridgeSystem SHALL 显示API调用的提示词内容（可折叠查看）
18. THE BridgeSystem SHALL 显示API返回的原始响应（可折叠查看）
19. WHEN API调用失败，THE BridgeSystem SHALL 显示错误信息并提供重试选项
20. WHEN API调用失败，THE BridgeSystem SHALL 提供"切换到手动模式"快捷按钮
21. THE BridgeSystem SHALL 记录API调用统计（调用次数、成功率、平均响应时间、累计Token消耗）
22. THE BridgeSystem SHALL 在界面显示API使用统计仪表板
23. THE BridgeSystem SHALL 支持设置API调用限制（每日最大调用次数、每月最大Token消耗）
24. WHEN 达到API调用限制，THE BridgeSystem SHALL 自动切换至手动模式并通知用户

### 需求 6: 多源AI响应解析

**用户故事:** 作为系统，我需要可靠地解析来自不同AI模型的响应格式，以便提取有效的分析结果。

#### 验收标准

1. THE BridgeResponseParser SHALL 支持解析Claude、GPT-4、Gemini、Qwen的响应格式
2. THE BridgeResponseParser SHALL 识别并提取JSON代码块（```json...```）
3. THE BridgeResponseParser SHALL 识别并提取Markdown表格并转换为结构化数据
4. THE BridgeResponseParser SHALL 识别并提取编号列表和无序列表
5. WHEN 响应包含多种格式，THE BridgeResponseParser SHALL 按优先级提取（JSON > 表格 > 列表）
6. THE BridgeResponseParser SHALL 验证提取数据的完整性（必填字段存在性检查）
7. WHEN 提取的数据通过验证，THE BridgeResponseParser SHALL 返回标准化的Python字典对象

### 需求 7: 多源数据获取与整合

**用户故事:** 作为系统，我需要从多个数据源获取A股市场数据，以便提供全面准确的分析基础。

#### 验收标准

1. THE System SHALL 支持从yfinance、tushare、akshare三个数据源获取股票数据
2. WHEN 主数据源请求失败，THE System SHALL 自动切换至备用数据源
3. THE System SHALL 获取日线数据（开盘价、收盘价、最高价、最低价、成交量、成交额）
4. THE System SHALL 获取A股特色数据（涨跌停状态、板块分类、北向资金流向、龙虎榜数据）
5. THE System SHALL 将获取的原始数据存储为Parquet格式以优化读取性能
6. WHEN 数据存在缺失值，THE System SHALL 记录缺失日期并在TaskClassifier评分中降低数据完整性得分

### 需求 8: 特征工程与A股优化

**用户故事:** 作为系统，我需要提取丰富的技术指标和A股特色特征，以便提高战役识别的准确性。

#### 验收标准

1. THE Feature_Engine SHALL 计算基础技术指标（MA、EMA、MACD、RSI、KDJ、布林带）
2. THE Feature_Engine SHALL 计算高级技术指标（ATR、OBV、威廉指标、CCI）
3. THE Feature_Engine SHALL 计算涨停基因特征（历史涨停次数、涨停后N日收益率、连板次数）
4. THE Feature_Engine SHALL 计算板块效应特征（板块内相对强度、板块联动系数）
5. THE Feature_Engine SHALL 计算资金流向特征（主力净流入、北向资金占比、大单成交比例）
6. THE Feature_Engine SHALL 计算筹码分布特征（筹码集中度、获利盘比例、成本分布）
7. THE Feature_Engine SHALL 处理特征缺失值（使用前向填充或行业均值填充）
8. THE Feature_Engine SHALL 对特征进行标准化处理（Z-score标准化）

### 需求 9: 当前阶段智能判断

**用户故事:** 作为投资者，我希望系统能判断当前股票所处的战役阶段，以便我做出买入、持有或卖出决策。

#### 验收标准

1. WHEN 用户查询股票当前状态，THE System SHALL 分析最近20个交易日数据
2. THE System SHALL 输出当前最可能的战役阶段（吸筹、拉升、派发、观望）
3. THE System SHALL 提供阶段判断的置信度评分（0-1范围）
4. THE System SHALL 匹配最相似的3个历史战役案例
5. WHEN Confidence_Score低于0.6，THE System SHALL 建议触发Bridge_Mode进行增强分析
6. THE System SHALL 提供阶段判断的关键依据（前3个最重要特征及其数值）

### 需求 10: 可视化分析与展示

**用户故事:** 作为投资者，我希望通过直观的图表查看战役周期分析结果，以便快速理解股票走势。

#### 验收标准

1. THE Visualization_Module SHALL 使用Plotly生成交互式K线图，叠加战役阶段标注
2. THE Visualization_Module SHALL 生成战役时间线图，显示历史所有战役周期及收益率
3. THE Visualization_Module SHALL 生成特征雷达图，对比当前股票与相似历史案例的关键特征
4. THE Visualization_Module SHALL 生成资金流向瀑布图，展示各类资金的流入流出情况
5. THE Visualization_Module SHALL 支持图表导出为PNG格式（分辨率1920x1080）
6. WHEN 用户悬停在图表数据点，THE Visualization_Module SHALL 显示详细数值和日期信息

### 需求 11: 自选股监控列表

**用户故事:** 作为投资者，我希望创建自选股监控列表并批量分析，以便高效管理我的投资组合（5-20只股票）。

#### 验收标准

1. THE System SHALL 允许用户添加股票至Stock_Watchlist（通过股票代码或名称）
2. THE System SHALL 支持Stock_Watchlist的增删改查操作
3. THE System SHALL 将Stock_Watchlist持久化存储至SQLite数据库
4. WHEN 用户请求批量分析，THE System SHALL 并行处理Stock_Watchlist中所有股票（最多20只）
5. THE System SHALL 生成监控列表汇总报告（包含每只股票的当前阶段、置信度、关键信号）
6. THE System SHALL 在监控列表界面高亮显示高优先级信号（置信度>0.8且处于拉升初期）

### 需求 12: Gradio Web界面

**用户故事:** 作为系统用户，我希望通过友好的Web界面使用所有功能，以便无需编写代码即可进行分析。

#### 验收标准

1. THE System SHALL 使用Gradio 4.0+构建Web界面
2. THE System SHALL 提供单股分析标签页（输入股票代码，显示战役分析结果）
3. THE System SHALL 提供监控列表标签页（管理自选股并批量分析）
4. THE System SHALL 提供桥接增强标签页（显示TO AI和FROM AI交互框）
5. THE System SHALL 提供经验库管理标签页（查看和搜索历史Campaign_DNA）
6. THE System SHALL 在界面底部显示系统状态（Local_LLM连接状态、数据库状态、最后更新时间）
7. WHEN 用户提交分析请求，THE System SHALL 显示进度条和预计完成时间

### 需求 13: 本地LLM集成

**用户故事:** 作为系统，我需要集成本地Ollama + Qwen3:8B模型，以便处理80%的常规分析任务而无需外部API。

#### 验收标准

1. THE System SHALL 在启动时检测Ollama服务可用性
2. WHEN Ollama服务不可用，THE System SHALL 显示错误提示并提供安装指引
3. THE System SHALL 验证Qwen3:8B模型已安装
4. THE Local_LLM SHALL 处理战役阶段描述生成任务
5. THE Local_LLM SHALL 处理相似案例对比分析任务
6. THE Local_LLM SHALL 处理投资建议生成任务（基于当前阶段和历史案例）
7. WHEN Local_LLM响应时间超过10秒，THE System SHALL 显示超时警告并允许用户取消

### 需求 14: Docker容器化部署

**用户故事:** 作为系统管理员，我希望通过Docker容器部署系统，以便在Mac mini 4（M4芯片）上快速安装和运行。

#### 验收标准

1. THE System SHALL 提供Dockerfile支持Python 3.11+运行环境
2. THE System SHALL 在Docker镜像中包含所有Python依赖（requirements.txt）
3. THE System SHALL 配置Docker容器挂载本地数据目录（用于持久化数据库和缓存）
4. THE System SHALL 配置Docker容器暴露Gradio服务端口（默认7860）
5. THE System SHALL 提供docker-compose.yml简化部署流程
6. THE System SHALL 在README中提供完整的Docker部署文档
7. WHEN 容器启动，THE System SHALL 自动初始化数据库和必要目录结构

### 需求 15: 数据持久化与缓存

**用户故事:** 作为系统，我需要高效地存储和检索数据，以便提升分析性能并减少重复数据获取。

#### 验收标准

1. THE System SHALL 使用SQLite存储用户配置、Stock_Watchlist和分析历史
2. THE System SHALL 使用Parquet格式存储股票历史数据（按股票代码分文件）
3. THE System SHALL 使用ChromaDB存储Campaign_DNA向量数据
4. THE System SHALL 实现数据缓存机制（已获取的日线数据缓存7天）
5. WHEN 缓存数据过期，THE System SHALL 自动更新最新数据
6. THE System SHALL 提供数据库备份功能（导出为ZIP文件）
7. THE System SHALL 提供数据库清理功能（删除超过1年的历史缓存）

### 需求 16: 错误处理与日志记录

**用户故事:** 作为系统维护者，我希望系统能记录详细的运行日志并优雅处理错误，以便快速定位和解决问题。

#### 验收标准

1. THE System SHALL 使用Python logging模块记录所有关键操作
2. THE System SHALL 记录INFO级别日志（任务开始、完成、数据获取）
3. THE System SHALL 记录WARNING级别日志（数据缺失、置信度低、缓存过期）
4. THE System SHALL 记录ERROR级别日志（API调用失败、解析错误、数据库错误）
5. THE System SHALL 将日志输出至文件（按日期滚动，保留30天）
6. WHEN 发生未捕获异常，THE System SHALL 记录完整堆栈跟踪并显示用户友好的错误消息
7. THE System SHALL 在Gradio界面提供日志查看器（显示最近100条日志）

### 需求 17: 配置管理

**用户故事:** 作为系统用户，我希望能自定义系统配置参数，以便根据个人需求调整分析行为。

#### 验收标准

1. THE System SHALL 从config.yaml文件加载配置参数
2. THE System SHALL 支持配置TaskClassifier阈值（默认0.7）
3. THE System SHALL 支持配置数据缓存过期时间（默认7天）
4. THE System SHALL 支持配置HMM模型参数（状态数、迭代次数）
5. THE System SHALL 支持配置相似度匹配返回数量（默认10）
6. THE System SHALL 支持配置Ollama服务地址（默认localhost:11434）
7. WHEN 配置文件不存在，THE System SHALL 创建默认配置文件
8. WHEN 配置参数无效，THE System SHALL 使用默认值并记录WARNING日志

### 需求 18: 性能优化

**用户故事:** 作为系统用户，我希望系统响应迅速，以便流畅地进行分析操作。

#### 验收标准

1. THE System SHALL 在3秒内完成单只股票的完整战役分析（250个交易日数据）
2. THE System SHALL 在10秒内完成监控列表批量分析（10只股票）
3. THE System SHALL 使用多线程并行处理监控列表中的股票
4. THE System SHALL 使用numpy向量化操作加速特征计算
5. THE System SHALL 使用Parquet列式存储减少数据读取时间
6. THE System SHALL 实现特征计算结果缓存（相同股票相同日期范围）
7. WHEN 系统内存使用超过12GB，THE System SHALL 清理最旧的缓存数据

### 需求 19: 数据解析器与格式化

**用户故事:** 作为系统，我需要将AI响应解析为标准化格式，以便后续处理和存储。

#### 验收标准

1. THE BridgeResponseParser SHALL 解析JSON格式响应并转换为Python字典
2. THE BridgeResponseParser SHALL 解析Markdown表格并转换为pandas DataFrame
3. THE BridgeResponseParser SHALL 解析文本列表（编号列表、无序列表）并转换为Python列表
4. THE BridgeResponseParser SHALL 处理嵌套JSON结构（最多3层嵌套）
5. THE BridgeResponseParser SHALL 验证必填字段（stage、confidence、reasoning）
6. WHEN 解析后的数据缺少必填字段，THE BridgeResponseParser SHALL 返回错误信息并标注缺失字段
7. THE BridgeResponseParser SHALL 标准化字段名称（转换为snake_case）

### 需求 20: 战役周期序列化与反序列化

**用户故事:** 作为系统，我需要将识别的战役周期序列化存储，以便后续检索和分析。

#### 验收标准

1. THE System SHALL 将Campaign对象序列化为JSON格式
2. THE System SHALL 在序列化时包含所有元数据（股票代码、开始日期、结束日期、阶段序列、收益率）
3. THE System SHALL 在序列化时包含完整的特征向量
4. THE System SHALL 支持从JSON格式反序列化为Campaign对象
5. WHEN 反序列化时数据格式不匹配，THE System SHALL 抛出明确的验证错误
6. THE System SHALL 验证反序列化后的Campaign对象完整性（所有必填字段存在）



### 需求 21: 自适应参数优化与自我进化

**用户故事:** 作为系统，我希望能够根据历史预测结果的准确性，自动调整和优化模型参数，以便随着数据积累持续提升分析准确度。

#### 验收标准

1. THE System SHALL 记录每次战役识别的预测结果和实际结果（预测阶段 vs 实际发生阶段）
2. THE System SHALL 计算预测准确率指标（按股票、按板块、按时间段统计）
3. WHEN 累积分析样本数超过100个，THE System SHALL 触发参数优化流程
4. THE System SHALL 使用贝叶斯优化或网格搜索优化HMM模型参数（状态转移概率、观测概率）
5. THE System SHALL 优化TaskClassifier的5维度权重（基于历史决策质量反馈）
6. THE System SHALL 优化特征权重（基于特征重要性分析）
7. WHEN 参数优化完成，THE System SHALL 在测试集上验证新参数性能
8. WHEN 新参数性能提升超过5%，THE System SHALL 自动应用新参数并记录版本
9. WHEN 新参数性能下降，THE System SHALL 回滚至上一版本参数并记录失败原因
10. THE System SHALL 维护参数演化历史（版本号、参数值、性能指标、应用时间）
11. THE System SHALL 在界面显示当前模型版本和历史性能趋势图
12. THE System SHALL 每周自动执行一次参数优化评估（可配置频率）
13. THE System SHALL 支持用户手动触发参数优化流程
14. THE System SHALL 在参数优化过程中不影响正常分析功能（后台异步执行）
15. THE System SHALL 记录每次优化的详细日志（优化前后参数对比、性能变化、样本数量）

### 需求 22: 预测结果验证与反馈循环

**用户故事:** 作为投资者，我希望系统能够跟踪我的股票预测结果，并告诉我预测的准确性，以便我评估系统的可靠性。

#### 验收标准

1. WHEN 系统预测股票处于某个战役阶段，THE System SHALL 创建预测记录（股票代码、预测日期、预测阶段、置信度）
2. THE System SHALL 在预测后的20个交易日内持续跟踪股票走势
3. THE System SHALL 根据实际走势判断预测是否准确（实际阶段与预测阶段的匹配度）
4. THE System SHALL 计算预测准确率（正确预测数 / 总预测数）
5. THE System SHALL 按不同维度统计准确率（按阶段类型、按置信度区间、按股票板块）
6. THE System SHALL 在用户界面显示预测历史记录和准确率统计
7. WHEN 预测准确率低于60%，THE System SHALL 发出警告并建议重新训练模型
8. THE System SHALL 允许用户手动标注预测结果（正确/错误/部分正确）
9. THE System SHALL 将用户反馈纳入模型优化的训练数据
10. THE System SHALL 生成预测质量报告（每月自动生成）

### 需求 23: 增量学习与模型更新

**用户故事:** 作为系统，我希望能够从新的市场数据中持续学习，以便适应市场环境的变化。

#### 验收标准

1. THE System SHALL 支持增量学习模式（无需重新训练整个模型）
2. WHEN 新增Campaign_DNA超过50个，THE System SHALL 触发增量学习流程
3. THE System SHALL 使用新数据更新HMM模型的状态转移矩阵
4. THE System SHALL 使用新数据更新特征重要性权重
5. THE System SHALL 使用新数据扩充ExperienceDB向量库
6. THE System SHALL 在增量学习过程中保留旧模型作为备份
7. WHEN 增量学习导致性能下降超过10%，THE System SHALL 自动回滚并记录异常
8. THE System SHALL 支持定期全量重训练（每季度一次，可配置）
9. THE System SHALL 在模型更新后自动运行回测验证（使用最近3个月数据）
10. THE System SHALL 记录每次模型更新的详细信息（更新时间、样本数量、性能变化）
