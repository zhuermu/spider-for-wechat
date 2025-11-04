"""URL validation utilities for WeChat public account URLs."""

import re
from typing import Optional
from urllib.parse import urlparse, parse_qs


class InvalidURLError(Exception):
    """Exception raised when a URL is invalid."""
    pass


def validate_wechat_url(url: str) -> bool:
    """
    验证URL是否符合微信公众号profile_ext格式。
    
    Args:
        url: 待验证的URL字符串
        
    Returns:
        bool: URL格式是否有效
        
    Raises:
        InvalidURLError: 当URL格式无效时抛出异常
    """
    if not url or not isinstance(url, str):
        raise InvalidURLError("URL不能为空且必须是字符串类型")
    
    url = url.strip()
    
    # 检查URL是否以正确的前缀开始
    expected_prefix = "https://mp.weixin.qq.com/mp/profile_ext"
    if not url.startswith(expected_prefix):
        raise InvalidURLError(
            f"URL必须以 {expected_prefix} 开头，当前URL: {url[:50]}..."
        )
    
    # 解析URL
    try:
        parsed = urlparse(url)
    except Exception as e:
        raise InvalidURLError(f"URL解析失败: {str(e)}")
    
    # 验证域名
    if parsed.netloc != "mp.weixin.qq.com":
        raise InvalidURLError(f"域名必须是 mp.weixin.qq.com，当前域名: {parsed.netloc}")
    
    # 验证路径
    if parsed.path != "/mp/profile_ext":
        raise InvalidURLError(f"路径必须是 /mp/profile_ext，当前路径: {parsed.path}")
    
    # 验证必需的查询参数
    query_params = parse_qs(parsed.query)
    
    # 检查是否包含__biz参数（公众号标识）
    if "__biz" not in query_params:
        raise InvalidURLError("URL缺少必需的参数 __biz（公众号标识）")
    
    return True


def is_valid_wechat_url(url: str) -> bool:
    """
    检查URL是否有效，不抛出异常。
    
    Args:
        url: 待验证的URL字符串
        
    Returns:
        bool: URL是否有效
    """
    try:
        return validate_wechat_url(url)
    except InvalidURLError:
        return False
