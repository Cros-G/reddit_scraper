# Reddit Scraper

简单的 Reddit 爬虫工具，支持按多种条件筛选帖子并导出为 Markdown。

## 功能

- 爬取指定 subreddit 的帖子
- 支持多种排序方式：hot, new, top, rising, controversial
- 实时显示爬取进度
- 自动爬取每个帖子的前 10 条评论
- **🆕 递归爬取楼中楼评论（最多 3 层深度）**
- **🆕 标识帖子作者的评论（OP评论）- 包括楼中楼中的 OP 回复**
- **🆕 过滤功能：只保留帖子作者有回复的帖子（检查整个评论树）**
- 导出为格式化的 Markdown 文档，评论层级清晰可见

## 快速开始

### 方式一：使用启动脚本（推荐）

```bash
python start.py
```

启动脚本会自动检查：
- reddit.json 是否存在
- 依赖是否安装
- Reddit API 连接是否正常

### 方式二：手动启动

#### 1. 安装依赖

```bash
pip install -r requirements.txt
```

#### 2. 配置 Reddit API

创建 `reddit.json` 文件（已有则跳过）：

```json
{
    "client_id": "your_client_id",
    "client_secret": "your_client_secret",
    "user_agent": "reddit_bot"
}
```

**如何获取 API 凭证？**

1. 访问 https://www.reddit.com/prefs/apps
2. 点击 "create another app"
3. 选择 "script" 类型
4. 填写名称和 redirect uri（随便填，比如 http://localhost:8080）
5. 获取 client_id（应用名称下方的字符串）和 client_secret

#### 3. 运行测试（可选）

```bash
# 运行单元测试
pytest tests/

# 运行端到端测试
python test_e2e.py
```

#### 4. 启动应用

```bash
python app.py
```

访问 http://localhost:5000

## 使用说明

### Web 界面使用

1. 输入 subreddit 名称（不含 r/）
2. 选择排序方式
3. 如果选择 "top"，还需选择时间范围
4. 设置爬取数量（1-1000）
5. **（可选）勾选"只保留帖子作者有回复的帖子"**
   - 启用后，只会收录那些帖子作者在评论区有回复的帖子
   - 导出的 Markdown 中，帖子作者的评论会标注 **[OP]** 标记
6. 点击 "开始爬取"
7. 等待完成，Markdown 文件会保存在 `output/` 目录

### 命令行测试

测试 OP 评论过滤功能：

```bash
# 正常爬取（显示哪些帖子有 OP 评论）
python test_op_filter.py

# 只爬取有 OP 评论的帖子
python test_op_filter.py --filter
```

## 项目结构

```
reddit/
├── app.py                  # Flask 主应用
├── reddit_client.py        # Reddit API 客户端
├── scraper.py             # 爬虫核心逻辑
├── markdown_exporter.py   # Markdown 导出
├── requirements.txt       # Python 依赖
├── reddit.json           # API 凭证（需自己创建）
├── static/               # 静态文件
├── templates/            # HTML 模板
├── tests/                # 单元测试
└── output/               # Markdown 输出目录
```

## 测试

```bash
pytest tests/
```

## 限制

- Reddit API 最多返回 1000 条历史记录
- 有速率限制，过快请求可能被限流
- 需要有效的 Reddit API 凭证

## License

MIT

