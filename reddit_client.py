"""Reddit API client wrapper."""

import json
import os
import praw
from typing import Optional


class RedditClient:
    """Singleton Reddit API client."""
    
    _instance: Optional[praw.Reddit] = None
    
    @classmethod
    def get_client(cls, config_path: str = "reddit.json") -> praw.Reddit:
        """
        Get Reddit client instance.
        
        Args:
            config_path: Path to reddit.json config file
            
        Returns:
            Initialized PRAW Reddit instance
            
        Raises:
            FileNotFoundError: If config file doesn't exist
            ValueError: If config is invalid
            praw.exceptions.PRAWException: If authentication fails
        """
        if cls._instance is not None:
            return cls._instance
        
        # Read config
        if not os.path.exists(config_path):
            raise FileNotFoundError(
                f"Config file not found: {config_path}\n"
                f"Create reddit.json with your Reddit API credentials."
            )
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Validate config
        required_keys = ['client_id', 'client_secret', 'user_agent']
        missing = [k for k in required_keys if k not in config]
        if missing:
            raise ValueError(f"Missing required config keys: {missing}")
        
        # Initialize Reddit client (read-only mode)
        try:
            cls._instance = praw.Reddit(
                client_id=config['client_id'],
                client_secret=config['client_secret'],
                user_agent=config['user_agent']
            )
            # Test connection by accessing read-only property
            _ = cls._instance.read_only
        except Exception as e:
            cls._instance = None
            raise RuntimeError(f"Failed to initialize Reddit client: {e}")
        
        return cls._instance
    
    @classmethod
    def reset(cls):
        """Reset singleton instance (mainly for testing)."""
        cls._instance = None


def get_reddit() -> praw.Reddit:
    """Convenience function to get Reddit client."""
    return RedditClient.get_client()

