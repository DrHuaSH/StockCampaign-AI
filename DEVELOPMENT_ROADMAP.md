# 后续开发计划书

## 📋 项目概况

**当前版本**: v0.8.0 (MVP)  
**完成度**: 75% (18/24 任务)  
**状态**: 核心功能完成，可投入使用

---

## 🎯 开发路线图

### 阶段1: 完善测试和文档 (1-2周)

**优先级**: 🔴 高  
**目标**: 提升代码质量和可维护性

#### 任务清单

##### 1.1 补充单元测试 (3-5天)

**文件位置**: `tests/`

**需要测试的模块**:

1. **TaskClassifier测试** (`tests/test_task_classifier.py`)
   ```python
   # 测试内容
   - 5维度评分逻辑
   - 路径推荐准确性
   - 权重自适应优化
   - 决策日志记录
   ```
   **预计时间**: 0.5天

2. **LocalLLMProcessor测试** (`tests/test_llm_processor.py`)
   ```python
   # 测试内容
   - Ollama连接测试
   - 文本生成质量
   - 超时处理
   - 备用响应机制
   ```
   **预计时间**: 0.5天

3. **VisualizationModule测试** (`tests/test_visualization.py`)
   ```python
   # 测试内容
   - K线图生成
   - 战役时间线图
   - 特征雷达图
   - 图表导出功能
   ```
   **预计时间**: 1天

4. **WatchlistManager测试** (`tests/test_watchlist.py`)
   ```python
   # 测试内容
   - 添加/删除/更新股票
   - 监控列表查询
   - 搜索功能
   - 统计信息
   ```
   **预计时间**: 0.5天

5. **BatchAnalyzer测试** (`tests/test_batch_analyzer.py`)
   ```python
   # 测试内容
   - 并行批量分析
   - 进度跟踪
   - 汇总报告生成
   - 报告导出
   ```
   **预计时间**: 0.5天

6. **BackupManager测试** (`tests/test_backup.py`)
   ```python
   # 测试内容
   - 数据库备份
   - 备份恢复
   - 自动清理
   - 数据清理
   ```
   **预计时间**: 0.5天

7. **CacheManager测试** (`tests/test_cache.py`)
   ```python
   # 测试内容
   - LRU缓存策略
   - 内存管理
   - 缓存统计
   - 自动驱逐
   ```
   **预计时间**: 0.5天

**执行步骤**:
```bash
# 1. 创建测试文件
touch tests/test_task_classifier.py
touch tests/test_llm_processor.py
touch tests/test_visualization.py
touch tests/test_watchlist.py
touch tests/test_batch_analyzer.py
touch tests/test_backup.py
touch tests/test_cache.py

# 2. 编写测试用例（参考现有测试文件格式）

# 3. 运行测试
python -m pytest tests/ -v

# 4. 生成覆盖率报告
pip install pytest-cov
pytest --cov=src tests/ --cov-report=html
```

##### 1.2 添加集成测试 (2-3天)

**文件**: `tests/test_integration.py`

**测试场景**:

1. **端到端分析流程**
   ```python
   def test_end_to_end_analysis():
       """测试完整的股票分析流程"""
       # 1. 数据获取
       # 2. 特征提取
       # 3. HMM预测
       # 4. 阶段判断
       # 5. 相似案例匹配
       # 6. 投资建议生成
       # 7. 可视化图表
   ```

2. **批量分析流程**
   ```python
   def test_batch_analysis_workflow():
       """测试监控列表批量分析"""
       # 1. 创建监控列表
       # 2. 添加多只股票
       # 3. 批量分析
       # 4. 生成报告
       # 5. 导出报告
   ```

3. **数据持久化流程**
   ```python
   def test_data_persistence():
       """测试数据备份和恢复"""
       # 1. 创建测试数据
       # 2. 备份数据库
       # 3. 清空数据
       # 4. 恢复备份
       # 5. 验证数据完整性
   ```

**预计时间**: 2-3天

##### 1.3 完善用户文档 (2-3天)

**需要创建的文档**:

1. **FAQ.md** - 常见问题解答
   ```markdown
   # 内容大纲
   - 安装问题
   - 配置问题
   - 数据获取问题
   - 性能问题
   - 错误排查
   ```
   **预计时间**: 1天

