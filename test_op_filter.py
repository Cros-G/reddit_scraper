#!/usr/bin/env python3
"""测试 OP 评论过滤功能的脚本"""

import logging
from reddit_client import get_reddit
from scraper import scrape_reddit

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_with_op_filter():
    """测试启用 OP 评论过滤"""
    print("=" * 60)
    print("测试：只保留帖子作者有回复的帖子")
    print("=" * 60)
    
    reddit = get_reddit()
    
    # 爬取时只保留有 OP 评论的帖子
    posts = scrape_reddit(
        reddit=reddit,
        subreddit_name='namenerds',
        sort_by='top',
        time_filter='all',
        limit=10,
        require_op_comment=True  # 启用过滤：只保留 OP 有回复的帖子
    )
    
    print(f"\n✅ 爬取完成！")
    print(f"总共找到 {len(posts)} 个帖子（所有帖子作者都有回复）\n")
    
    # 显示结果
    for idx, post in enumerate(posts, 1):
        # 统计 OP 评论数量
        op_comments = [c for c in post['comments'] if c.get('is_submitter', False)]
        
        print(f"{idx}. {post['title'][:60]}...")
        print(f"   作者: u/{post['author']}")
        print(f"   评论总数: {len(post['comments'])} (其中 {len(op_comments)} 条来自 OP)")
        print()

def test_without_op_filter():
    """测试不启用 OP 评论过滤（默认行为）"""
    print("=" * 60)
    print("测试：正常爬取（不过滤）")
    print("=" * 60)
    
    reddit = get_reddit()
    
    # 正常爬取（不过滤）
    posts = scrape_reddit(
        reddit=reddit,
        subreddit_name='namenerds',
        sort_by='top',
        time_filter='all',
        limit=10,
        require_op_comment=False  # 不过滤
    )
    
    print(f"\n✅ 爬取完成！")
    print(f"总共找到 {len(posts)} 个帖子\n")
    
    # 显示结果并统计有多少帖子有 OP 评论
    posts_with_op = 0
    for idx, post in enumerate(posts, 1):
        op_comments = [c for c in post['comments'] if c.get('is_submitter', False)]
        has_op = len(op_comments) > 0
        
        if has_op:
            posts_with_op += 1
        
        print(f"{idx}. {post['title'][:60]}...")
        print(f"   作者: u/{post['author']}")
        print(f"   OP有回复: {'✅ 是' if has_op else '❌ 否'}")
        print()
    
    print(f"📊 统计: {posts_with_op}/{len(posts)} 个帖子有 OP 评论")

if __name__ == '__main__':
    import sys
    
    print("\n🔍 Reddit OP 评论过滤功能测试\n")
    
    if len(sys.argv) > 1 and sys.argv[1] == '--filter':
        # 测试过滤功能
        test_with_op_filter()
    else:
        # 默认：测试不过滤
        test_without_op_filter()
        print("\n" + "=" * 60)
        print("💡 提示: 运行 'python test_op_filter.py --filter' 测试过滤功能")
        print("=" * 60)

