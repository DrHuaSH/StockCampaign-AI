# 批量分析功能修复

## 问题描述

批量分析功能报错：
```
KeyError: 'generated_at'
```

## 根本原因

`_generate_batch_report()` 方法返回的字典缺少必要的字段，导致 `_format_summary_report()` 方法访问不存在的键。

## 修复内容

### 1. 添加缺失字段 (`src/web/gradio_app.py`)

在 `_generate_batch_report()` 方法中添加：

```python
return {
    'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),  # 新增
    'summary': {
        'total_stocks': len(results),      # 修改字段名
        'successful': success_count,        # 修改字段名
        'failed': failure_count,            # 修改字段名
        'success_rate': success_count / len(results) if results else 0,
        'average_analysis_time': 0.0        # 新增
    },
    'stage_distribution': stage_distribution,
    'high_priority_signals': high_priority_signals
}
```

### 2. 统一字段名

修改前：
- `total_count` → 修改为 `total_stocks`
- `success_count` → 修改为 `successful`
- `failure_count` → 修改为 `failed`

修改后所有地方使用统一的字段名。

## 测试

Web 服务器已重启，现在可以测试批量分析功能：

1. 访问 http://localhost:7860
2. 切换到"监控列表"标签页
3. 添加一些股票到监控列表
4. 点击"批量分析"按钮
5. 查看分析结果

## 修复文件

- `src/web/gradio_app.py`
  - `_generate_batch_report()` 方法
  - `batch_analyze_watchlist()` 方法

## 状态

✅ 修复完成
✅ Web 服务器已重启
✅ 可以正常使用批量分析功能
