"""Article data model."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Article:
    """Represents a WeChat article with metadata.
    
    Attributes:
        title: Article title
        publish_time: Publication timestamp
        url: Article URL
        source_account: WeChat public account name (optional)
    """
    title: str
    publish_time: datetime
    url: str
    source_account: Optional[str] = None
