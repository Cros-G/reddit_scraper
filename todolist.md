# Reddit 爬虫项目 - 开发任务列表

## 项目概述
构建一个 Web 应用，用于爬取 Reddit 指定 subreddit 的帖子和评论，实时显示进度，并输出为格式化的 Markdown 文档。

---

## 📋 任务清单

### 阶段 1: 项目基础架构
- [ ] 1.1 创建项目目录结构
- [ ] 1.2 创建 requirements.txt（Python 依赖）
- [ ] 1.3 创建 .gitignore（保护敏感信息）
- [ ] 1.4 创建项目 README.md

### 阶段 2: 后端核心功能
- [ ] 2.1 实现 Reddit API 连接模块（reddit_client.py）
  - 读取 reddit.json 配置
  - 初始化 PRAW 客户端
  - 错误处理和连接测试
- [ ] 2.2 实现爬虫核心逻辑（scraper.py）
  - 支持所有排序方式（hot/new/top/rising/controversial）
  - 支持 top 的时间范围参数
  - 爬取帖子信息（标题、内容、点赞、评论数、链接）
  - 爬取每个帖子的前10条评论（内容、点赞数）
  - 限制最大1000条帖子
- [ ] 2.3 实现 Markdown 导出模块（markdown_exporter.py）
  - 格式化帖子信息
  - 格式化评论信息
  - 保存到本地文件（带时间戳）

### 阶段 3: Flask Web 服务
- [ ] 3.1 创建 Flask 应用主文件（app.py）
  - 配置路由
  - 静态文件服务
- [ ] 3.2 实现爬取 API 接口（POST /api/scrape）
  - 接收参数：subreddit、sort_type、time_filter、limit
  - 参数验证
  - 调用爬虫模块
- [ ] 3.3 实现实时进度推送（SSE）
  - 创建 /api/progress 端点
  - 实时推送爬取进度（当前数量、总数量、状态）

### 阶段 4: 前端界面
- [ ] 4.1 创建 HTML 页面（templates/index.html）
  - Subreddit 输入框
  - 排序方式选择器（下拉菜单）
  - Top 时间范围选择器（条件显示）
  - 爬取数量输入框（默认100，最大1000）
  - 开始爬取按钮
  - 进度显示区域
- [ ] 4.2 创建 CSS 样式（static/style.css）
  - 现代化、简洁的界面设计
  - 响应式布局
- [ ] 4.3 创建 JavaScript 逻辑（static/app.js）
  - 表单提交处理
  - SSE 连接和进度更新
  - 错误处理和用户提示

### 阶段 5: 单元测试
- [ ] 5.1 测试 Reddit API 连接（test_reddit_client.py）
- [ ] 5.2 测试爬虫核心逻辑（test_scraper.py）
  - Mock PRAW 响应
  - 测试各种排序方式
  - 测试边界条件（空 subreddit、无评论等）
- [ ] 5.3 测试 Markdown 导出（test_markdown_exporter.py）
- [ ] 5.4 测试 Flask API 接口（test_app.py）
  - 测试参数验证
  - 测试错误处理

### 阶段 6: 集成测试与优化
- [ ] 6.1 端到端测试（实际爬取小量数据）
- [ ] 6.2 性能优化和错误处理完善
- [ ] 6.3 代码审查和重构
- [ ] 6.4 文档完善

---

## 🎯 关键技术点

### 技术栈
- **后端**: Python 3.8+, Flask, PRAW
- **前端**: HTML5, CSS3, Vanilla JavaScript
- **实时通信**: Server-Sent Events (SSE)
- **测试**: pytest, unittest.mock

### 关键注意事项
1. **API 限流**: Reddit API 有速率限制，需要合理控制请求频率
2. **异常处理**: Subreddit 不存在、网络错误、认证失败等
3. **线程安全**: 爬取任务在后台线程执行，避免阻塞主线程
4. **内存管理**: 大量数据爬取时注意内存占用
5. **敏感信息**: reddit.json 不应提交到版本控制

### 潜在的坑
1. PRAW 的 `subreddit.top()` 需要显式传入 `time_filter` 参数
2. Reddit API 最多返回1000条历史记录（PRAW 的限制）
3. 评论可能是 `MoreComments` 对象，需要特殊处理
4. SSE 连接在某些浏览器可能有兼容性问题
5. 中文内容需要正确处理 UTF-8 编码

---

## 📁 预期目录结构
```
reddit/
├── app.py                  # Flask 主应用
├── reddit_client.py        # Reddit API 客户端
├── scraper.py             # 爬虫核心逻辑
├── markdown_exporter.py   # Markdown 导出
├── requirements.txt       # Python 依赖
├── reddit.json           # API 凭证（已存在）
├── .gitignore            # Git 忽略文件
├── README.md             # 项目说明
├── todolist.md           # 本文件
├── static/
│   ├── style.css         # 样式文件
│   └── app.js            # 前端逻辑
├── templates/
│   └── index.html        # 主页面
├── tests/
│   ├── test_reddit_client.py
│   ├── test_scraper.py
│   ├── test_markdown_exporter.py
│   └── test_app.py
└── output/               # Markdown 输出目录
```

---

## 🚀 开发流程
1. 每个任务开始前，说明：为什么做、注意点、潜在的坑
2. 实现功能代码
3. 编写对应的单元测试
4. 运行测试确保通过
5. 更新此 todolist（标记完成）
6. 进入下一个任务

---

## 🎉 项目完成总结

### 已完成的优化
1. ✅ 添加完善的日志记录系统（logging 模块）
2. ✅ 改进错误处理和异常捕获
3. ✅ 创建便捷启动脚本（start.py）
4. ✅ 更新 README 文档，添加详细说明
5. ✅ 端到端测试通过（实际爬取验证）
6. ✅ 50 个单元测试全部通过
7. ✅ 代码符合 Linus 风格：简洁、直接、实用

### 项目亮点
- 🎯 完整的测试覆盖（单元测试 + 集成测试）
- 🚀 实时进度显示（SSE 技术）
- 🎨 现代化 UI 设计
- 📝 详细的错误提示和日志
- 🔒 敏感信息保护（.gitignore）
- 📖 完善的文档

### 技术栈
- **后端**: Python 3.8+, Flask, PRAW
- **前端**: HTML5, CSS3, JavaScript (Vanilla)
- **测试**: pytest (50 个测试用例)
- **日志**: Python logging 模块

---

*最后更新时间: 2025-10-18*
*项目状态: ✅ 已完成*

