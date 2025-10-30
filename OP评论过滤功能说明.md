# OP 评论过滤功能说明

## 功能概述

新增功能允许在爬取 Reddit 帖子时，**只保留那些帖子作者（Original Poster，简称 OP）在评论区有回复的帖子**。这对于寻找帖子作者积极参与讨论的内容非常有用。

## 使用场景

### 为什么需要这个功能？

1. **找到活跃的讨论**: 帖子作者在评论区回复，通常意味着这是一个活跃的讨论
2. **获取更多信息**: 作者的回复往往包含额外的背景信息或更新
3. **提高内容质量**: 作者参与回复的帖子通常质量更高
4. **节省时间**: 过滤掉作者没有参与的帖子，减少需要阅读的内容

### 典型应用

- 研究某个社区中作者与读者的互动模式
- 收集包含作者额外信息的帖子
- 分析作者在评论区的回复内容
- 找到更有价值的讨论话题

## 技术实现

### Reddit API 支持

Reddit 官方 API 提供了 `is_submitter` 属性来标识评论是否来自帖子作者：

```python
# PRAW (Python Reddit API Wrapper) 中的使用
for comment in submission.comments.list():
    if comment.is_submitter:  # True 表示这条评论来自帖子作者
        print(f"OP 说: {comment.body}")
```

### 实现细节

#### 1. 数据采集层 (`scraper.py`)

在爬取评论时记录 `is_submitter` 属性：

```python
comments.append({
    'author': str(comment.author),
    'body': comment.body,
    'score': comment.score,
    'created_utc': comment.created_utc,
    'is_submitter': comment.is_submitter  # 标识是否为帖子作者
})
```

#### 2. 过滤逻辑

当 `require_op_comment=True` 时：

```python
# 检查是否有 OP 评论
has_op_comment = False
for comment in submission.comments.list()[:10]:
    if comment.is_submitter:
        has_op_comment = True
        break

# 如果没有 OP 评论，跳过该帖子
if require_op_comment and not has_op_comment:
    return None  # 不收录此帖子
```

#### 3. 展示层 (`markdown_exporter.py`)

在导出的 Markdown 中，帖子作者的评论会自动标注 **[OP]** 标记：

```markdown
### 评论 1
**作者**: u/username **[OP]** | **点赞数**: 123 | **时间**: 2025-10-30 21:19:25
```

## 使用方法

### 方法 1: Web 界面

1. 启动 Web 应用：`python app.py`
2. 在表单中勾选"只保留帖子作者有回复的帖子"
3. 点击"开始爬取"

### 方法 2: Python 代码

```python
from reddit_client import get_reddit
from scraper import scrape_reddit

reddit = get_reddit()

# 启用 OP 评论过滤
posts = scrape_reddit(
    reddit=reddit,
    subreddit_name='AskReddit',
    sort_by='top',
    time_filter='week',
    limit=100,
    require_op_comment=True  # 只保留有 OP 评论的帖子
)

print(f"找到 {len(posts)} 个帖子（作者都有回复）")

# 统计 OP 评论数量
for post in posts:
    op_comments = [c for c in post['comments'] if c['is_submitter']]
    print(f"- {post['title']}: {len(op_comments)} 条 OP 评论")
```

### 方法 3: 测试脚本

```bash
# 正常爬取，显示统计信息
python test_op_filter.py

# 只爬取有 OP 评论的帖子
python test_op_filter.py --filter
```

## API 参数说明

### `require_op_comment` (bool)

- **默认值**: `False`
- **说明**: 是否只保留帖子作者有回复的帖子
- **使用位置**:
  - `scraper.scrape_subreddit(require_op_comment=True)`
  - `scraper.scrape_reddit(require_op_comment=True)`
  - Web API: `POST /api/scrape` 的 `require_op_comment` 字段

### `is_submitter` (bool)

- **数据位置**: 每条评论数据中
- **说明**: 标识该评论是否来自帖子作者
- **使用示例**:
  ```python
  for comment in post['comments']:
      if comment['is_submitter']:
          print(f"这是 OP 的评论: {comment['body']}")
  ```

## 实际效果对比

### 不启用过滤（默认）

```
爬取 r/namenerds top 10 帖子
结果: 10 个帖子
- 其中 6 个帖子有 OP 评论
- 其中 4 个帖子没有 OP 评论
```

### 启用过滤

```
爬取 r/namenerds top 10 帖子 (require_op_comment=True)
结果: 6 个帖子（全部有 OP 评论）
- 跳过了 4 个没有 OP 评论的帖子
```

## 性能考虑

### 爬取效率

- **不影响 API 调用次数**: 过滤发生在本地，不增加额外的 API 请求
- **可能需要更多时间**: 如果大部分帖子都没有 OP 评论，需要扫描更多帖子才能达到目标数量

### 建议

1. 如果启用了过滤，建议适当增加 `limit` 参数
2. 某些 subreddit 中 OP 回复较少，过滤后可能得到的帖子数量较少
3. 可以先不启用过滤，查看统计信息，再决定是否需要过滤

## 常见问题

### Q: 过滤时会爬取多少个帖子？

A: 爬取器会按顺序检查帖子，直到达到 `limit` 指定的数量。如果启用了过滤，实际收录的帖子可能少于 `limit`（因为有些帖子被过滤掉了）。

### Q: 如何知道某个 subreddit 的 OP 回复率？

A: 运行 `python test_op_filter.py` 可以看到统计信息。

### Q: 为什么有些帖子显示"暂无评论"？

A: 可能是：
- 帖子确实没有评论
- 所有评论都被删除了
- 评论作者账号被删除

### Q: OP 评论会排在前面吗？

A: 不一定。评论顺序取决于 Reddit 的排序算法（通常是按点赞数排序）。

### Q: 可以只导出 OP 的评论吗？

A: 当前版本导出所有评论，但会用 **[OP]** 标记作者的评论。如需只导出 OP 评论，可以修改 `markdown_exporter.py`。

## 未来增强

可能的功能扩展：

1. **统计 OP 回复率**: 在结果中显示 OP 回复了多少条评论
2. **OP 评论排序**: 优先显示 OP 的评论
3. **最小 OP 评论数**: `require_op_comment=3` 表示至少需要 3 条 OP 评论
4. **时间范围过滤**: 只统计特定时间内的 OP 评论

## 技术支持

如有问题或建议，请提交 Issue 或 Pull Request。

---

**更新日期**: 2025-10-30  
**版本**: v2.0

