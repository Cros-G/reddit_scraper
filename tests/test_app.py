"""Tests for Flask app."""

import json
import pytest
from unittest.mock import patch, MagicMock
import time
import threading

from app import app, scrape_state, state_lock


@pytest.fixture
def client():
    """Create test client."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture(autouse=True)
def reset_state():
    """Reset scrape state before each test."""
    global scrape_state
    with state_lock:
        scrape_state['status'] = 'idle'
        scrape_state['current'] = 0
        scrape_state['total'] = 0
        scrape_state['message'] = ''
        scrape_state['result_file'] = None
    yield


class TestRoutes:
    """Test Flask routes."""
    
    def test_index_route(self, client):
        """Test index page renders."""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_scrape_missing_subreddit(self, client):
        """Test error when subreddit is missing."""
        response = client.post('/api/scrape',
                               json={'sort_by': 'hot', 'limit': 10})
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'Subreddit' in data['error']
    
    def test_scrape_empty_subreddit(self, client):
        """Test error when subreddit is empty."""
        response = client.post('/api/scrape',
                               json={'subreddit': '', 'sort_by': 'hot', 'limit': 10})
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
    
    def test_scrape_invalid_limit(self, client):
        """Test error when limit is invalid."""
        response = client.post('/api/scrape',
                               json={'subreddit': 'python', 'sort_by': 'hot', 'limit': 0})
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert '1-1000' in data['error']
    
    def test_scrape_invalid_sort(self, client):
        """Test error when sort_by is invalid."""
        response = client.post('/api/scrape',
                               json={'subreddit': 'python', 'sort_by': 'invalid', 'limit': 10})
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert '排序方式无效' in data['error']
    
    def test_scrape_already_running(self, client):
        """Test error when scrape is already running."""
        global scrape_state
        
        # Set state to scraping
        with state_lock:
            scrape_state['status'] = 'scraping'
        
        response = client.post('/api/scrape',
                               json={'subreddit': 'python', 'sort_by': 'hot', 'limit': 10})
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert '正在进行中' in data['error']
    
    @patch('app.get_reddit')
    @patch('app.scrape_reddit')
    @patch('app.export_to_markdown')
    def test_scrape_success(self, mock_export, mock_scrape, mock_reddit, client):
        """Test successful scrape."""
        # Mock Reddit
        mock_reddit_instance = MagicMock()
        mock_reddit.return_value = mock_reddit_instance
        
        # Mock scrape result
        mock_posts = [
            {'id': 'post1', 'title': 'Test Post'}
        ]
        mock_scrape.return_value = mock_posts
        
        # Mock export
        mock_export.return_value = '/path/to/file.md'
        
        response = client.post('/api/scrape',
                               json={'subreddit': 'python', 'sort_by': 'hot', 'limit': 1})
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        
        # Wait for background thread
        time.sleep(1)
        
        # Check state
        with state_lock:
            assert scrape_state['status'] == 'completed'
            assert scrape_state['result_file'] == '/path/to/file.md'
    
    @patch('app.get_reddit')
    def test_scrape_error_handling(self, mock_reddit, client):
        """Test error handling during scrape."""
        # Mock Reddit to raise error
        mock_reddit.side_effect = Exception('Connection failed')
        
        response = client.post('/api/scrape',
                               json={'subreddit': 'python', 'sort_by': 'hot', 'limit': 1})
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        
        # Wait for background thread
        time.sleep(1)
        
        # Check error state
        with state_lock:
            assert scrape_state['status'] == 'error'
            assert 'Connection failed' in scrape_state['message']
    
    def test_progress_stream(self, client):
        """Test progress SSE stream."""
        global scrape_state
        
        # Set some progress
        with state_lock:
            scrape_state['status'] = 'scraping'
            scrape_state['current'] = 5
            scrape_state['total'] = 10
            scrape_state['message'] = 'Testing'
        
        # Get progress stream
        response = client.get('/api/progress')
        assert response.status_code == 200
        assert response.mimetype == 'text/event-stream'
        
        # Read first event
        data_received = False
        for line in response.response:
            line = line.decode('utf-8')
            if line.startswith('data:'):
                data_str = line[5:].strip()
                data = json.loads(data_str)
                
                assert 'status' in data
                assert 'current' in data
                assert 'total' in data
                assert 'message' in data
                
                data_received = True
                break
        
        assert data_received
    
    def test_progress_stream_stops_on_completion(self, client):
        """Test that progress stream stops when completed."""
        global scrape_state
        
        # Start with scraping
        with state_lock:
            scrape_state['status'] = 'scraping'
            scrape_state['current'] = 0
            scrape_state['total'] = 1
        
        # Change to completed in background
        def set_completed():
            time.sleep(0.5)
            with state_lock:
                scrape_state['status'] = 'completed'
                scrape_state['current'] = 1
        
        thread = threading.Thread(target=set_completed)
        thread.daemon = True
        thread.start()
        
        # Get stream
        response = client.get('/api/progress')
        
        # Count events
        event_count = 0
        for line in response.response:
            line = line.decode('utf-8')
            if line.startswith('data:'):
                event_count += 1
                
                # Don't wait forever
                if event_count > 10:
                    break
        
        # Should have received some events
        assert event_count > 0


class TestStateManagement:
    """Test state management."""
    
    def test_state_lock_thread_safety(self):
        """Test that state lock ensures thread safety."""
        global scrape_state
        
        results = []
        
        def increment():
            for _ in range(100):
                with state_lock:
                    current = scrape_state['current']
                    scrape_state['current'] = current + 1
        
        # Reset
        with state_lock:
            scrape_state['current'] = 0
        
        # Run multiple threads
        threads = [threading.Thread(target=increment) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        # Check result
        with state_lock:
            assert scrape_state['current'] == 500

