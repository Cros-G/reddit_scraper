"""Tests for scraper module."""

import pytest
from unittest.mock import MagicMock, patch
from praw.models import MoreComments

from scraper import RedditScraper, scrape_reddit


class TestRedditScraper:
    """Test RedditScraper class."""
    
    def test_init(self):
        """Test scraper initialization."""
        mock_reddit = MagicMock()
        scraper = RedditScraper(mock_reddit)
        assert scraper.reddit is mock_reddit
    
    def test_scrape_subreddit_empty_name(self):
        """Test error when subreddit name is empty."""
        mock_reddit = MagicMock()
        scraper = RedditScraper(mock_reddit)
        
        with pytest.raises(ValueError) as exc_info:
            scraper.scrape_subreddit("")
        
        assert "cannot be empty" in str(exc_info.value)
    
    def test_scrape_subreddit_invalid_limit(self):
        """Test error when limit is out of range."""
        mock_reddit = MagicMock()
        scraper = RedditScraper(mock_reddit)
        
        with pytest.raises(ValueError) as exc_info:
            scraper.scrape_subreddit("python", limit=0)
        assert "between 1 and 1000" in str(exc_info.value)
        
        with pytest.raises(ValueError) as exc_info:
            scraper.scrape_subreddit("python", limit=1001)
        assert "between 1 and 1000" in str(exc_info.value)
    
    def test_scrape_subreddit_invalid_sort(self):
        """Test error when sort method is invalid."""
        mock_reddit = MagicMock()
        scraper = RedditScraper(mock_reddit)
        
        with pytest.raises(ValueError) as exc_info:
            scraper.scrape_subreddit("python", sort_by="invalid")
        
        assert "Invalid sort_by" in str(exc_info.value)
    
    def test_scrape_subreddit_invalid_time_filter(self):
        """Test error when time_filter is invalid."""
        mock_reddit = MagicMock()
        scraper = RedditScraper(mock_reddit)
        
        with pytest.raises(ValueError) as exc_info:
            scraper.scrape_subreddit("python", time_filter="invalid")
        
        assert "Invalid time_filter" in str(exc_info.value)
    
    def test_scrape_subreddit_not_found(self):
        """Test error when subreddit doesn't exist."""
        mock_reddit = MagicMock()
        mock_subreddit = MagicMock()
        
        # Simulate subreddit not found
        type(mock_subreddit).id = property(lambda self: (_ for _ in ()).throw(Exception("Not found")))
        mock_reddit.subreddit.return_value = mock_subreddit
        
        scraper = RedditScraper(mock_reddit)
        
        with pytest.raises(ValueError) as exc_info:
            scraper.scrape_subreddit("nonexistent")
        
        assert "not found or inaccessible" in str(exc_info.value)
    
    def test_scrape_subreddit_hot(self):
        """Test scraping with hot sort."""
        mock_reddit = MagicMock()
        mock_subreddit = MagicMock()
        mock_subreddit.id = "test123"
        
        # Mock submission
        mock_submission = MagicMock()
        mock_submission.id = "post1"
        mock_submission.title = "Test Post"
        mock_submission.author = MagicMock()
        mock_submission.author.__str__ = MagicMock(return_value="testuser")
        mock_submission.score = 100
        mock_submission.upvote_ratio = 0.95
        mock_submission.num_comments = 5
        mock_submission.created_utc = 1234567890
        mock_submission.url = "https://reddit.com/test"
        mock_submission.permalink = "/r/test/comments/post1"
        mock_submission.selftext = "Test content"
        mock_submission.is_self = True
        mock_submission.link_flair_text = None
        
        # Mock comments
        mock_comment = MagicMock()
        mock_comment.author = MagicMock()
        mock_comment.author.__str__ = MagicMock(return_value="commenter")
        mock_comment.body = "Test comment"
        mock_comment.score = 10
        mock_comment.created_utc = 1234567900
        
        mock_submission.comments.replace_more = MagicMock()
        mock_submission.comments.list.return_value = [mock_comment]
        
        mock_subreddit.hot.return_value = [mock_submission]
        mock_reddit.subreddit.return_value = mock_subreddit
        
        scraper = RedditScraper(mock_reddit)
        posts = scraper.scrape_subreddit("test", sort_by="hot", limit=1)
        
        assert len(posts) == 1
        assert posts[0]['id'] == "post1"
        assert posts[0]['title'] == "Test Post"
        assert posts[0]['author'] == "testuser"
        assert len(posts[0]['comments']) == 1
        assert posts[0]['comments'][0]['body'] == "Test comment"
    
    def test_scrape_subreddit_new(self):
        """Test scraping with new sort."""
        mock_reddit = MagicMock()
        mock_subreddit = MagicMock()
        mock_subreddit.id = "test123"
        
        mock_submission = self._create_mock_submission()
        mock_subreddit.new.return_value = [mock_submission]
        mock_reddit.subreddit.return_value = mock_subreddit
        
        scraper = RedditScraper(mock_reddit)
        posts = scraper.scrape_subreddit("test", sort_by="new", limit=1)
        
        assert len(posts) == 1
        mock_subreddit.new.assert_called_once_with(limit=1)
    
    def test_scrape_subreddit_top(self):
        """Test scraping with top sort."""
        mock_reddit = MagicMock()
        mock_subreddit = MagicMock()
        mock_subreddit.id = "test123"
        
        mock_submission = self._create_mock_submission()
        mock_subreddit.top.return_value = [mock_submission]
        mock_reddit.subreddit.return_value = mock_subreddit
        
        scraper = RedditScraper(mock_reddit)
        posts = scraper.scrape_subreddit("test", sort_by="top", time_filter="week", limit=1)
        
        assert len(posts) == 1
        mock_subreddit.top.assert_called_once_with(time_filter="week", limit=1)
    
    def test_scrape_subreddit_rising(self):
        """Test scraping with rising sort."""
        mock_reddit = MagicMock()
        mock_subreddit = MagicMock()
        mock_subreddit.id = "test123"
        
        mock_submission = self._create_mock_submission()
        mock_subreddit.rising.return_value = [mock_submission]
        mock_reddit.subreddit.return_value = mock_subreddit
        
        scraper = RedditScraper(mock_reddit)
        posts = scraper.scrape_subreddit("test", sort_by="rising", limit=1)
        
        assert len(posts) == 1
        mock_subreddit.rising.assert_called_once_with(limit=1)
    
    def test_scrape_subreddit_controversial(self):
        """Test scraping with controversial sort."""
        mock_reddit = MagicMock()
        mock_subreddit = MagicMock()
        mock_subreddit.id = "test123"
        
        mock_submission = self._create_mock_submission()
        mock_subreddit.controversial.return_value = [mock_submission]
        mock_reddit.subreddit.return_value = mock_subreddit
        
        scraper = RedditScraper(mock_reddit)
        posts = scraper.scrape_subreddit("test", sort_by="controversial", time_filter="day", limit=1)
        
        assert len(posts) == 1
        mock_subreddit.controversial.assert_called_once_with(time_filter="day", limit=1)
    
    def test_scrape_subreddit_progress_callback(self):
        """Test progress callback is called."""
        mock_reddit = MagicMock()
        mock_subreddit = MagicMock()
        mock_subreddit.id = "test123"
        
        mock_submission = self._create_mock_submission()
        mock_subreddit.hot.return_value = [mock_submission]
        mock_reddit.subreddit.return_value = mock_subreddit
        
        callback = MagicMock()
        scraper = RedditScraper(mock_reddit)
        posts = scraper.scrape_subreddit("test", limit=1, progress_callback=callback)
        
        callback.assert_called_once_with(1, 1)
    
    def test_extract_post_data_deleted_author(self):
        """Test handling deleted post author."""
        mock_reddit = MagicMock()
        scraper = RedditScraper(mock_reddit)
        
        mock_submission = self._create_mock_submission()
        mock_submission.author = None
        
        post_data = scraper._extract_post_data(mock_submission)
        
        assert post_data['author'] == '[deleted]'
    
    def test_extract_post_data_skip_deleted_comments(self):
        """Test that deleted comments are skipped."""
        mock_reddit = MagicMock()
        scraper = RedditScraper(mock_reddit)
        
        mock_submission = self._create_mock_submission()
        
        # Create comments: one normal, one deleted
        normal_comment = MagicMock()
        normal_comment.author = MagicMock()
        normal_comment.author.__str__ = MagicMock(return_value="user1")
        normal_comment.body = "Good comment"
        normal_comment.score = 5
        normal_comment.created_utc = 1234567890
        
        deleted_comment = MagicMock()
        deleted_comment.author = None
        
        mock_submission.comments.list.return_value = [normal_comment, deleted_comment]
        
        post_data = scraper._extract_post_data(mock_submission)
        
        # Should only have 1 comment (deleted one skipped)
        assert len(post_data['comments']) == 1
        assert post_data['comments'][0]['author'] == "user1"
    
    def test_extract_post_data_limit_10_comments(self):
        """Test that only top 10 comments are extracted."""
        mock_reddit = MagicMock()
        scraper = RedditScraper(mock_reddit)
        
        mock_submission = self._create_mock_submission()
        
        # Create 15 comments
        comments = []
        for i in range(15):
            comment = MagicMock()
            comment.author = MagicMock()
            comment.author.__str__ = MagicMock(return_value=f"user{i}")
            comment.body = f"Comment {i}"
            comment.score = i
            comment.created_utc = 1234567890 + i
            comments.append(comment)
        
        mock_submission.comments.list.return_value = comments
        
        post_data = scraper._extract_post_data(mock_submission)
        
        # Should only have 10 comments
        assert len(post_data['comments']) == 10
    
    def _create_mock_submission(self):
        """Helper to create a mock submission."""
        mock_submission = MagicMock()
        mock_submission.id = "post1"
        mock_submission.title = "Test"
        mock_submission.author = MagicMock()
        mock_submission.author.__str__ = MagicMock(return_value="user")
        mock_submission.score = 10
        mock_submission.upvote_ratio = 0.9
        mock_submission.num_comments = 1
        mock_submission.created_utc = 1234567890
        mock_submission.url = "https://reddit.com"
        mock_submission.permalink = "/r/test"
        mock_submission.selftext = "text"
        mock_submission.is_self = True
        mock_submission.link_flair_text = None
        
        # Mock comments
        mock_comment = MagicMock()
        mock_comment.author = MagicMock()
        mock_comment.author.__str__ = MagicMock(return_value="commenter")
        mock_comment.body = "comment"
        mock_comment.score = 5
        mock_comment.created_utc = 1234567900
        
        mock_submission.comments.replace_more = MagicMock()
        mock_submission.comments.list.return_value = [mock_comment]
        
        return mock_submission


def test_scrape_reddit_convenience_function():
    """Test scrape_reddit convenience function."""
    mock_reddit = MagicMock()
    mock_subreddit = MagicMock()
    mock_subreddit.id = "test123"
    
    mock_submission = MagicMock()
    mock_submission.id = "post1"
    mock_submission.title = "Test"
    mock_submission.author = MagicMock()
    mock_submission.author.__str__ = MagicMock(return_value="user")
    mock_submission.score = 10
    mock_submission.upvote_ratio = 0.9
    mock_submission.num_comments = 0
    mock_submission.created_utc = 1234567890
    mock_submission.url = "https://reddit.com"
    mock_submission.permalink = "/r/test"
    mock_submission.selftext = ""
    mock_submission.is_self = True
    mock_submission.link_flair_text = None
    mock_submission.comments.replace_more = MagicMock()
    mock_submission.comments.list.return_value = []
    
    mock_subreddit.hot.return_value = [mock_submission]
    mock_reddit.subreddit.return_value = mock_subreddit
    
    posts = scrape_reddit(mock_reddit, "test", limit=1)
    
    assert len(posts) == 1
    assert posts[0]['id'] == "post1"

