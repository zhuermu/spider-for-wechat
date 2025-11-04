"""Execution result data model."""

from dataclasses import dataclass, field
from typing import List
from .article import Article


@dataclass
class ExecutionResult:
    """Stores the results of a scraping execution.
    
    Attributes:
        total_urls: Total number of URLs processed
        successful: Number of successfully processed URLs
        failed: Number of failed URLs
        articles: List of extracted articles
        errors: List of error messages
    """
    total_urls: int = 0
    successful: int = 0
    failed: int = 0
    articles: List[Article] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
