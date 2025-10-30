"""End-to-end integration test."""

import os
import sys
import time

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from reddit_client import get_reddit, RedditClient
from scraper import scrape_reddit
from markdown_exporter import export_to_markdown


def test_full_workflow():
    """
    Test the complete workflow from Reddit API to Markdown export.
    This test requires valid Reddit API credentials in reddit.json.
    """
    print("=" * 60)
    print("End-to-End Integration Test")
    print("=" * 60)
    
    # Reset Reddit client singleton
    RedditClient.reset()
    
    # Test 1: Connect to Reddit API
    print("\n[1/4] Testing Reddit API connection...")
    try:
        reddit = get_reddit()
        print(f"✓ Successfully connected to Reddit API (read_only: {reddit.read_only})")
    except Exception as e:
        print(f"✗ Failed to connect to Reddit API: {e}")
        print("\nPlease check your reddit.json file:")
        print("  - client_id: Your Reddit app client ID")
        print("  - client_secret: Your Reddit app client secret")
        print("  - user_agent: Any descriptive string")
        return False
    
    # Test 2: Scrape a small subreddit
    print("\n[2/4] Testing scraping functionality...")
    print("  Subreddit: test")
    print("  Sort: hot")
    print("  Limit: 5 posts")
    
    progress_updates = []
    
    def progress_callback(current, total):
        progress_updates.append((current, total))
        print(f"  Progress: {current}/{total}")
    
    try:
        posts = scrape_reddit(
            reddit=reddit,
            subreddit_name='test',  # Small test subreddit
            sort_by='hot',
            time_filter='all',
            limit=5,
            progress_callback=progress_callback
        )
        
        print(f"✓ Successfully scraped {len(posts)} posts")
        
        # Verify data
        if posts:
            first_post = posts[0]
            print(f"\n  First post preview:")
            print(f"    Title: {first_post['title'][:50]}...")
            print(f"    Author: {first_post['author']}")
            print(f"    Score: {first_post['score']}")
            print(f"    Comments: {len(first_post['comments'])}")
    
    except Exception as e:
        print(f"✗ Failed to scrape: {e}")
        return False
    
    # Test 3: Export to Markdown
    print("\n[3/4] Testing Markdown export...")
    try:
        filepath = export_to_markdown(
            posts=posts,
            subreddit_name='test',
            sort_by='hot',
            time_filter='all'
        )
        
        print(f"✓ Successfully exported to: {filepath}")
        
        # Check file exists and has content
        if os.path.exists(filepath):
            file_size = os.path.getsize(filepath)
            print(f"  File size: {file_size} bytes")
            
            # Read first few lines
            with open(filepath, 'r', encoding='utf-8') as f:
                lines = f.readlines()[:5]
                print(f"  First line: {lines[0].strip()}")
        else:
            print(f"✗ File not found: {filepath}")
            return False
    
    except Exception as e:
        print(f"✗ Failed to export: {e}")
        return False
    
    # Test 4: Verify progress callback
    print("\n[4/4] Verifying progress callback...")
    if progress_updates:
        print(f"✓ Progress callback called {len(progress_updates)} times")
        print(f"  First update: {progress_updates[0]}")
        print(f"  Last update: {progress_updates[-1]}")
    else:
        print("⚠ Warning: Progress callback was not called")
    
    # Summary
    print("\n" + "=" * 60)
    print("✓ End-to-End Test PASSED")
    print("=" * 60)
    print("\nThe system is working correctly!")
    print(f"Generated file: {filepath}")
    print("\nYou can now start the web application:")
    print("  python app.py")
    print("Then visit: http://localhost:5000")
    print("=" * 60)
    
    return True


if __name__ == '__main__':
    try:
        success = test_full_workflow()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