2. **TROUBLESHOOTING.md** - 故障排查指南
   ```markdown
   # 内容大纲
   - 常见错误及解决方案
   - 日志分析方法
   - 性能调优建议
   - 数据库问题排查
   - 网络问题排查
   ```
   **预计时间**: 1天

3. **CONTRIBUTING.md** - 贡献指南
   ```markdown
   # 内容大纲
   - 开发环境搭建
   - 代码规范
   - 提交规范
   - Pull Request流程
   - 测试要求
   ```
   **预计时间**: 0.5天

4. **API_REFERENCE.md** - API参考文档
   ```markdown
   # 内容大纲
   - 核心类和方法
   - 参数说明
   - 返回值说明
   - 使用示例
   ```
   **预计时间**: 0.5天

**执行步骤**:
```bash
# 创建文档文件
touch FAQ.md
touch TROUBLESHOOTING.md
touch CONTRIBUTING.md
touch API_REFERENCE.md

# 编写文档内容（参考现有文档风格）
```

---

### 阶段2: Web界面增强 (1-2周)

**优先级**: 🟡 中  
**目标**: 完善Web界面功能

#### 任务清单

##### 2.1 实现日志查看器 (1-2天)

**文件**: `src/web/gradio_app.py`

**功能需求**:
- 显示最近100条日志
- 日志级别过滤（INFO/WARNING/ERROR）
- 日志搜索功能
- 实时日志刷新

**实现步骤**:

1. **创建日志读取函数**
   ```python
   def read_logs(level='ALL', limit=100, search=''):
       """读取日志文件"""
       log_file = 'logs/app.log'
       # 读取日志
       # 过滤级别
       # 搜索关键词
       # 返回最近N条
   ```

2. **添加日志查看器标签页**
   ```python
   with gr.Tab("📄 日志查看器"):
       with gr.Row():
           level_filter = gr.Dropdown(
               choices=['ALL', 'INFO', 'WARNING', 'ERROR'],
               value='ALL',
               label="日志级别"
           )
           search_input = gr.Textbox(
               label="搜索",
               placeholder="输入关键词搜索"
           )
           refresh_btn = gr.Button("🔄 刷新")
       
       log_display = gr.Textbox(
           label="日志内容",
           lines=20,
           max_lines=50
       )
   ```

3. **绑定事件**
   ```python
   refresh_btn.click(
       fn=read_logs,
       inputs=[level_filter, search_input],
       outputs=[log_display]
   )
   ```

**预计时间**: 1-2天

##### 2.2 实现经验库管理标签页 (2-3天)

**文件**: `src/web/gradio_app.py`

**功能需求**:
- 显示Campaign DNA统计信息
- 相似战役搜索
- 战役详情展示
- 战役数据导出

**实现步骤**:

1. **创建统计信息函数**
   ```python
   def get_experience_stats():
       """获取经验库统计信息"""
       # 总DNA数量
       # 板块分布
       # 平均收益率
       # 时间分布
   ```

2. **创建搜索函数**
   ```python
   def search_campaigns(stock_code='', sector='', min_return=0):
       """搜索相似战役"""
       # 按条件搜索
       # 返回结果列表
   ```

3. **添加标签页**
   ```python
   with gr.Tab("📚 经验库管理"):
       # 统计信息展示
       # 搜索界面
       # 结果展示
       # 导出功能
   ```

**预计时间**: 2-3天

##### 2.3 实现性能优化 (2-3天)

**文件**: `src/web/gradio_app.py`

**优化内容**:

1. **异步任务处理**
   ```python
   import asyncio
   
   async def analyze_stock_async(stock_code):
       """异步分析股票"""
       # 使用异步避免界面阻塞
   ```

2. **进度条优化**
   ```python
   def analyze_with_progress(stock_code, progress=gr.Progress()):
       """带详细进度的分析"""
       progress(0.1, desc="获取数据...")
       progress(0.3, desc="提取特征...")
       progress(0.6, desc="分析阶段...")
       progress(0.9, desc="生成报告...")
   ```

3. **图表懒加载**
   ```python
   # 只在用户点击时加载图表
   def load_chart_on_demand(stock_code):
       """按需加载图表"""
   ```

**预计时间**: 2-3天

