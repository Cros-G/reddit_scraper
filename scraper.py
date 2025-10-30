"""Reddit scraper core logic."""

import logging
from typing import List, Dict, Callable, Optional
import praw
from praw.models import MoreComments

# Setup logger
logger = logging.getLogger(__name__)


class RedditScraper:
    """Reddit scraper with progress callback support."""
    
    def __init__(self, reddit: praw.Reddit):
        """
        Initialize scraper.
        
        Args:
            reddit: Initialized PRAW Reddit instance
        """
        self.reddit = reddit
    
    def scrape_subreddit(
        self,
        subreddit_name: str,
        sort_by: str = 'hot',
        time_filter: str = 'all',
        limit: int = 100,
        require_op_comment: bool = False,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> List[Dict]:
        """
        Scrape posts from a subreddit.
        
        Args:
            subreddit_name: Name of the subreddit (without r/)
            sort_by: Sort method (hot/new/top/rising/controversial)
            time_filter: Time filter for 'top' (hour/day/week/month/year/all)
            limit: Maximum number of posts to scrape (1-1000)
            require_op_comment: If True, only include posts where OP commented (帖子作者有回复)
            progress_callback: Optional callback(current, total) for progress updates
            
        Returns:
            List of post dictionaries with comments
            
        Raises:
            ValueError: If subreddit doesn't exist or parameters are invalid
            RuntimeError: If scraping fails
        """
        # Validate parameters
        if not subreddit_name:
            raise ValueError("Subreddit name cannot be empty")
        
        if not 1 <= limit <= 1000:
            raise ValueError("Limit must be between 1 and 1000")
        
        valid_sorts = ['hot', 'new', 'top', 'rising', 'controversial']
        if sort_by not in valid_sorts:
            raise ValueError(f"Invalid sort_by: {sort_by}. Must be one of {valid_sorts}")
        
        valid_time_filters = ['hour', 'day', 'week', 'month', 'year', 'all']
        if time_filter not in valid_time_filters:
            raise ValueError(f"Invalid time_filter: {time_filter}")
        
        # Get subreddit
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            # Force load to check if exists
            _ = subreddit.id
        except Exception as e:
            raise ValueError(f"Subreddit '{subreddit_name}' not found or inaccessible: {e}")
        
        # Get submissions based on sort method
        try:
            if sort_by == 'hot':
                submissions = subreddit.hot(limit=limit)
            elif sort_by == 'new':
                submissions = subreddit.new(limit=limit)
            elif sort_by == 'top':
                submissions = subreddit.top(time_filter=time_filter, limit=limit)
            elif sort_by == 'rising':
                submissions = subreddit.rising(limit=limit)
            elif sort_by == 'controversial':
                submissions = subreddit.controversial(time_filter=time_filter, limit=limit)
            else:
                raise ValueError(f"Unknown sort method: {sort_by}")
        except Exception as e:
            raise RuntimeError(f"Failed to fetch submissions: {e}")
        
        # Scrape posts
        posts = []
        scanned_count = 0
        for idx, submission in enumerate(submissions, 1):
            try:
                post_data = self._extract_post_data(submission, require_op_comment=require_op_comment)
                
                # Skip if post filtered out (no OP comment when required)
                if post_data is None:
                    scanned_count += 1
                    logger.info(f"Skipped post {submission.id}: No OP comment found")
                    continue
                
                posts.append(post_data)
                scanned_count += 1
                
                # Progress callback
                if progress_callback:
                    progress_callback(scanned_count, limit)
            except Exception as e:
                # Log error but continue scraping
                logger.warning(f"Failed to extract post {submission.id}: {e}", exc_info=True)
                scanned_count += 1
                continue
        
        return posts
    
    def _extract_comment_tree(self, comment, depth: int = 0, max_depth: int = 3) -> Optional[Dict]:
        """
        递归提取评论及其回复（楼中楼）
        
        Args:
            comment: PRAW Comment object
            depth: 当前深度（0为顶层评论）
            max_depth: 最大递归深度
            
        Returns:
            评论数据字典（包含replies），如果评论被删除则返回None
        """
        # Skip deleted/removed comments
        if comment.author is None:
            return None
        
        # 提取当前评论数据（安全获取属性）
        comment_data = {
            'author': str(comment.author),
            'body': comment.body,
            'score': comment.score,
            'created_utc': comment.created_utc,
            'is_submitter': getattr(comment, 'is_submitter', False),  # 安全获取，默认False
            'depth': depth,
            'replies': []
        }
        
        # 如果还没到最大深度，递归处理回复
        if depth < max_depth and hasattr(comment, 'replies'):
            try:
                # 尝试迭代replies
                for reply in comment.replies:
                    if isinstance(reply, MoreComments):
                        continue
                    
                    reply_data = self._extract_comment_tree(reply, depth + 1, max_depth)
                    if reply_data:
                        comment_data['replies'].append(reply_data)
            except Exception as e:
                # 如果replies无法迭代，记录警告但继续
                logger.debug(f"Could not process replies for comment: {e}")
        
        return comment_data
    
    def _has_op_comment_in_tree(self, comments: list) -> bool:
        """
        递归检查评论树中是否有OP的评论
        
        Args:
            comments: 评论列表（可能包含replies）
            
        Returns:
            True if OP commented anywhere in the tree
        """
        for comment in comments:
            if comment.get('is_submitter', False):
                return True
            # 递归检查replies
            if comment.get('replies') and self._has_op_comment_in_tree(comment['replies']):
                return True
        return False
    
    def _extract_post_data(self, submission: praw.models.Submission, require_op_comment: bool = False) -> Optional[Dict]:
        """
        Extract data from a submission.
        
        Args:
            submission: PRAW Submission object
            require_op_comment: If True, return None if OP didn't comment
            
        Returns:
            Dictionary with post data and top 10 comments (with replies), or None if filtered out
        """
        # Get top 10 comments with their reply trees
        comments = []
        submission.comments.replace_more(limit=0)  # Don't fetch "load more" comments
        
        # 获取所有评论（兼容测试中的 submission.comments.list()）
        try:
            # 尝试使用 .list() 方法（PRAW的标准方法）
            if hasattr(submission.comments, 'list'):
                all_comments = submission.comments.list()
            else:
                # 如果没有list方法，尝试直接迭代
                all_comments = list(submission.comments)
        except Exception as e:
            logger.warning(f"Error getting comments: {e}")
            all_comments = []
        
        # 只处理前10个评论
        for comment in all_comments[:10]:
            if isinstance(comment, MoreComments):
                continue
            
            # 递归提取评论树（包括楼中楼）
            comment_data = self._extract_comment_tree(comment, depth=0, max_depth=3)
            if comment_data:
                comments.append(comment_data)
        
        # Filter out if OP comment is required but not found (检查整个评论树)
        if require_op_comment and not self._has_op_comment_in_tree(comments):
            return None
        
        # Extract post data
        post_data = {
            'id': submission.id,
            'title': submission.title,
            'author': str(submission.author) if submission.author else '[deleted]',
            'score': submission.score,
            'upvote_ratio': submission.upvote_ratio,
            'num_comments': submission.num_comments,
            'created_utc': submission.created_utc,
            'url': submission.url,
            'permalink': f"https://reddit.com{submission.permalink}",
            'selftext': submission.selftext,
            'is_self': submission.is_self,
            'link_flair_text': submission.link_flair_text,
            'comments': comments
        }
        
        return post_data


def scrape_reddit(
    reddit: praw.Reddit,
    subreddit_name: str,
    sort_by: str = 'hot',
    time_filter: str = 'all',
    limit: int = 100,
    require_op_comment: bool = False,
    progress_callback: Optional[Callable[[int, int], None]] = None
) -> List[Dict]:
    """
    Convenience function to scrape Reddit.
    
    Args:
        reddit: Initialized PRAW Reddit instance
        subreddit_name: Name of the subreddit
        sort_by: Sort method
        time_filter: Time filter for 'top'
        limit: Maximum number of posts
        require_op_comment: If True, only include posts where OP commented
        progress_callback: Optional progress callback
        
    Returns:
        List of post dictionaries
    """
    scraper = RedditScraper(reddit)
    return scraper.scrape_subreddit(
        subreddit_name=subreddit_name,
        sort_by=sort_by,
        time_filter=time_filter,
        limit=limit,
        require_op_comment=require_op_comment,
        progress_callback=progress_callback
    )

