"""Configuration loader for the WeChat article scraper.

This module provides functionality to load configuration from YAML files,
environment variables, and provides default values with validation.
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional
import yaml

from src.models.config import Config


class ConfigError(Exception):
    """Exception raised for configuration errors."""
    pass


class ConfigLoader:
    """Loads and validates configuration from YAML files and environment variables."""
    
    DEFAULT_CONFIG = {
        'output': {
            'format': 'json',
            'path': './output/articles.json',
            'filter_days': 1,
        },
        'wechat': {
            'window_title': '微信',
            'file_transfer_name': '文件传输助手',
        },
        'proxy': {
            'type': 'transparent',
            'port': 8080,
            'mitmproxy_path': None,
            'target_process': 'WeChatAppEx.exe',
            'capture_filter': 'mp.weixin.qq.com',
        },
        'fiddler': {
            'proxy_port': 8888,
            'capture_filter': 'mp.weixin.qq.com',
        },
        'scraper': {
            'timeout': 30,
            'max_retries': 3,
            'retry_delay': 2,
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        },
        'ai_vision': {
            'enabled': False,
            'model': 'claude-sonnet-4.5',
        },
        'logging': {
            'level': 'INFO',
            'file': './logs/scraper.log',
        },
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize the configuration loader.
        
        Args:
            config_path: Path to the YAML configuration file (optional)
        """
        self.config_path = config_path
        self._config_data: Dict[str, Any] = {}
    
    def load(self, input_urls: Optional[list] = None) -> Config:
        """Load configuration from file, environment variables, and defaults.
        
        Args:
            input_urls: List of input URLs (optional, can be provided via config file)
            
        Returns:
            Config object with all configuration parameters
            
        Raises:
            ConfigError: If configuration is invalid or required parameters are missing
        """
        # Start with default configuration
        self._config_data = self._deep_merge(self.DEFAULT_CONFIG.copy(), {})
        
        # Load from YAML file if provided
        if self.config_path:
            file_config = self._load_yaml_file(self.config_path)
            self._config_data = self._deep_merge(self._config_data, file_config)
        
        # Override with environment variables
        self._load_environment_variables()
        
        # Build Config object
        config = self._build_config(input_urls)
        
        # Validate configuration
        self._validate_config(config)
        
        return config
    
    def _load_yaml_file(self, file_path: str) -> Dict[str, Any]:
        """Load configuration from a YAML file.
        
        Args:
            file_path: Path to the YAML file
            
        Returns:
            Dictionary containing configuration data
            
        Raises:
            ConfigError: If file cannot be read or parsed
        """
        path = Path(file_path)
        
        if not path.exists():
            raise ConfigError(f"Configuration file not found: {file_path}")
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                return data if data else {}
        except yaml.YAMLError as e:
            raise ConfigError(f"Failed to parse YAML file: {e}")
        except Exception as e:
            raise ConfigError(f"Failed to read configuration file: {e}")
    
    def _load_environment_variables(self):
        """Load configuration from environment variables.
        
        Environment variables override file configuration.
        Supported variables:
        - AI_API_KEY: Claude API key for AI vision
        - WECHAT_SCRAPER_LOG_LEVEL: Logging level
        - WECHAT_SCRAPER_OUTPUT_PATH: Output file path
        """
        # AI API key
        ai_api_key = os.getenv('AI_API_KEY')
        if ai_api_key:
            if 'ai_vision' not in self._config_data:
                self._config_data['ai_vision'] = {}
            self._config_data['ai_vision']['api_key'] = ai_api_key
        
        # Log level
        log_level = os.getenv('WECHAT_SCRAPER_LOG_LEVEL')
        if log_level:
            if 'logging' not in self._config_data:
                self._config_data['logging'] = {}
            self._config_data['logging']['level'] = log_level.upper()
        
        # Output path
        output_path = os.getenv('WECHAT_SCRAPER_OUTPUT_PATH')
        if output_path:
            if 'output' not in self._config_data:
                self._config_data['output'] = {}
            self._config_data['output']['path'] = output_path
    
    def _build_config(self, input_urls: Optional[list]) -> Config:
        """Build a Config object from the loaded configuration data.
        
        Args:
            input_urls: List of input URLs
            
        Returns:
            Config object
        """
        # Get input URLs from parameter or config file
        urls = input_urls or self._config_data.get('input_urls', [])
        
        # Extract configuration values with defaults
        output_cfg = self._config_data.get('output', {})
        wechat_cfg = self._config_data.get('wechat', {})
        proxy_cfg = self._config_data.get('proxy', {})
        fiddler_cfg = self._config_data.get('fiddler', {})
        scraper_cfg = self._config_data.get('scraper', {})
        ai_vision_cfg = self._config_data.get('ai_vision', {})
        logging_cfg = self._config_data.get('logging', {})
        s3_cfg = self._config_data.get('s3', {})
        
        # Get proxy settings (with backward compatibility)
        proxy_type = proxy_cfg.get('type', 'transparent')
        proxy_port = proxy_cfg.get('port', fiddler_cfg.get('proxy_port', 8080))
        mitmproxy_path = proxy_cfg.get('mitmproxy_path')
        target_process = proxy_cfg.get('target_process', 'WeChatAppEx.exe')
        
        return Config(
            input_urls=urls,
            output_format=output_cfg.get('format', 'json'),
            output_path=output_cfg.get('path', './output/articles.json'),
            filter_days=output_cfg.get('filter_days', 1),
            use_ai_vision=ai_vision_cfg.get('enabled', False),
            ai_api_key=ai_vision_cfg.get('api_key'),
            log_level=logging_cfg.get('level', 'INFO'),
            log_file=logging_cfg.get('file', './logs/scraper.log'),
            wechat_window_title=wechat_cfg.get('window_title', '微信'),
            file_transfer_name=wechat_cfg.get('file_transfer_name', '文件传输助手'),
            proxy_type=proxy_type,
            proxy_port=proxy_port,
            mitmproxy_path=mitmproxy_path,
            target_process=target_process,
            fiddler_proxy_port=fiddler_cfg.get('proxy_port', 8888),
            scraper_timeout=scraper_cfg.get('timeout', 30),
            scraper_max_retries=scraper_cfg.get('max_retries', 3),
            scraper_retry_delay=scraper_cfg.get('retry_delay', 2),
            user_agent=scraper_cfg.get('user_agent', 
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'),
            s3_bucket=s3_cfg.get('bucket', 'wechat-articles-xiaowely-us'),
            s3_prefix=s3_cfg.get('prefix', 'articles/'),
            aws_access_key_id=s3_cfg.get('aws_access_key_id'),
            aws_secret_access_key=s3_cfg.get('aws_secret_access_key'),
            aws_region=s3_cfg.get('region', 'us-east-1'),
        )
    
    def _validate_config(self, config: Config):
        """Validate the configuration.
        
        Args:
            config: Config object to validate
            
        Raises:
            ConfigError: If configuration is invalid
        """
        # Validate required parameters
        if not config.input_urls:
            raise ConfigError("No input URLs provided. Please provide URLs via command line or config file.")
        
        # Validate output format
        if config.output_format not in ['json', 'csv']:
            raise ConfigError(f"Invalid output format: {config.output_format}. Must be 'json' or 'csv'.")
        
        # Validate filter_days
        if config.filter_days < 0:
            raise ConfigError(f"Invalid filter_days: {config.filter_days}. Must be non-negative.")
        
        # Validate AI vision configuration
        if config.use_ai_vision and not config.ai_api_key:
            raise ConfigError("AI vision is enabled but no API key provided. Set AI_API_KEY environment variable.")
        
        # Validate log level
        valid_log_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if config.log_level.upper() not in valid_log_levels:
            raise ConfigError(f"Invalid log level: {config.log_level}. Must be one of {valid_log_levels}.")
        
        # Validate numeric parameters
        if config.proxy_port < 1 or config.proxy_port > 65535:
            raise ConfigError(f"Invalid proxy port: {config.proxy_port}. Must be between 1 and 65535.")
        
        if config.fiddler_proxy_port < 1 or config.fiddler_proxy_port > 65535:
            raise ConfigError(f"Invalid Fiddler proxy port: {config.fiddler_proxy_port}. Must be between 1 and 65535.")
        
        if config.scraper_timeout <= 0:
            raise ConfigError(f"Invalid scraper timeout: {config.scraper_timeout}. Must be positive.")
        
        if config.scraper_max_retries < 0:
            raise ConfigError(f"Invalid max retries: {config.scraper_max_retries}. Must be non-negative.")
        
        if config.scraper_retry_delay < 0:
            raise ConfigError(f"Invalid retry delay: {config.scraper_retry_delay}. Must be non-negative.")
    
    def _deep_merge(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Deep merge two dictionaries.
        
        Args:
            base: Base dictionary
            override: Dictionary with values to override
            
        Returns:
            Merged dictionary
        """
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        
        return result


def load_config(config_path: Optional[str] = None, input_urls: Optional[list] = None) -> Config:
    """Convenience function to load configuration.
    
    Args:
        config_path: Path to YAML configuration file (optional)
        input_urls: List of input URLs (optional)
        
    Returns:
        Config object
        
    Raises:
        ConfigError: If configuration is invalid
    """
    loader = ConfigLoader(config_path)
    return loader.load(input_urls)
