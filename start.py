"""Convenient startup script for Reddit Scraper."""

import sys
import os

def check_requirements():
    """Check if all requirements are met."""
    print("Checking requirements...")
    
    # Check reddit.json
    if not os.path.exists('reddit.json'):
        print("\n❌ Error: reddit.json not found!")
        print("\nPlease create reddit.json with your Reddit API credentials:")
        print("""
{
    "client_id": "your_client_id",
    "client_secret": "your_client_secret",
    "user_agent": "reddit_bot"
}
        """)
        print("\nHow to get Reddit API credentials:")
        print("1. Visit: https://www.reddit.com/prefs/apps")
        print("2. Click 'create another app'")
        print("3. Select 'script' type")
        print("4. Get client_id and client_secret")
        print()
        return False
    
    # Check dependencies
    try:
        import praw
        import flask
        print("✓ All dependencies installed")
    except ImportError as e:
        print(f"\n❌ Error: Missing dependency - {e}")
        print("\nPlease install dependencies:")
        print("  pip install -r requirements.txt")
        print()
        return False
    
    # Test Reddit connection
    print("\nTesting Reddit API connection...")
    try:
        from reddit_client import get_reddit, RedditClient
        RedditClient.reset()
        reddit = get_reddit()
        print(f"✓ Successfully connected to Reddit API")
    except Exception as e:
        print(f"\n❌ Error: Failed to connect to Reddit API")
        print(f"  {e}")
        print("\nPlease check your reddit.json credentials")
        print()
        return False
    
    return True


def main():
    """Main function."""
    print("=" * 60)
    print("Reddit Scraper - Starting Up")
    print("=" * 60)
    print()
    
    if not check_requirements():
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✓ All checks passed!")
    print("=" * 60)
    print("\nStarting Flask web application...")
    print("\nOpen your browser and visit:")
    print("  http://localhost:5000")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60)
    print()
    
    # Start Flask app
    from app import app
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        sys.exit(0)

