"""Markdown exporter for Reddit posts."""

import os
from datetime import datetime
from typing import List, Dict


class MarkdownExporter:
    """Export Reddit posts to Markdown format."""
    
    def __init__(self, output_dir: str = "output"):
        """
        Initialize exporter.
        
        Args:
            output_dir: Directory to save Markdown files
        """
        self.output_dir = output_dir
        
        # Create output directory if not exists
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def export(
        self,
        posts: List[Dict],
        subreddit_name: str,
        sort_by: str,
        time_filter: str = None
    ) -> str:
        """
        Export posts to Markdown file.
        
        Args:
            posts: List of post dictionaries
            subreddit_name: Name of the subreddit
            sort_by: Sort method used
            time_filter: Time filter used (for top/controversial)
            
        Returns:
            Path to the saved Markdown file
        """
        if not posts:
            raise ValueError("No posts to export")
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{subreddit_name}_{sort_by}_{timestamp}.md"
        filepath = os.path.join(self.output_dir, filename)
        
        # Generate Markdown content
        content = self._generate_markdown(posts, subreddit_name, sort_by, time_filter)
        
        # Write to file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath
    
    def _generate_markdown(
        self,
        posts: List[Dict],
        subreddit_name: str,
        sort_by: str,
        time_filter: str = None
    ) -> str:
        """
        Generate Markdown content.
        
        Args:
            posts: List of post dictionaries
            subreddit_name: Subreddit name
            sort_by: Sort method
            time_filter: Time filter
            
        Returns:
            Markdown formatted string
        """
        lines = []
        
        # Header
        lines.append(f"# r/{subreddit_name}")
        lines.append("")
        
        # Metadata
        lines.append(f"**爬取时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**排序方式**: {sort_by}")
        if time_filter and sort_by in ['top', 'controversial']:
            lines.append(f"**时间范围**: {time_filter}")
        lines.append(f"**帖子数量**: {len(posts)}")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        # Posts
        for idx, post in enumerate(posts, 1):
            lines.extend(self._format_post(post, idx))
        
        return '\n'.join(lines)
    
    def _format_post(self, post: Dict, index: int) -> List[str]:
        """
        Format a single post.
        
        Args:
            post: Post dictionary
            index: Post index number
            
        Returns:
            List of Markdown lines
        """
        lines = []
        
        # Post header
        lines.append(f"## {index}. {self._escape_markdown(post['title'])}")
        lines.append("")
        
        # Post metadata
        lines.append(f"**作者**: u/{post['author']}")
        lines.append(f"**点赞数**: {post['score']} (赞成率: {post['upvote_ratio']*100:.1f}%)")
        lines.append(f"**评论数**: {post['num_comments']}")
        
        # Format timestamp
        created_time = datetime.fromtimestamp(post['created_utc'])
        lines.append(f"**发布时间**: {created_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        lines.append(f"**链接**: {post['permalink']}")
        
        if post.get('link_flair_text'):
            lines.append(f"**标签**: {post['link_flair_text']}")
        
        lines.append("")
        
        # Post content
        if post['is_self'] and post['selftext']:
            lines.append("**内容**:")
            lines.append("")
            lines.append(self._format_text(post['selftext']))
            lines.append("")
        elif not post['is_self']:
            lines.append(f"**外部链接**: {post['url']}")
            lines.append("")
        
        # Comments
        comments = post.get('comments', [])
        if comments:
            # 统计总评论数（包括replies）
            total_comments = self._count_all_comments(comments)
            lines.append(f"**热门评论** ({len(comments)} 条顶层评论, 共 {total_comments} 条):")
            lines.append("")
            
            for comment_idx, comment in enumerate(comments, 1):
                lines.extend(self._format_comment_tree(comment, comment_idx, depth=0))
        else:
            lines.append("*暂无评论*")
            lines.append("")
        
        lines.append("---")
        lines.append("")
        
        return lines
    
    def _count_all_comments(self, comments: List[Dict]) -> int:
        """
        递归统计所有评论数量（包括replies）
        
        Args:
            comments: 评论列表
            
        Returns:
            总评论数
        """
        count = 0
        for comment in comments:
            count += 1
            if comment.get('replies'):
                count += self._count_all_comments(comment['replies'])
        return count
    
    def _format_comment(self, comment: Dict, index: int) -> List[str]:
        """
        Format a comment (backward compatibility wrapper).
        
        Args:
            comment: Comment dictionary
            index: Comment index
            
        Returns:
            List of Markdown lines
        """
        return self._format_comment_tree(comment, index, depth=0)
    
    def _format_comment_tree(self, comment: Dict, index: int, depth: int = 0) -> List[str]:
        """
        递归格式化评论树（包括楼中楼）
        
        Args:
            comment: Comment dictionary (may contain replies)
            index: Comment index (only used for top-level comments)
            depth: Current depth in the tree
            
        Returns:
            List of Markdown lines
        """
        lines = []
        
        created_time = datetime.fromtimestamp(comment['created_utc'])
        
        # Add OP (Original Poster) badge if comment author is the post author
        author_display = f"u/{comment['author']}"
        if comment.get('is_submitter', False):
            author_display += " **[OP]**"  # OP = Original Poster (帖子作者)
        
        # 根据深度使用不同的标题级别和缩进
        if depth == 0:
            # 顶层评论
            lines.append(f"### 评论 {index}")
            lines.append(f"**作者**: {author_display} | **点赞数**: {comment['score']} | **时间**: {created_time.strftime('%Y-%m-%d %H:%M:%S')}")
            lines.append("")
            lines.append(self._format_text(comment['body']))
            lines.append("")
        else:
            # 楼中楼评论（replies）- 使用缩进和引用格式
            indent = "  " * depth
            lines.append(f"{indent}**↳ 回复** by {author_display} | 👍 {comment['score']} | 🕐 {created_time.strftime('%Y-%m-%d %H:%M:%S')}")
            lines.append("")
            # 为楼中楼添加额外的缩进和引用标记
            body_lines = comment['body'].split('\n')
            for line in body_lines:
                lines.append(f"{indent}> {line if line.strip() else ''}")
            lines.append("")
        
        # 递归处理回复（replies）
        if comment.get('replies'):
            for reply in comment['replies']:
                lines.extend(self._format_comment_tree(reply, index, depth + 1))
        
        return lines
    
    def _escape_markdown(self, text: str) -> str:
        """
        Escape Markdown special characters in text.
        
        Args:
            text: Text to escape
            
        Returns:
            Escaped text
        """
        if not text:
            return ""
        
        # Escape Markdown special characters
        # Don't escape too aggressively, just the most problematic ones
        text = text.replace('\\', '\\\\')
        text = text.replace('#', '\\#')
        text = text.replace('[', '\\[')
        text = text.replace(']', '\\]')
        
        return text
    
    def _format_text(self, text: str) -> str:
        """
        Format text content for Markdown.
        
        Args:
            text: Raw text
            
        Returns:
            Formatted text
        """
        if not text:
            return "*无内容*"
        
        # Add blockquote for content
        lines = text.split('\n')
        formatted_lines = ['> ' + line if line.strip() else '>' for line in lines]
        
        return '\n'.join(formatted_lines)


def export_to_markdown(
    posts: List[Dict],
    subreddit_name: str,
    sort_by: str,
    time_filter: str = None,
    output_dir: str = "output"
) -> str:
    """
    Convenience function to export posts to Markdown.
    
    Args:
        posts: List of post dictionaries
        subreddit_name: Subreddit name
        sort_by: Sort method
        time_filter: Time filter
        output_dir: Output directory
        
    Returns:
        Path to saved file
    """
    exporter = MarkdownExporter(output_dir)
    return exporter.export(posts, subreddit_name, sort_by, time_filter)

