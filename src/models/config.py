"""Configuration data model."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Config:
    """System configuration parameters.
    
    Attributes:
        input_urls: List of WeChat public account profile URLs
        output_format: Output format ('json' or 'csv')
        output_path: File path for output
        filter_days: Number of days to filter articles (default: 1)
        use_ai_vision: Enable AI vision recognition (default: False)
        ai_api_key: Claude API key for AI vision (optional)
        log_level: Logging level (default: 'INFO')
        log_file: Log file path (default: './logs/scraper.log')
        wechat_window_title: WeChat window title (default: '微信')
        file_transfer_name: File transfer assistant name (default: '文件传输助手')
        proxy_type: Proxy type ('transparent', 'mitmproxy', or 'fiddler', default: 'transparent')
        proxy_port: Proxy server port (default: 8080)
        mitmproxy_path: Path to mitmproxy installation (optional)
        target_process: Target process for transparent proxy (default: 'WeChatAppEx.exe')
        fiddler_proxy_port: Fiddler proxy port (deprecated, use proxy_port)
        scraper_timeout: HTTP request timeout in seconds (default: 30)
        scraper_max_retries: Maximum retry attempts (default: 3)
        scraper_retry_delay: Delay between retries in seconds (default: 2)
        user_agent: HTTP User-Agent header
    """
    input_urls: List[str]
    output_format: str = 'json'
    output_path: str = './output/articles.json'
    filter_days: int = 1
    use_ai_vision: bool = False
    ai_api_key: Optional[str] = None
    log_level: str = 'INFO'
    log_file: str = './logs/scraper.log'
    wechat_window_title: str = '微信'
    file_transfer_name: str = '文件传输助手'
    proxy_type: str = 'transparent'
    proxy_port: int = 8080
    mitmproxy_path: Optional[str] = None
    target_process: str = 'WeChatAppEx.exe'
    fiddler_proxy_port: int = 8888  # Deprecated
    scraper_timeout: int = 30
    scraper_max_retries: int = 3
    scraper_retry_delay: int = 2
    user_agent: str = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    s3_bucket: str = 'wechat-articles-xiaowely-us'
    s3_prefix: str = 'articles/'
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_region: str = 'us-east-1'
