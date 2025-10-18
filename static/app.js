// Reddit Scraper Frontend Logic

(function() {
    'use strict';

    // DOM elements
    const form = document.getElementById('scrapeForm');
    const submitBtn = document.getElementById('submitBtn');
    const sortBySelect = document.getElementById('sortBy');
    const timeFilterGroup = document.getElementById('timeFilterGroup');
    const progressSection = document.getElementById('progressSection');
    const statusBadge = document.getElementById('statusBadge');
    const progressText = document.getElementById('progressText');
    const progressBar = document.getElementById('progressBar');
    const messageText = document.getElementById('messageText');
    const resultSection = document.getElementById('resultSection');
    const errorSection = document.getElementById('errorSection');
    const resultFile = document.getElementById('resultFile');
    const errorText = document.getElementById('errorText');

    // EventSource for SSE
    let eventSource = null;

    // Initialize
    function init() {
        // Sort by change handler
        sortBySelect.addEventListener('change', handleSortByChange);
        
        // Form submit handler
        form.addEventListener('submit', handleFormSubmit);
        
        // Initialize time filter visibility
        handleSortByChange();
    }

    // Show/hide time filter based on sort method
    function handleSortByChange() {
        const sortBy = sortBySelect.value;
        const needsTimeFilter = sortBy === 'top' || sortBy === 'controversial';
        
        if (needsTimeFilter) {
            timeFilterGroup.style.display = 'block';
        } else {
            timeFilterGroup.style.display = 'none';
        }
    }

    // Handle form submission
    async function handleFormSubmit(event) {
        event.preventDefault();
        
        // Get form data
        const subreddit = document.getElementById('subreddit').value.trim();
        const sortBy = document.getElementById('sortBy').value;
        const timeFilter = document.getElementById('timeFilter').value;
        const limit = parseInt(document.getElementById('limit').value);
        
        // Validate
        if (!subreddit) {
            alert('请输入 Subreddit 名称');
            return;
        }
        
        if (limit < 1 || limit > 1000) {
            alert('爬取数量必须在 1-1000 之间');
            return;
        }
        
        // Disable form
        setFormEnabled(false);
        
        // Show progress section
        progressSection.style.display = 'block';
        resultSection.style.display = 'none';
        errorSection.style.display = 'none';
        
        // Reset progress
        updateProgress('scraping', 0, limit, '正在启动爬取任务...');
        
        try {
            // Start scraping
            const response = await fetch('/api/scrape', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    subreddit,
                    sort_by: sortBy,
                    time_filter: timeFilter,
                    limit
                })
            });
            
            const data = await response.json();
            
            if (!response.ok || !data.success) {
                throw new Error(data.error || '启动爬取失败');
            }
            
            // Start listening to progress
            startProgressStream();
            
        } catch (error) {
            console.error('Error starting scrape:', error);
            showError(error.message);
            setFormEnabled(true);
        }
    }

    // Start SSE progress stream
    function startProgressStream() {
        // Close existing connection
        if (eventSource) {
            eventSource.close();
        }
        
        // Create new EventSource
        eventSource = new EventSource('/api/progress');
        
        eventSource.onmessage = function(event) {
            const data = JSON.parse(event.data);
            
            updateProgress(
                data.status,
                data.current,
                data.total,
                data.message
            );
            
            // Handle completion
            if (data.status === 'completed') {
                handleCompletion(data.result_file);
                eventSource.close();
                eventSource = null;
            }
            
            // Handle error
            if (data.status === 'error') {
                showError(data.message);
                eventSource.close();
                eventSource = null;
                setFormEnabled(true);
            }
        };
        
        eventSource.onerror = function(error) {
            console.error('EventSource error:', error);
            eventSource.close();
            eventSource = null;
            
            // Only show error if not completed
            if (!resultSection.style.display || resultSection.style.display === 'none') {
                showError('连接中断，请刷新页面重试');
                setFormEnabled(true);
            }
        };
    }

    // Update progress UI
    function updateProgress(status, current, total, message) {
        // Update status badge
        statusBadge.textContent = getStatusText(status);
        statusBadge.className = 'status-badge ' + status;
        
        // Update progress text
        progressText.textContent = `${current} / ${total}`;
        
        // Update progress bar
        const percentage = total > 0 ? (current / total) * 100 : 0;
        progressBar.style.width = percentage + '%';
        
        // Update message
        messageText.textContent = message;
    }

    // Get status text
    function getStatusText(status) {
        const statusMap = {
            'idle': '准备中',
            'scraping': '爬取中',
            'completed': '已完成',
            'error': '失败'
        };
        return statusMap[status] || status;
    }

    // Handle completion
    function handleCompletion(filepath) {
        resultSection.style.display = 'block';
        errorSection.style.display = 'none';
        resultFile.textContent = filepath;
        
        // Show success message
        updateProgress('completed', 0, 0, '爬取完成！');
    }

    // Show error
    function showError(message) {
        errorSection.style.display = 'block';
        resultSection.style.display = 'none';
        errorText.textContent = message;
        
        updateProgress('error', 0, 0, '爬取失败');
    }

    // Enable/disable form
    function setFormEnabled(enabled) {
        const inputs = form.querySelectorAll('input, select, button');
        inputs.forEach(input => {
            input.disabled = !enabled;
        });
        
        if (enabled) {
            submitBtn.textContent = '开始爬取';
        } else {
            submitBtn.textContent = '爬取中...';
        }
    }

    // Clean up on page unload
    window.addEventListener('beforeunload', function() {
        if (eventSource) {
            eventSource.close();
        }
    });

    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

})();

