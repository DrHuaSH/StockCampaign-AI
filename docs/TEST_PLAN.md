# 测试计划

## 文档概述

**项目**: 股票战役周期AI分析系统  
**版本**: v1.0  
**日期**: 2024-12  
**状态**: 进行中

本文档定义了系统的完整测试策略、测试用例和验收标准。

## 目录

1. [测试策略](#测试策略)
2. [测试环境](#测试环境)
3. [单元测试](#单元测试)
4. [集成测试](#集成测试)
5. [性能测试](#性能测试)
6. [端到端测试](#端到端测试)
7. [测试数据](#测试数据)
8. [测试执行](#测试执行)
9. [缺陷管理](#缺陷管理)
10. [测试报告](#测试报告)

---

## 测试策略

### 测试金字塔

```
        /\
       /E2E\        端到端测试 (10%)
      /------\
     /集成测试 \     集成测试 (30%)
    /----------\
   /  单元测试   \   单元测试 (60%)
  /--------------\
```

### 测试类型

| 测试类型 | 覆盖率目标 | 优先级 | 执行频率 |
|---------|-----------|--------|---------|
| 单元测试 | >80% | P0 | 每次提交 |
| 集成测试 | >60% | P1 | 每日构建 |
| 性能测试 | 关键路径 | P1 | 每周 |
| 端到端测试 | 核心流程 | P2 | 发布前 |

### 测试原则

1. **自动化优先**: 尽可能自动化测试
2. **快速反馈**: 单元测试应在秒级完成
3. **独立性**: 测试之间互不依赖
4. **可重复性**: 测试结果可重复
5. **清晰性**: 测试意图明确


---

## 测试环境

### 开发环境

- **操作系统**: Windows 11 / macOS / Linux
- **Python版本**: 3.11+
- **依赖管理**: pip + requirements.txt
- **测试框架**: pytest 7.0+
- **覆盖率工具**: pytest-cov

### 测试环境

- **本地测试**: 开发机器
- **CI/CD**: GitHub Actions (可选)
- **Docker测试**: 容器化环境

### 测试数据库

- **SQLite**: 测试专用数据库 `data/test.db`
- **ChromaDB**: 测试向量库 `data/test_chromadb/`
- **Parquet缓存**: 测试缓存 `data/test_parquet/`

### Mock服务

- **Ollama**: Mock本地LLM响应
- **API调用**: Mock外部API
- **数据源**: Mock股票数据源

---

## 单元测试

### 测试范围

单元测试覆盖所有核心模块的独立功能。

### 1. 基础设施层测试

#### 1.1 配置管理 (ConfigManager)

**测试文件**: `tests/test_infrastructure.py`

**测试用例**:

```python
class TestConfigManager:
    def test_load_config_success(self):
        """测试成功加载配置文件"""
        
    def test_load_config_file_not_found(self):
        """测试配置文件不存在时创建默认配置"""
        
    def test_validate_config_valid(self):
        """测试有效配置验证通过"""
        
    def test_validate_config_invalid(self):
        """测试无效配置验证失败"""
        
    def test_get_config_value(self):
        """测试获取配置值"""
        
    def test_set_config_value(self):
        """测试设置配置值"""
        
    def test_hot_reload_config(self):
        """测试配置热更新"""
```

**验收标准**:
- ✅ 配置文件正确加载
- ✅ 缺失配置使用默认值
- ✅ 无效配置抛出异常
- ✅ 配置热更新生效


#### 1.2 日志管理 (LogManager)

**测试文件**: `tests/test_infrastructure.py`

**测试用例**:

```python
class TestLogManager:
    def test_log_initialization(self):
        """测试日志系统初始化"""
        
    def test_log_levels(self):
        """测试不同日志级别"""
        
    def test_log_file_creation(self):
        """测试日志文件创建"""
        
    def test_log_rotation(self):
        """测试日志文件滚动"""
        
    def test_log_format(self):
        """测试日志格式"""
```

**验收标准**:
- ✅ 日志正确写入文件
- ✅ 日志级别过滤正确
- ✅ 日志文件按日期滚动
- ✅ 日志格式符合规范

#### 1.3 数据库管理 (DatabaseManager)

**测试文件**: `tests/test_infrastructure.py`

**测试用例**:

```python
class TestDatabaseManager:
    def test_database_initialization(self):
        """测试数据库初始化"""
        
    def test_create_tables(self):
        """测试创建表结构"""
        
    def test_connection_pool(self):
        """测试连接池管理"""
        
    def test_transaction_commit(self):
        """测试事务提交"""
        
    def test_transaction_rollback(self):
        """测试事务回滚"""
        
    def test_concurrent_access(self):
        """测试并发访问"""
```

**验收标准**:
- ✅ 数据库正确初始化
- ✅ 表结构创建成功
- ✅ 事务正确提交/回滚
- ✅ 支持并发访问

### 2. 数据层测试

#### 2.1 数据获取 (DataManager)

**测试文件**: `tests/test_core_modules.py`

**测试用例**:

```python
class TestDataManager:
    def test_fetch_daily_data_success(self):
        """测试成功获取日线数据"""
        
    def test_fetch_daily_data_cache_hit(self):
        """测试缓存命中"""
        
    def test_fetch_daily_data_source_fallback(self):
        """测试数据源自动切换"""
        
    def test_fetch_special_data(self):
        """测试获取A股特色数据"""
        
    def test_data_validation(self):
        """测试数据验证"""
        
    def test_retry_mechanism(self):
        """测试重试机制"""
```

**验收标准**:
- ✅ 数据获取成功
- ✅ 缓存机制工作
- ✅ 数据源切换正常
- ✅ 数据格式正确


#### 2.2 缓存管理 (ParquetCacheManager)

**测试文件**: `tests/test_cache.py`

**测试用例**:

```python
class TestParquetCacheManager:
    def test_save_cache(self):
        """测试保存缓存"""
        
    def test_load_cache(self):
        """测试加载缓存"""
        
    def test_cache_expiration(self):
        """测试缓存过期"""
        
    def test_cache_cleanup(self):
        """测试缓存清理"""
        
    def test_cache_file_organization(self):
        """测试缓存文件组织"""
```

**验收标准**:
- ✅ 缓存正确保存/加载
- ✅ 过期缓存自动更新
- ✅ 缓存清理正常
- ✅ 文件组织合理

#### 2.3 向量数据库 (ExperienceDB)

**测试文件**: `tests/test_core_modules.py`

**测试用例**:

```python
class TestExperienceDB:
    def test_store_campaign(self):
        """测试存储战役DNA"""
        
    def test_batch_store(self):
        """测试批量存储"""
        
    def test_search_similar(self):
        """测试相似度检索"""
        
    def test_filter_query(self):
        """测试过滤查询"""
        
    def test_get_statistics(self):
        """测试统计信息"""
        
    def test_vector_dimension(self):
        """测试向量维度"""
```

**验收标准**:
- ✅ DNA正确存储
- ✅ 相似度检索准确
- ✅ 过滤查询有效
- ✅ 统计信息正确

### 3. 特征工程测试

#### 3.1 特征计算 (FeatureEngine)

**测试文件**: `tests/test_core_modules.py`

**测试用例**:

```python
class TestFeatureEngine:
    def test_calculate_ma(self):
        """测试移动平均计算"""
        
    def test_calculate_macd(self):
        """测试MACD计算"""
        
    def test_calculate_rsi(self):
        """测试RSI计算"""
        
    def test_calculate_kdj(self):
        """测试KDJ计算"""
        
    def test_calculate_bollinger(self):
        """测试布林带计算"""
        
    def test_calculate_astock_features(self):
        """测试A股特色特征"""
        
    def test_extract_features(self):
        """测试完整特征提取"""
        
    def test_feature_normalization(self):
        """测试特征标准化"""
        
    def test_handle_missing_values(self):
        """测试缺失值处理"""
```

**验收标准**:
- ✅ 所有指标计算正确
- ✅ 特征向量维度正确(70维)
- ✅ 缺失值处理合理
- ✅ 标准化正确


### 4. 核心引擎测试

#### 4.1 HMM模型 (CampaignHMM)

**测试文件**: `tests/test_core_engine.py`

**测试用例**:

```python
class TestCampaignHMM:
    def test_model_initialization(self):
        """测试模型初始化"""
        
    def test_fit_model(self):
        """测试模型训练"""
        
    def test_predict_states(self):
        """测试状态预测"""
        
    def test_extract_campaigns(self):
        """测试战役提取"""
        
    def test_model_save_load(self):
        """测试模型保存/加载"""
        
    def test_incremental_learning(self):
        """测试增量学习"""
        
    def test_convergence(self):
        """测试训练收敛"""
        
    def test_state_transition(self):
        """测试状态转移"""
```

**验收标准**:
- ✅ 模型正确训练
- ✅ 状态预测准确
- ✅ 战役提取有效
- ✅ 模型持久化正常

#### 4.2 阶段分析 (StageAnalyzer)

**测试文件**: `tests/test_stage_analysis.py`

**测试用例**:

```python
class TestStageAnalyzer:
    def test_analyze_current_stage(self):
        """测试当前阶段分析"""
        
    def test_confidence_calculation(self):
        """测试置信度计算"""
        
    def test_key_features_extraction(self):
        """测试关键特征提取"""
        
    def test_similar_campaign_matching(self):
        """测试相似战役匹配"""
        
    def test_low_confidence_handling(self):
        """测试低置信度处理"""
```

**验收标准**:
- ✅ 阶段判断准确
- ✅ 置信度合理(0-1)
- ✅ 关键特征有效
- ✅ 相似匹配准确

### 5. 智能分类测试

#### 5.1 任务分类器 (TaskClassifier)

**测试文件**: `tests/test_task_classifier.py`

**测试用例**:

```python
class TestTaskClassifier:
    def test_evaluate_task(self):
        """测试任务评估"""
        
    def test_dimension_scoring(self):
        """测试维度评分"""
        
    def test_path_recommendation(self):
        """测试路径推荐"""
        
    def test_weight_optimization(self):
        """测试权重优化"""
        
    def test_decision_logging(self):
        """测试决策日志"""
```

**验收标准**:
- ✅ 评分逻辑正确
- ✅ 路径推荐合理
- ✅ 权重优化有效
- ✅ 日志记录完整


### 6. LLM集成测试

#### 6.1 本地LLM (OllamaClient)

**测试文件**: `tests/test_llm_processor.py`

**测试用例**:

```python
class TestOllamaClient:
    def test_check_availability(self):
        """测试服务可用性检查"""
        
    def test_generate_response(self):
        """测试响应生成"""
        
    def test_timeout_handling(self):
        """测试超时处理"""
        
    def test_error_handling(self):
        """测试错误处理"""
        
    def test_prompt_template(self):
        """测试提示词模板"""
```

**验收标准**:
- ✅ 服务检测正确
- ✅ 响应生成成功
- ✅ 超时保护有效
- ✅ 错误处理完善

#### 6.2 桥接系统 (BridgeSystem)

**测试文件**: `tests/test_core_modules.py`

**测试用例**:

```python
class TestBridgeSystem:
    def test_manual_bridge(self):
        """测试手动桥接"""
        
    def test_auto_bridge(self):
        """测试自动桥接"""
        
    def test_mode_switching(self):
        """测试模式切换"""
        
    def test_api_config_management(self):
        """测试API配置管理"""
        
    def test_response_parsing(self):
        """测试响应解析"""
        
    def test_usage_statistics(self):
        """测试使用统计"""
```

**验收标准**:
- ✅ 手动模式正常
- ✅ 自动模式正常
- ✅ 模式切换顺畅
- ✅ 统计准确

### 7. 可视化测试

#### 7.1 图表生成 (VisualizationModule)

**测试文件**: `tests/test_visualization.py`

**测试用例**:

```python
class TestVisualizationModule:
    def test_create_candlestick_chart(self):
        """测试K线图生成"""
        
    def test_create_timeline_chart(self):
        """测试时间线图生成"""
        
    def test_create_radar_chart(self):
        """测试雷达图生成"""
        
    def test_create_waterfall_chart(self):
        """测试瀑布图生成"""
        
    def test_export_chart(self):
        """测试图表导出"""
        
    def test_chart_interactivity(self):
        """测试图表交互性"""
```

**验收标准**:
- ✅ 图表正确生成
- ✅ 数据准确显示
- ✅ 导出功能正常
- ✅ 交互功能有效


### 8. 业务逻辑测试

#### 8.1 监控列表 (WatchlistManager)

**测试文件**: `tests/test_watchlist.py`

**测试用例**:

```python
class TestWatchlistManager:
    def test_add_stock(self):
        """测试添加股票"""
        
    def test_remove_stock(self):
        """测试删除股票"""
        
    def test_list_stocks(self):
        """测试列出股票"""
        
    def test_batch_analysis(self):
        """测试批量分析"""
        
    def test_generate_report(self):
        """测试生成报告"""
        
    def test_persistence(self):
        """测试持久化"""
```

**验收标准**:
- ✅ CRUD操作正常
- ✅ 批量分析有效
- ✅ 报告生成正确
- ✅ 数据持久化

#### 8.2 批量分析器 (BatchAnalyzer)

**测试文件**: `tests/test_batch_analyzer.py`

**测试用例**:

```python
class TestBatchAnalyzer:
    def test_parallel_processing(self):
        """测试并行处理"""
        
    def test_progress_tracking(self):
        """测试进度跟踪"""
        
    def test_error_handling(self):
        """测试错误处理"""
        
    def test_result_aggregation(self):
        """测试结果汇总"""
```

**验收标准**:
- ✅ 并行处理正常
- ✅ 进度准确显示
- ✅ 错误不影响其他任务
- ✅ 结果正确汇总

---

## 集成测试

### 测试范围

集成测试验证模块间的交互和数据流。

### 1. 数据流集成测试

**测试文件**: `tests/integration/test_data_flow.py`

**测试场景**:

```python
class TestDataFlowIntegration:
    def test_data_fetch_to_cache(self):
        """测试数据获取到缓存流程"""
        # DataManager -> ParquetCache
        
    def test_cache_to_features(self):
        """测试缓存到特征提取流程"""
        # ParquetCache -> FeatureEngine
        
    def test_features_to_hmm(self):
        """测试特征到HMM预测流程"""
        # FeatureEngine -> CampaignHMM
        
    def test_hmm_to_experience_db(self):
        """测试HMM到经验库流程"""
        # CampaignHMM -> ExperienceDB
```

**验收标准**:
- ✅ 数据正确传递
- ✅ 格式转换正确
- ✅ 无数据丢失
- ✅ 性能可接受


### 2. 分析流程集成测试

**测试文件**: `tests/integration/test_analysis_flow.py`

**测试场景**:

```python
class TestAnalysisFlowIntegration:
    def test_single_stock_analysis(self):
        """测试单股完整分析流程"""
        # 输入股票代码 -> 输出分析结果
        
    def test_batch_stock_analysis(self):
        """测试批量分析流程"""
        # 输入股票列表 -> 输出批量结果
        
    def test_similar_campaign_search(self):
        """测试相似战役搜索流程"""
        # 当前特征 -> 相似案例
        
    def test_bridge_enhancement_flow(self):
        """测试桥接增强流程"""
        # 低置信度 -> 桥接 -> 增强结果
```

**验收标准**:
- ✅ 完整流程无错误
- ✅ 结果符合预期
- ✅ 性能达标
- ✅ 异常处理正确

### 3. Web界面集成测试

**测试文件**: `tests/integration/test_web_interface.py`

**测试场景**:

```python
class TestWebInterfaceIntegration:
    def test_single_stock_tab(self):
        """测试单股分析标签页"""
        
    def test_watchlist_tab(self):
        """测试监控列表标签页"""
        
    def test_bridge_tab(self):
        """测试桥接增强标签页"""
        
    def test_experience_db_tab(self):
        """测试经验库标签页"""
        
    def test_api_config_tab(self):
        """测试API配置标签页"""
```

**验收标准**:
- ✅ 所有标签页正常工作
- ✅ 事件处理正确
- ✅ 数据显示准确
- ✅ 用户交互流畅

### 4. 数据库集成测试

**测试文件**: `tests/integration/test_database.py`

**测试场景**:

```python
class TestDatabaseIntegration:
    def test_sqlite_operations(self):
        """测试SQLite操作"""
        
    def test_chromadb_operations(self):
        """测试ChromaDB操作"""
        
    def test_parquet_operations(self):
        """测试Parquet操作"""
        
    def test_concurrent_access(self):
        """测试并发访问"""
        
    def test_backup_restore(self):
        """测试备份恢复"""
```

**验收标准**:
- ✅ 所有数据库操作正常
- ✅ 并发访问安全
- ✅ 备份恢复成功
- ✅ 数据一致性

---

## 性能测试

### 测试目标

验证系统性能指标达到设计要求。

### 1. 响应时间测试

**测试文件**: `tests/performance/test_response_time.py`

**测试用例**:

```python
class TestResponseTime:
    def test_single_stock_analysis_time(self):
        """测试单股分析时间"""
        # 目标: <3秒 (250个交易日)
        
    def test_batch_analysis_time(self):
        """测试批量分析时间"""
        # 目标: <10秒 (10只股票)
        
    def test_similar_search_time(self):
        """测试相似度检索时间"""
        # 目标: <500ms (10000个DNA)
        
    def test_feature_extraction_time(self):
        """测试特征提取时间"""
        # 目标: <1秒 (250个交易日)
        
    def test_hmm_prediction_time(self):
        """测试HMM预测时间"""
        # 目标: <2秒 (250个交易日)
```

**验收标准**:
- ✅ 所有操作在目标时间内完成
- ✅ 99%请求满足性能要求
- ✅ 无明显性能退化


### 2. 吞吐量测试

**测试文件**: `tests/performance/test_throughput.py`

**测试用例**:

```python
class TestThroughput:
    def test_concurrent_requests(self):
        """测试并发请求处理"""
        # 目标: 支持4个并发分析
        
    def test_data_fetch_throughput(self):
        """测试数据获取吞吐量"""
        # 目标: >100股票/分钟
        
    def test_feature_calculation_throughput(self):
        """测试特征计算吞吐量"""
        # 目标: >50股票/分钟
```

**验收标准**:
- ✅ 并发处理正常
- ✅ 吞吐量达标
- ✅ 资源利用合理

### 3. 内存使用测试

**测试文件**: `tests/performance/test_memory.py`

**测试用例**:

```python
class TestMemoryUsage:
    def test_single_analysis_memory(self):
        """测试单股分析内存使用"""
        # 目标: <500MB
        
    def test_batch_analysis_memory(self):
        """测试批量分析内存使用"""
        # 目标: <2GB
        
    def test_cache_memory_limit(self):
        """测试缓存内存限制"""
        # 目标: <12GB (触发清理)
        
    def test_memory_leak(self):
        """测试内存泄漏"""
        # 目标: 无内存泄漏
```

**验收标准**:
- ✅ 内存使用在限制内
- ✅ 无内存泄漏
- ✅ 缓存清理有效

### 4. 压力测试

**测试文件**: `tests/performance/test_stress.py`

**测试用例**:

```python
class TestStress:
    def test_continuous_operation(self):
        """测试连续运行"""
        # 运行24小时无崩溃
        
    def test_large_dataset(self):
        """测试大数据集"""
        # 处理1000只股票
        
    def test_high_concurrency(self):
        """测试高并发"""
        # 10个并发用户
```

**验收标准**:
- ✅ 长时间运行稳定
- ✅ 大数据集处理正常
- ✅ 高并发无崩溃

---

## 端到端测试

### 测试范围

端到端测试验证完整的用户场景。

### 1. 用户场景测试

**测试文件**: `tests/e2e/test_user_scenarios.py`

**场景1: 新用户首次使用**

```python
def test_first_time_user():
    """测试新用户首次使用流程"""
    # 1. 启动应用
    # 2. 查看系统状态
    # 3. 输入股票代码
    # 4. 查看分析结果
    # 5. 查看可视化图表
```

**场景2: 添加监控列表**

```python
def test_add_watchlist():
    """测试添加监控列表流程"""
    # 1. 进入监控列表标签页
    # 2. 添加多只股票
    # 3. 执行批量分析
    # 4. 查看汇总报告
    # 5. 导出报告
```

**场景3: 使用桥接增强**

```python
def test_bridge_enhancement():
    """测试桥接增强流程"""
    # 1. 分析股票(低置信度)
    # 2. 进入桥接增强标签页
    # 3. 配置API
    # 4. 执行自动桥接
    # 5. 查看增强结果
```

**场景4: 查询历史案例**

```python
def test_query_history():
    """测试查询历史案例流程"""
    # 1. 进入经验库标签页
    # 2. 搜索相似战役
    # 3. 查看战役详情
    # 4. 对比特征
    # 5. 导出数据
```


### 2. 错误恢复测试

**测试文件**: `tests/e2e/test_error_recovery.py`

**测试场景**:

```python
class TestErrorRecovery:
    def test_network_failure_recovery(self):
        """测试网络故障恢复"""
        # 模拟网络中断 -> 自动切换数据源
        
    def test_api_failure_recovery(self):
        """测试API故障恢复"""
        # API调用失败 -> 切换到手动模式
        
    def test_database_corruption_recovery(self):
        """测试数据库损坏恢复"""
        # 数据库损坏 -> 从备份恢复
        
    def test_cache_invalidation(self):
        """测试缓存失效处理"""
        # 缓存损坏 -> 重新获取数据
```

**验收标准**:
- ✅ 系统自动恢复
- ✅ 用户体验不受影响
- ✅ 数据不丢失
- ✅ 错误提示清晰

### 3. 兼容性测试

**测试文件**: `tests/e2e/test_compatibility.py`

**测试场景**:

```python
class TestCompatibility:
    def test_python_versions(self):
        """测试Python版本兼容性"""
        # Python 3.11, 3.12
        
    def test_operating_systems(self):
        """测试操作系统兼容性"""
        # Windows, macOS, Linux
        
    def test_browser_compatibility(self):
        """测试浏览器兼容性"""
        # Chrome, Firefox, Safari, Edge
        
    def test_docker_deployment(self):
        """测试Docker部署"""
        # 容器化运行
```

**验收标准**:
- ✅ 支持的环境正常运行
- ✅ 功能一致性
- ✅ 性能一致性

---

## 测试数据

### 测试数据集

#### 1. 单元测试数据

**位置**: `tests/fixtures/`

**数据类型**:
- `sample_ohlcv.csv`: 样本OHLCV数据
- `sample_features.npy`: 样本特征向量
- `sample_campaigns.json`: 样本战役数据
- `sample_config.yaml`: 样本配置文件

#### 2. 集成测试数据

**位置**: `tests/data/`

**数据类型**:
- 真实股票历史数据(脱敏)
- 完整的战役周期案例
- 多种市场情况数据

#### 3. 性能测试数据

**位置**: `tests/performance/data/`

**数据规模**:
- 小数据集: 10只股票, 100个交易日
- 中数据集: 100只股票, 250个交易日
- 大数据集: 1000只股票, 500个交易日

### 测试数据生成

```python
# tests/utils/data_generator.py

class TestDataGenerator:
    @staticmethod
    def generate_ohlcv(days: int = 250):
        """生成OHLCV测试数据"""
        
    @staticmethod
    def generate_features(dim: int = 70):
        """生成特征向量"""
        
    @staticmethod
    def generate_campaign():
        """生成战役数据"""
```

### 数据清理

```python
# tests/conftest.py

@pytest.fixture(autouse=True)
def cleanup_test_data():
    """自动清理测试数据"""
    yield
    # 清理测试数据库
    # 清理测试缓存
    # 清理临时文件
```

---

## 测试执行

### 本地执行

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定模块测试
pytest tests/test_core_modules.py -v

# 运行特定测试类
pytest tests/test_core_modules.py::TestFeatureEngine -v

# 运行特定测试用例
pytest tests/test_core_modules.py::TestFeatureEngine::test_calculate_ma -v

# 运行标记的测试
pytest tests/ -m unit -v          # 单元测试
pytest tests/ -m integration -v   # 集成测试
pytest tests/ -m performance -v   # 性能测试
pytest tests/ -m e2e -v           # 端到端测试

# 生成覆盖率报告
pytest tests/ --cov=src --cov-report=html --cov-report=term

# 并行执行测试
pytest tests/ -n 4  # 使用4个进程
```


### CI/CD执行

```yaml
# .github/workflows/test.yml

name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: [3.11, 3.12]
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install -r requirements-dev.txt
    
    - name: Run unit tests
      run: pytest tests/ -m unit -v
    
    - name: Run integration tests
      run: pytest tests/ -m integration -v
    
    - name: Generate coverage report
      run: pytest tests/ --cov=src --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
```

### 测试报告

```bash
# 生成HTML报告
pytest tests/ --html=report.html --self-contained-html

# 生成JUnit XML报告
pytest tests/ --junitxml=junit.xml

# 生成Allure报告
pytest tests/ --alluredir=allure-results
allure serve allure-results
```

---

## 缺陷管理

### 缺陷分类

| 严重级别 | 描述 | 响应时间 |
|---------|------|---------|
| P0 - 致命 | 系统崩溃、数据丢失 | 立即修复 |
| P1 - 严重 | 核心功能不可用 | 24小时内 |
| P2 - 一般 | 功能异常但有替代方案 | 1周内 |
| P3 - 轻微 | UI问题、性能优化 | 下个版本 |

### 缺陷报告模板

```markdown
**缺陷标题**: [模块] 简短描述

**严重级别**: P0/P1/P2/P3

**环境**:
- OS: Windows 11
- Python: 3.11.5
- 版本: v0.8.0

**复现步骤**:
1. ...
2. ...
3. ...

**预期结果**:
应该...

**实际结果**:
实际...

**日志**:
```
粘贴相关日志
```

**截图**:
[附加截图]

**影响范围**:
影响哪些功能

**建议修复**:
可能的修复方案
```

### 缺陷跟踪

使用GitHub Issues跟踪缺陷：

- 标签: `bug`, `P0`, `P1`, `P2`, `P3`
- 里程碑: 关联到版本
- 指派: 分配给负责人
- 状态: Open -> In Progress -> Fixed -> Closed

---

## 测试报告

### 测试总结报告

**报告周期**: 每次发布前

**报告内容**:

1. **测试概览**
   - 测试范围
   - 测试环境
   - 测试时间

2. **测试执行情况**
   - 总测试用例数
   - 通过/失败/跳过数量
   - 测试覆盖率

3. **缺陷统计**
   - 发现缺陷数量
   - 缺陷严重级别分布
   - 已修复/未修复缺陷

4. **性能测试结果**
   - 响应时间统计
   - 吞吐量统计
   - 资源使用情况

5. **风险评估**
   - 已知问题
   - 潜在风险
   - 建议措施

6. **结论**
   - 测试结论
   - 发布建议

### 测试覆盖率报告

**目标覆盖率**:
- 语句覆盖率: >80%
- 分支覆盖率: >70%
- 函数覆盖率: >90%

**报告格式**:
```
Name                                Stmts   Miss  Cover
-------------------------------------------------------
src/config/config_manager.py          150     15    90%
src/data/data_fetcher.py              200     30    85%
src/features/feature_engine.py        500     80    84%
src/engine/campaign_hmm.py            300     40    87%
src/engine/stage_analyzer.py          180     20    89%
-------------------------------------------------------
TOTAL                                2500    300    88%
```


### 性能测试报告

**测试结果示例**:

| 测试项 | 目标 | 实际 | 状态 |
|-------|------|------|------|
| 单股分析时间 | <3s | 2.1s | ✅ 通过 |
| 批量分析时间(10股) | <10s | 8.5s | ✅ 通过 |
| 相似度检索(10k DNA) | <500ms | 320ms | ✅ 通过 |
| 特征提取时间 | <1s | 0.8s | ✅ 通过 |
| HMM预测时间 | <2s | 1.6s | ✅ 通过 |
| 内存使用(单股) | <500MB | 380MB | ✅ 通过 |
| 内存使用(批量) | <2GB | 1.5GB | ✅ 通过 |

---

## 测试最佳实践

### 1. 编写可维护的测试

```python
# 好的测试 ✅
def test_calculate_ma_with_valid_data():
    """测试使用有效数据计算移动平均"""
    # Arrange
    data = pd.Series([1, 2, 3, 4, 5])
    window = 3
    
    # Act
    result = calculate_ma(data, window)
    
    # Assert
    assert len(result) == len(data)
    assert result.iloc[-1] == 4.0  # (3+4+5)/3
    
# 不好的测试 ❌
def test_ma():
    d = pd.Series([1,2,3,4,5])
    r = calculate_ma(d, 3)
    assert r.iloc[-1] == 4.0
```

### 2. 使用Fixtures

```python
@pytest.fixture
def sample_stock_data():
    """提供样本股票数据"""
    return pd.DataFrame({
        'open': [100, 101, 102],
        'high': [105, 106, 107],
        'low': [99, 100, 101],
        'close': [103, 104, 105],
        'volume': [1000000, 1100000, 1200000]
    })

def test_feature_extraction(sample_stock_data):
    """使用fixture的测试"""
    engine = FeatureEngine()
    features = engine.extract_features(sample_stock_data)
    assert features.shape[0] == 70
```

### 3. 参数化测试

```python
@pytest.mark.parametrize("window,expected", [
    (5, 5),
    (10, 10),
    (20, 20),
])
def test_ma_window_sizes(window, expected):
    """测试不同窗口大小"""
    data = pd.Series(range(100))
    result = calculate_ma(data, window)
    assert len(result) == len(data)
```

### 4. Mock外部依赖

```python
from unittest.mock import Mock, patch

def test_fetch_data_with_mock():
    """使用Mock测试数据获取"""
    with patch('src.data.data_fetcher.requests.get') as mock_get:
        mock_get.return_value.json.return_value = {'data': []}
        
        fetcher = DataFetcher()
        result = fetcher.fetch_data('000001')
        
        assert mock_get.called
        assert result is not None
```

### 5. 测试异常情况

```python
def test_invalid_stock_code():
    """测试无效股票代码"""
    analyzer = StageAnalyzer()
    
    with pytest.raises(ValueError, match="Invalid stock code"):
        analyzer.analyze_stock('INVALID')
```

---

## 测试工具

### 必需工具

- **pytest**: 测试框架
- **pytest-cov**: 覆盖率插件
- **pytest-mock**: Mock插件
- **pytest-xdist**: 并行执行插件

### 可选工具

- **pytest-html**: HTML报告
- **pytest-benchmark**: 性能基准测试
- **pytest-timeout**: 超时控制
- **allure-pytest**: Allure报告

### 安装

```bash
pip install pytest pytest-cov pytest-mock pytest-xdist
pip install pytest-html pytest-benchmark pytest-timeout
```

---

## 测试检查清单

### 开发阶段

- [ ] 为新功能编写单元测试
- [ ] 测试覆盖率>80%
- [ ] 所有测试通过
- [ ] 代码审查通过

### 提交前

- [ ] 运行完整测试套件
- [ ] 检查测试覆盖率
- [ ] 修复所有失败测试
- [ ] 更新测试文档

### 发布前

- [ ] 运行所有测试(单元+集成+性能+E2E)
- [ ] 验证性能指标
- [ ] 检查已知问题
- [ ] 生成测试报告
- [ ] 评估发布风险

---

## 附录

### A. 测试标记

```python
# 标记测试类型
@pytest.mark.unit
@pytest.mark.integration
@pytest.mark.performance
@pytest.mark.e2e

# 标记测试优先级
@pytest.mark.critical
@pytest.mark.high
@pytest.mark.medium
@pytest.mark.low

# 标记测试状态
@pytest.mark.skip(reason="Not implemented yet")
@pytest.mark.xfail(reason="Known issue")
@pytest.mark.slow
```

### B. 测试配置

```ini
# pytest.ini

[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*

markers =
    unit: Unit tests
    integration: Integration tests
    performance: Performance tests
    e2e: End-to-end tests
    slow: Slow running tests
    
addopts = 
    -v
    --strict-markers
    --tb=short
    --cov=src
    --cov-report=term-missing
```

### C. 测试数据目录结构

```
tests/
├── __init__.py
├── conftest.py              # 全局fixtures
├── fixtures/                # 测试数据
│   ├── sample_ohlcv.csv
│   ├── sample_features.npy
│   └── sample_campaigns.json
├── unit/                    # 单元测试
│   ├── test_config.py
│   ├── test_data.py
│   └── test_features.py
├── integration/             # 集成测试
│   ├── test_data_flow.py
│   └── test_analysis_flow.py
├── performance/             # 性能测试
│   ├── test_response_time.py
│   └── test_throughput.py
└── e2e/                     # 端到端测试
    ├── test_user_scenarios.py
    └── test_error_recovery.py
```

---

**文档版本**: v1.0  
**最后更新**: 2024-12  
**维护者**: 测试团队

**下一步行动**:
1. 完成所有单元测试编写
2. 实现集成测试框架
3. 建立CI/CD测试流程
4. 定期生成测试报告

