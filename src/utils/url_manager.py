"""URL管理类，用于管理和验证微信公众号URL列表。"""

from typing import List, Iterator, Optional
from .url_validator import validate_wechat_url, InvalidURLError


class URLManager:
    """
    URL列表管理器，支持添加、验证和遍历URL。
    """
    
    def __init__(self):
        """初始化URL管理器。"""
        self._urls: List[str] = []
        self._validation_errors: List[tuple[str, str]] = []
    
    def add_url(self, url: str, validate: bool = True) -> bool:
        """
        添加单个URL到列表。
        
        Args:
            url: 待添加的URL
            validate: 是否在添加前验证URL格式
            
        Returns:
            bool: 是否成功添加
            
        Raises:
            InvalidURLError: 当validate=True且URL格式无效时抛出
        """
        url = url.strip()
        
        if validate:
            try:
                validate_wechat_url(url)
            except InvalidURLError as e:
                self._validation_errors.append((url, str(e)))
                raise
        
        # 避免重复添加
        if url not in self._urls:
            self._urls.append(url)
            return True
        return False
    
    def add_urls(self, urls: List[str], validate: bool = True, 
                 skip_invalid: bool = False) -> tuple[int, int]:
        """
        批量添加URL到列表。
        
        Args:
            urls: URL列表
            validate: 是否验证URL格式
            skip_invalid: 是否跳过无效的URL（True时不抛出异常）
            
        Returns:
            tuple[int, int]: (成功添加的数量, 失败的数量)
            
        Raises:
            InvalidURLError: 当skip_invalid=False且遇到无效URL时抛出
        """
        success_count = 0
        failed_count = 0
        
        for url in urls:
            try:
                if self.add_url(url, validate=validate):
                    success_count += 1
            except InvalidURLError:
                failed_count += 1
                if not skip_invalid:
                    raise
        
        return success_count, failed_count
    
    def validate_all(self) -> bool:
        """
        验证所有已添加的URL。
        
        Returns:
            bool: 所有URL是否都有效
        """
        self._validation_errors.clear()
        all_valid = True
        
        for url in self._urls:
            try:
                validate_wechat_url(url)
            except InvalidURLError as e:
                self._validation_errors.append((url, str(e)))
                all_valid = False
        
        return all_valid
    
    def get_urls(self) -> List[str]:
        """
        获取所有URL列表。
        
        Returns:
            List[str]: URL列表的副本
        """
        return self._urls.copy()
    
    def get_validation_errors(self) -> List[tuple[str, str]]:
        """
        获取验证错误列表。
        
        Returns:
            List[tuple[str, str]]: (URL, 错误信息) 的列表
        """
        return self._validation_errors.copy()
    
    def clear(self):
        """清空所有URL和错误记录。"""
        self._urls.clear()
        self._validation_errors.clear()
    
    def remove_url(self, url: str) -> bool:
        """
        移除指定的URL。
        
        Args:
            url: 待移除的URL
            
        Returns:
            bool: 是否成功移除
        """
        try:
            self._urls.remove(url.strip())
            return True
        except ValueError:
            return False
    
    def count(self) -> int:
        """
        获取URL数量。
        
        Returns:
            int: URL总数
        """
        return len(self._urls)
    
    def is_empty(self) -> bool:
        """
        检查是否为空。
        
        Returns:
            bool: 是否没有URL
        """
        return len(self._urls) == 0
    
    def __iter__(self) -> Iterator[str]:
        """
        支持迭代遍历URL。
        
        Returns:
            Iterator[str]: URL迭代器
        """
        return iter(self._urls)
    
    def __len__(self) -> int:
        """
        支持len()函数。
        
        Returns:
            int: URL数量
        """
        return len(self._urls)
    
    def __contains__(self, url: str) -> bool:
        """
        支持in操作符。
        
        Args:
            url: 待检查的URL
            
        Returns:
            bool: URL是否在列表中
        """
        return url.strip() in self._urls
    
    def __repr__(self) -> str:
        """
        字符串表示。
        
        Returns:
            str: 对象的字符串表示
        """
        return f"URLManager(count={len(self._urls)}, errors={len(self._validation_errors)})"