---

### 阶段3: 预测跟踪系统 (2-3周)

**优先级**: 🟢 低  
**目标**: 实现预测验证和反馈循环

#### 任务清单

##### 3.1 实现PredictionTracker (3-5天)

**文件**: `src/engine/prediction_tracker.py`

**类结构**:
```python
class PredictionTracker:
    """预测跟踪器"""
    
    def __init__(self, db_manager):
        """初始化"""
        
    def create_prediction(self, stock_code, predicted_stage, 
                         confidence, features):
        """创建预测记录"""
        
    def verify_predictions(self):
        """验证20天后的预测"""
        
    def calculate_accuracy(self, period='all'):
        """计算准确率"""
        
    def get_statistics(self):
        """获取统计信息"""
        
    def generate_quality_report(self):
        """生成质量报告"""
```

**数据库表结构**:
```sql
CREATE TABLE predictions (
    id INTEGER PRIMARY KEY,
    stock_code TEXT,
    stock_name TEXT,
    prediction_date DATE,
    predicted_stage TEXT,
    confidence REAL,
    features BLOB,
    actual_stage TEXT,
    is_correct INTEGER,
    return_5d REAL,
    return_10d REAL,
    return_20d REAL,
    verified_date DATE,
    user_feedback TEXT
);
```

**实现步骤**:
1. 创建数据库表
2. 实现预测记录功能
3. 实现自动验证功能
4. 实现统计分析功能
5. 实现报告生成功能

**预计时间**: 3-5天

##### 3.2 集成到Web界面 (2-3天)

**添加预测跟踪标签页**:
```python
with gr.Tab("📊 预测跟踪"):
    # 预测统计信息
    # 准确率图表
    # 预测历史列表
    # 用户反馈界面
```

**预计时间**: 2-3天

##### 3.3 实现定时验证任务 (1-2天)

**文件**: `src/utils/scheduler.py`

**功能**:
- 每日自动验证到期的预测
- 生成月度质量报告
- 低准确率警告

**预计时间**: 1-2天

---

### 阶段4: 参数优化系统 (2-3周)

**优先级**: 🟢 低  
**目标**: 实现模型自我进化

#### 任务清单

##### 4.1 实现ParameterOptimizer (5-7天)

**文件**: `src/engine/parameter_optimizer.py`

**类结构**:
```python
class ParameterOptimizer:
    """参数优化器"""
    
    def __init__(self):
        """初始化"""
        
    def optimize_hmm_parameters(self, training_data):
        """优化HMM参数"""
        # 使用optuna贝叶斯优化
        
    def optimize_classifier_weights(self, feedback_data):
        """优化分类器权重"""
        
    def optimize_feature_weights(self, importance_data):
        """优化特征权重"""
        
    def validate_parameters(self, test_data):
        """验证新参数"""
        
    def apply_or_rollback(self, performance_gain):
        """应用或回滚参数"""
```

**实现步骤**:
1. 安装optuna库
2. 实现HMM参数优化
3. 实现权重优化
4. 实现参数验证
5. 实现版本管理

**预计时间**: 5-7天

##### 4.2 实现优化调度器 (2-3天)

**文件**: `src/utils/optimization_scheduler.py`

**功能**:
- 定期自动优化（每周）
- 手动触发优化
- 后台异步执行
- 进度显示

**预计时间**: 2-3天

##### 4.3 集成到Web界面 (2-3天)

**添加参数优化标签页**:
```python
with gr.Tab("⚙️ 参数优化"):
    # 当前模型版本
    # 优化历史
    # 手动触发优化
    # 优化进度
```

**预计时间**: 2-3天

---

### 阶段5: 桥接系统（可选）(3-4周)

**优先级**: 🔵 可选  
**目标**: 实现云端LLM桥接

**说明**: 由于系统已有完整的本地LLM支持，此功能为可选增强。如果本地LLM效果满意，可以跳过此阶段。

#### 任务清单

##### 5.1 实现BridgeSystem (5-7天)

**文件**: `src/bridge/bridge_system.py`

**功能**:
- 桥接模式管理
- 手动桥接模式
- API配置管理
- 自动桥接模式
- API使用统计

**预计时间**: 5-7天

##### 5.2 实现响应解析器 (3-5天)

