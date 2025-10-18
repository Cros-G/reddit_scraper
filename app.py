"""Flask web application for Reddit scraper."""

import json
import logging
import threading
import time
from flask import Flask, render_template, request, jsonify, Response

from reddit_client import get_reddit
from scraper import scrape_reddit
from markdown_exporter import export_to_markdown

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Global state for progress tracking (single-user mode)
scrape_state = {
    'status': 'idle',  # idle, scraping, completed, error
    'current': 0,
    'total': 0,
    'message': '',
    'result_file': None
}

state_lock = threading.Lock()


@app.route('/')
def index():
    """Render main page."""
    return render_template('index.html')


@app.route('/api/scrape', methods=['POST'])
def start_scrape():
    """
    Start scraping task in background thread.
    
    Request JSON:
        subreddit: str - Subreddit name
        sort_by: str - Sort method (hot/new/top/rising/controversial)
        time_filter: str - Time filter for top (hour/day/week/month/year/all)
        limit: int - Number of posts to scrape (1-1000)
    
    Returns:
        JSON response with status
    """
    global scrape_state
    
    with state_lock:
        if scrape_state['status'] == 'scraping':
            return jsonify({
                'success': False,
                'error': '爬取任务正在进行中，请等待完成'
            }), 400
    
    # Parse request
    try:
        data = request.get_json()
        subreddit = data.get('subreddit', '').strip()
        sort_by = data.get('sort_by', 'hot')
        time_filter = data.get('time_filter', 'all')
        limit = int(data.get('limit', 100))
        
        # Validate
        if not subreddit:
            return jsonify({
                'success': False,
                'error': 'Subreddit 名称不能为空'
            }), 400
        
        if not 1 <= limit <= 1000:
            return jsonify({
                'success': False,
                'error': '爬取数量必须在 1-1000 之间'
            }), 400
        
        valid_sorts = ['hot', 'new', 'top', 'rising', 'controversial']
        if sort_by not in valid_sorts:
            return jsonify({
                'success': False,
                'error': f'排序方式无效，必须是: {", ".join(valid_sorts)}'
            }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'参数解析错误: {str(e)}'
        }), 400
    
    # Reset state
    with state_lock:
        scrape_state['status'] = 'scraping'
        scrape_state['current'] = 0
        scrape_state['total'] = limit
        scrape_state['message'] = '正在初始化...'
        scrape_state['result_file'] = None
    
    # Start scraping in background thread
    thread = threading.Thread(
        target=_scrape_worker,
        args=(subreddit, sort_by, time_filter, limit)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({
        'success': True,
        'message': '爬取任务已启动'
    })


@app.route('/api/progress')
def progress_stream():
    """
    SSE endpoint for real-time progress updates.
    
    Returns:
        Server-Sent Events stream
    """
    def generate():
        """Generate SSE events."""
        last_status = None
        
        while True:
            with state_lock:
                status = scrape_state['status']
                current = scrape_state['current']
                total = scrape_state['total']
                message = scrape_state['message']
                result_file = scrape_state['result_file']
            
            # Send update
            data = {
                'status': status,
                'current': current,
                'total': total,
                'message': message,
                'result_file': result_file
            }
            
            yield f"data: {json.dumps(data)}\n\n"
            
            # Stop if completed or error
            if status in ['completed', 'error']:
                if last_status != status:
                    last_status = status
                else:
                    break
            
            time.sleep(0.5)  # Update every 500ms
    
    return Response(generate(), mimetype='text/event-stream')


def _scrape_worker(subreddit: str, sort_by: str, time_filter: str, limit: int):
    """
    Background worker for scraping.
    
    Args:
        subreddit: Subreddit name
        sort_by: Sort method
        time_filter: Time filter
        limit: Number of posts
    """
    global scrape_state
    
    logger.info(f"Starting scrape: r/{subreddit}, sort={sort_by}, limit={limit}")
    
    try:
        # Update message
        with state_lock:
            scrape_state['message'] = '正在连接 Reddit API...'
        
        # Get Reddit client
        reddit = get_reddit()
        
        # Progress callback
        def progress_callback(current, total):
            with state_lock:
                scrape_state['current'] = current
                scrape_state['total'] = total
                scrape_state['message'] = f'正在爬取: {current}/{total}'
        
        # Scrape
        with state_lock:
            scrape_state['message'] = f'开始爬取 r/{subreddit}...'
        
        posts = scrape_reddit(
            reddit=reddit,
            subreddit_name=subreddit,
            sort_by=sort_by,
            time_filter=time_filter,
            limit=limit,
            progress_callback=progress_callback
        )
        
        # Export to Markdown
        with state_lock:
            scrape_state['message'] = '正在生成 Markdown 文件...'
        
        filepath = export_to_markdown(
            posts=posts,
            subreddit_name=subreddit,
            sort_by=sort_by,
            time_filter=time_filter if sort_by in ['top', 'controversial'] else None
        )
        
        # Success
        with state_lock:
            scrape_state['status'] = 'completed'
            scrape_state['current'] = len(posts)
            scrape_state['message'] = f'完成！共爬取 {len(posts)} 个帖子'
            scrape_state['result_file'] = filepath
        
        logger.info(f"Scrape completed: {len(posts)} posts, file: {filepath}")
        
    except Exception as e:
        # Error
        logger.error(f"Scrape failed: {e}", exc_info=True)
        
        with state_lock:
            scrape_state['status'] = 'error'
            scrape_state['message'] = f'错误: {str(e)}'


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)

