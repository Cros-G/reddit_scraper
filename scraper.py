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
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> List[Dict]:
        """
        Scrape posts from a subreddit.
        
        Args:
            subreddit_name: Name of the subreddit (without r/)
            sort_by: Sort method (hot/new/top/rising/controversial)
            time_filter: Time filter for 'top' (hour/day/week/month/year/all)
            limit: Maximum number of posts to scrape (1-1000)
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
        for idx, submission in enumerate(submissions, 1):
            try:
                post_data = self._extract_post_data(submission)
                posts.append(post_data)
                
                # Progress callback
                if progress_callback:
                    progress_callback(idx, limit)
            except Exception as e:
                # Log error but continue scraping
                logger.warning(f"Failed to extract post {submission.id}: {e}", exc_info=True)
                continue
        
        return posts
    
    def _extract_post_data(self, submission: praw.models.Submission) -> Dict:
        """
        Extract data from a submission.
        
        Args:
            submission: PRAW Submission object
            
        Returns:
            Dictionary with post data and top 10 comments
        """
        # Get top 10 comments (excluding MoreComments)
        comments = []
        submission.comments.replace_more(limit=0)  # Don't fetch more comments
        
        for comment in submission.comments.list()[:10]:
            if isinstance(comment, MoreComments):
                continue
            
            # Skip deleted/removed comments
            if comment.author is None:
                continue
            
            comments.append({
                'author': str(comment.author),
                'body': comment.body,
                'score': comment.score,
                'created_utc': comment.created_utc
            })
        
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
        progress_callback=progress_callback
    )