**文件**: `src/bridge/response_parser.py`

**功能**:
- 多格式解析（JSON、Markdown、列表）
- AI来源检测
- 数据验证

**预计时间**: 3-5天

##### 5.3 集成到Web界面 (3-5天)

**添加桥接相关标签页**:
- 桥接增强标签页
- API配置标签页

**预计时间**: 3-5天

---

## 📅 时间线规划

### 短期目标 (1个月内)

**第1-2周**: 阶段1 - 完善测试和文档
- ✅ 补充单元测试
- ✅ 添加集成测试
- ✅ 完善用户文档

**第3-4周**: 阶段2 - Web界面增强
- ✅ 实现日志查看器
- ✅ 实现经验库管理
- ✅ 性能优化

### 中期目标 (2-3个月内)

**第5-7周**: 阶段3 - 预测跟踪系统
- ✅ 实现PredictionTracker
- ✅ 集成到Web界面
- ✅ 定时验证任务

**第8-10周**: 阶段4 - 参数优化系统
- ✅ 实现ParameterOptimizer
- ✅ 优化调度器
- ✅ 集成到Web界面

### 长期目标 (3-6个月内)

**第11-14周**: 阶段5 - 桥接系统（可选）
- ⚠️ 根据需求决定是否实现

---

## 🎯 优先级建议

### 必须完成（高优先级）
1. ✅ 补充单元测试
2. ✅ 添加集成测试
3. ✅ 完善用户文档
4. ✅ 实现日志查看器

### 建议完成（中优先级）
1. ✅ 实现经验库管理
2. ✅ Web界面性能优化
3. ✅ 预测跟踪系统

### 可选完成（低优先级）
1. ⚠️ 参数优化系统
2. ⚠️ 桥接系统

---

## 📝 开发规范

### 代码规范
- 遵循PEP 8
- 添加类型注解
- 编写文档字符串
- 添加单元测试

### 提交规范
```
类型(范围): 简短描述

详细描述

类型:
- feat: 新功能
- fix: 修复bug
- docs: 文档更新
- test: 测试相关
- refactor: 重构
- perf: 性能优化
```

### 测试规范
- 每个新功能必须有测试
- 测试覆盖率 > 80%
- 所有测试必须通过

---

## 🔧 开发环境

### 必需工具
```bash
# Python 3.11+
python --version

# 虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 安装开发依赖
pip install pytest pytest-cov black flake8
```

### 推荐工具
- IDE: VS Code / PyCharm
- 版本控制: Git
- 代码格式化: Black
- 代码检查: Flake8
- 测试: Pytest

---

## 📊 进度跟踪

### 使用方式

1. **查看当前进度**
   ```bash
   # 查看tasks.md中的任务状态
   cat .kiro/specs/stock-campaign-analyzer/tasks.md
   ```

2. **更新任务状态**
   - 开始任务: `[ ]` → `[-]`
   - 完成任务: `[-]` → `[x]`

3. **记录问题**
   - 在GitHub Issues中创建问题
   - 标记优先级和类型

---

## 💡 开发建议

### 1. 从简单开始
- 先完成测试和文档
- 再实现新功能
- 最后优化性能

### 2. 增量开发
- 每次只实现一个功能
- 及时测试和提交
- 保持代码可运行

### 3. 注重质量
- 编写清晰的代码
- 添加充分的注释
- 保持测试覆盖

### 4. 用户反馈
- 收集用户意见
- 优先修复bug
- 根据需求调整优先级

---

## 📞 获取帮助

### 文档资源
- README.md - 项目介绍
- TESTING.md - 测试指南
- DOCKER_DEPLOYMENT.md - 部署指南
- IMPLEMENTATION_STATUS.md - 实现状态

### 社区支持
- GitHub Issues - 问题反馈
- GitHub Discussions - 讨论交流

---

## 🎉 总结

这份开发计划书提供了清晰的路线图，您可以：

1. **按阶段推进**: 从测试文档开始，逐步完善功能
2. **灵活调整**: 根据实际需求调整优先级
3. **持续改进**: 收集反馈，不断优化系统

**建议的起点**: 从阶段1开始，完善测试和文档，这将为后续开发打下坚实基础。

祝开发顺利！🚀
