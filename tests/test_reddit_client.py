"""Tests for reddit_client module."""

import json
import os
import pytest
from unittest.mock import patch, mock_open, MagicMock
import praw

from reddit_client import RedditClient, get_reddit


class TestRedditClient:
    """Test RedditClient class."""
    
    def setup_method(self):
        """Reset singleton before each test."""
        RedditClient.reset()
    
    def test_get_client_success(self, tmp_path):
        """Test successful client initialization."""
        # Create temp config file
        config_file = tmp_path / "reddit.json"
        config = {
            "client_id": "test_id",
            "client_secret": "test_secret",
            "user_agent": "test_agent"
        }
        config_file.write_text(json.dumps(config))
        
        # Mock praw.Reddit
        with patch('reddit_client.praw.Reddit') as mock_reddit:
            mock_instance = MagicMock()
            mock_instance.read_only = True
            mock_reddit.return_value = mock_instance
            
            client = RedditClient.get_client(str(config_file))
            
            assert client is mock_instance
            mock_reddit.assert_called_once_with(
                client_id="test_id",
                client_secret="test_secret",
                user_agent="test_agent"
            )
    
    def test_get_client_singleton(self, tmp_path):
        """Test that client is singleton."""
        config_file = tmp_path / "reddit.json"
        config = {
            "client_id": "test_id",
            "client_secret": "test_secret",
            "user_agent": "test_agent"
        }
        config_file.write_text(json.dumps(config))
        
        with patch('reddit_client.praw.Reddit') as mock_reddit:
            mock_instance = MagicMock()
            mock_instance.read_only = True
            mock_reddit.return_value = mock_instance
            
            client1 = RedditClient.get_client(str(config_file))
            client2 = RedditClient.get_client(str(config_file))
            
            assert client1 is client2
            # Should only be called once due to singleton
            assert mock_reddit.call_count == 1
    
    def test_get_client_config_not_found(self):
        """Test error when config file doesn't exist."""
        with pytest.raises(FileNotFoundError) as exc_info:
            RedditClient.get_client("nonexistent.json")
        
        assert "Config file not found" in str(exc_info.value)
    
    def test_get_client_missing_client_id(self, tmp_path):
        """Test error when client_id is missing."""
        config_file = tmp_path / "reddit.json"
        config = {
            "client_secret": "test_secret",
            "user_agent": "test_agent"
        }
        config_file.write_text(json.dumps(config))
        
        with pytest.raises(ValueError) as exc_info:
            RedditClient.get_client(str(config_file))
        
        assert "client_id" in str(exc_info.value)
    
    def test_get_client_missing_client_secret(self, tmp_path):
        """Test error when client_secret is missing."""
        config_file = tmp_path / "reddit.json"
        config = {
            "client_id": "test_id",
            "user_agent": "test_agent"
        }
        config_file.write_text(json.dumps(config))
        
        with pytest.raises(ValueError) as exc_info:
            RedditClient.get_client(str(config_file))
        
        assert "client_secret" in str(exc_info.value)
    
    def test_get_client_missing_user_agent(self, tmp_path):
        """Test error when user_agent is missing."""
        config_file = tmp_path / "reddit.json"
        config = {
            "client_id": "test_id",
            "client_secret": "test_secret"
        }
        config_file.write_text(json.dumps(config))
        
        with pytest.raises(ValueError) as exc_info:
            RedditClient.get_client(str(config_file))
        
        assert "user_agent" in str(exc_info.value)
    
    def test_get_client_invalid_json(self, tmp_path):
        """Test error when config file has invalid JSON."""
        config_file = tmp_path / "reddit.json"
        config_file.write_text("{ invalid json }")
        
        with pytest.raises(json.JSONDecodeError):
            RedditClient.get_client(str(config_file))
    
    def test_get_client_reddit_init_fails(self, tmp_path):
        """Test error when Reddit client initialization fails."""
        config_file = tmp_path / "reddit.json"
        config = {
            "client_id": "test_id",
            "client_secret": "test_secret",
            "user_agent": "test_agent"
        }
        config_file.write_text(json.dumps(config))
        
        with patch('reddit_client.praw.Reddit') as mock_reddit:
            mock_reddit.side_effect = Exception("Connection failed")
            
            with pytest.raises(RuntimeError) as exc_info:
                RedditClient.get_client(str(config_file))
            
            assert "Failed to initialize Reddit client" in str(exc_info.value)
            # Singleton should be reset on failure
            assert RedditClient._instance is None
    
    def test_get_reddit_convenience_function(self, tmp_path):
        """Test get_reddit convenience function."""
        config_file = tmp_path / "reddit.json"
        config = {
            "client_id": "test_id",
            "client_secret": "test_secret",
            "user_agent": "test_agent"
        }
        config_file.write_text(json.dumps(config))
        
        with patch('reddit_client.praw.Reddit') as mock_reddit:
            mock_instance = MagicMock()
            mock_instance.read_only = True
            mock_reddit.return_value = mock_instance
            
            with patch('reddit_client.RedditClient.get_client') as mock_get:
                mock_get.return_value = mock_instance
                
                client = get_reddit()
                
                assert client is mock_instance
                mock_get.assert_called_once()

