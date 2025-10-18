"""Tests for markdown_exporter module."""

import os
import pytest
from datetime import datetime

from markdown_exporter import MarkdownExporter, export_to_markdown


class TestMarkdownExporter:
    """Test MarkdownExporter class."""
    
    def test_init_creates_output_dir(self, tmp_path):
        """Test that initialization creates output directory."""
        output_dir = tmp_path / "test_output"
        exporter = MarkdownExporter(str(output_dir))
        
        assert os.path.exists(output_dir)
        assert exporter.output_dir == str(output_dir)
    
    def test_export_empty_posts(self, tmp_path):
        """Test error when trying to export empty posts."""
        exporter = MarkdownExporter(str(tmp_path))
        
        with pytest.raises(ValueError) as exc_info:
            exporter.export([], "test", "hot")
        
        assert "No posts to export" in str(exc_info.value)
    
    def test_export_creates_file(self, tmp_path):
        """Test that export creates a file."""
        exporter = MarkdownExporter(str(tmp_path))
        
        posts = [{
            'id': 'test1',
            'title': 'Test Post',
            'author': 'testuser',
            'score': 100,
            'upvote_ratio': 0.95,
            'num_comments': 5,
            'created_utc': 1234567890,
            'url': 'https://reddit.com/test',
            'permalink': 'https://reddit.com/r/test/comments/test1',
            'selftext': 'Test content',
            'is_self': True,
            'link_flair_text': None,
            'comments': []
        }]
        
        filepath = exporter.export(posts, "testsubreddit", "hot")
        
        assert os.path.exists(filepath)
        assert filepath.startswith(str(tmp_path))
        assert 'testsubreddit' in filepath
        assert 'hot' in filepath
        assert filepath.endswith('.md')
    
    def test_export_file_content(self, tmp_path):
        """Test exported file content."""
        exporter = MarkdownExporter(str(tmp_path))
        
        posts = [{
            'id': 'test1',
            'title': 'Test Post',
            'author': 'testuser',
            'score': 100,
            'upvote_ratio': 0.95,
            'num_comments': 2,
            'created_utc': 1234567890,
            'url': 'https://reddit.com/test',
            'permalink': 'https://reddit.com/r/test/comments/test1',
            'selftext': 'Test content',
            'is_self': True,
            'link_flair_text': 'Discussion',
            'comments': [
                {
                    'author': 'commenter1',
                    'body': 'Great post!',
                    'score': 10,
                    'created_utc': 1234567900
                }
            ]
        }]
        
        filepath = exporter.export(posts, "testsubreddit", "hot")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check header
        assert '# r/testsubreddit' in content
        assert '**排序方式**: hot' in content
        assert '**帖子数量**: 1' in content
        
        # Check post
        assert '## 1. Test Post' in content
        assert '**作者**: u/testuser' in content
        assert '**点赞数**: 100' in content
        assert '**评论数**: 2' in content
        assert '**标签**: Discussion' in content
        
        # Check content
        assert 'Test content' in content
        
        # Check comment
        assert '**热门评论**' in content
        assert 'commenter1' in content
        assert 'Great post!' in content
    
    def test_export_with_time_filter(self, tmp_path):
        """Test export with time_filter parameter."""
        exporter = MarkdownExporter(str(tmp_path))
        
        posts = [{
            'id': 'test1',
            'title': 'Test',
            'author': 'user',
            'score': 10,
            'upvote_ratio': 0.9,
            'num_comments': 0,
            'created_utc': 1234567890,
            'url': 'https://reddit.com',
            'permalink': 'https://reddit.com/r/test',
            'selftext': '',
            'is_self': True,
            'link_flair_text': None,
            'comments': []
        }]
        
        filepath = exporter.export(posts, "test", "top", "week")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        assert '**时间范围**: week' in content
    
    def test_format_post_with_no_selftext(self, tmp_path):
        """Test formatting post with no selftext."""
        exporter = MarkdownExporter(str(tmp_path))
        
        posts = [{
            'id': 'test1',
            'title': 'Link Post',
            'author': 'user',
            'score': 50,
            'upvote_ratio': 0.9,
            'num_comments': 0,
            'created_utc': 1234567890,
            'url': 'https://example.com',
            'permalink': 'https://reddit.com/r/test',
            'selftext': '',
            'is_self': False,
            'link_flair_text': None,
            'comments': []
        }]
        
        filepath = exporter.export(posts, "test", "hot")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        assert '**外部链接**: https://example.com' in content
    
    def test_format_post_with_no_comments(self, tmp_path):
        """Test formatting post with no comments."""
        exporter = MarkdownExporter(str(tmp_path))
        
        posts = [{
            'id': 'test1',
            'title': 'No Comments',
            'author': 'user',
            'score': 10,
            'upvote_ratio': 0.9,
            'num_comments': 0,
            'created_utc': 1234567890,
            'url': 'https://reddit.com',
            'permalink': 'https://reddit.com/r/test',
            'selftext': 'content',
            'is_self': True,
            'link_flair_text': None,
            'comments': []
        }]
        
        filepath = exporter.export(posts, "test", "hot")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        assert '*暂无评论*' in content
    
    def test_escape_markdown_special_chars(self):
        """Test escaping Markdown special characters."""
        exporter = MarkdownExporter("output")
        
        text = "Test # with [special] chars \\"
        escaped = exporter._escape_markdown(text)
        
        assert '\\#' in escaped
        assert '\\[' in escaped
        assert '\\]' in escaped
        assert '\\\\' in escaped
    
    def test_escape_markdown_empty_string(self):
        """Test escaping empty string."""
        exporter = MarkdownExporter("output")
        
        assert exporter._escape_markdown("") == ""
        assert exporter._escape_markdown(None) == ""
    
    def test_format_text_empty(self):
        """Test formatting empty text."""
        exporter = MarkdownExporter("output")
        
        assert exporter._format_text("") == "*无内容*"
        assert exporter._format_text(None) == "*无内容*"
    
    def test_format_text_multiline(self):
        """Test formatting multiline text."""
        exporter = MarkdownExporter("output")
        
        text = "Line 1\nLine 2\n\nLine 3"
        formatted = exporter._format_text(text)
        
        lines = formatted.split('\n')
        assert all(line.startswith('>') for line in lines)
        assert '> Line 1' in lines
        assert '> Line 2' in lines
        assert '> Line 3' in lines
    
    def test_format_comment(self):
        """Test formatting a comment."""
        exporter = MarkdownExporter("output")
        
        comment = {
            'author': 'testuser',
            'body': 'Test comment',
            'score': 5,
            'created_utc': 1234567890
        }
        
        lines = exporter._format_comment(comment, 1)
        content = '\n'.join(lines)
        
        assert '### 评论 1' in content
        assert 'testuser' in content
        assert '**点赞数**: 5' in content
        assert 'Test comment' in content
    
    def test_export_multiple_posts(self, tmp_path):
        """Test exporting multiple posts."""
        exporter = MarkdownExporter(str(tmp_path))
        
        posts = [
            {
                'id': f'test{i}',
                'title': f'Post {i}',
                'author': 'user',
                'score': i * 10,
                'upvote_ratio': 0.9,
                'num_comments': i,
                'created_utc': 1234567890 + i,
                'url': 'https://reddit.com',
                'permalink': f'https://reddit.com/r/test/comments/test{i}',
                'selftext': f'Content {i}',
                'is_self': True,
                'link_flair_text': None,
                'comments': []
            }
            for i in range(1, 4)
        ]
        
        filepath = exporter.export(posts, "test", "hot")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check all posts are present
        for i in range(1, 4):
            assert f'## {i}. Post {i}' in content
            assert f'Content {i}' in content


def test_export_to_markdown_convenience_function(tmp_path):
    """Test export_to_markdown convenience function."""
    posts = [{
        'id': 'test1',
        'title': 'Test',
        'author': 'user',
        'score': 10,
        'upvote_ratio': 0.9,
        'num_comments': 0,
        'created_utc': 1234567890,
        'url': 'https://reddit.com',
        'permalink': 'https://reddit.com/r/test',
        'selftext': '',
        'is_self': True,
        'link_flair_text': None,
        'comments': []
    }]
    
    filepath = export_to_markdown(posts, "test", "hot", output_dir=str(tmp_path))
    
    assert os.path.exists(filepath)
    assert 'test' in filepath

