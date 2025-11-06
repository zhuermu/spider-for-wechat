"""mitmproxy addon to parse WeChat article responses.

This addon intercepts responses from mp.weixin.qq.com/mp/profile_ext
and extracts article metadata from the HTML response.

Usage:
    mitmproxy --mode local:WeChatAppEx.exe -s src/addons/wechat_article_parser.py
"""

import json
import re
import html
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional
from mitmproxy import http, ctx


class WeChatArticleParser:
    """Parse WeChat public account article list from profile_ext responses."""
    
    def __init__(self):
        """Initialize the addon."""
        self.target_pattern = "mp.weixin.qq.com/mp/profile_ext"
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
        self.article_count = 0
    
    def load(self, loader):
        """Called when addon is loaded."""
        ctx.log.info("✓ WeChatArticleParser addon loaded")
        ctx.log.info(f"✓ Output directory: {self.output_dir.absolute()}")
    
    def response(self, flow: http.HTTPFlow) -> None:
        """Handle HTTP responses.
        
        Args:
            flow: HTTP flow object containing request and response
        """
        # Only process target URLs
        if self.target_pattern not in flow.request.pretty_url:
            return
        
        # Check if response is successful
        if flow.response.status_code != 200:
            ctx.log.warn(f"Non-200 response: {flow.response.status_code}")
            return
        
        ctx.log.info(f"✓ Intercepted WeChat profile_ext: {flow.request.pretty_url}")
        
        try:
            # Parse the response
            articles = self._parse_response(flow.response.text)
            
            if articles:
                self.article_count += len(articles)
                ctx.log.info(f"✓ Extracted {len(articles)} articles (total: {self.article_count})")
                
                # Save articles to file
                self._save_articles(articles, flow.request.pretty_url)
                
                # Print summary to console
                self._print_summary(articles)
            else:
                ctx.log.warn("No articles found in response")
                
        except Exception as e:
            ctx.log.error(f"Error parsing response: {e}")
    
    def _parse_response(self, html_content: str) -> List[Dict[str, Any]]:
        """Parse HTML response to extract article data.
        
        Args:
            html_content: HTML response content
            
        Returns:
            List of article dictionaries
        """
        articles = []
        
        # Extract msgList from the HTML
        msg_list = self._extract_msg_list(html_content)
        if not msg_list:
            ctx.log.warn("Could not extract msgList from HTML")
            return articles
        
        ctx.log.info(f"Found {len(msg_list)} messages in msgList")
        
        # Parse each message
        for msg in msg_list:
            try:
                # Check if this is a multi-article message
                if msg.get('app_msg_ext_info'):
                    # New format: app_msg_ext_info contains the article data
                    app_msg = msg.get('app_msg_ext_info', {})
                    
                    # Parse main article
                    article = self._parse_article_item(app_msg, msg.get('comm_msg_info', {}))
                    if article:
                        articles.append(article)
                    
                    # Parse multi-articles
                    multi_items = app_msg.get('multi_app_msg_item_list', [])
                    for item in multi_items:
                        article = self._parse_article_item(item, msg.get('comm_msg_info', {}))
                        if article:
                            articles.append(article)
                
                elif msg.get('is_multi') == 1:
                    # Old format: multi-article message
                    multi_items = msg.get('multi_app_msg_item_list', [])
                    for item in multi_items:
                        article = self._parse_article_item(item, {})
                        if article:
                            articles.append(article)
                else:
                    # Single article
                    article = self._parse_article_item(msg, {})
                    if article:
                        articles.append(article)
                        
            except Exception as e:
                ctx.log.error(f"Error parsing message: {e}")
                continue
        
        return articles
    
    def _extract_msg_list(self, html_content: str) -> Optional[List[Dict[str, Any]]]:
        """Extract and decode msgList from HTML.
        
        Args:
            html_content: HTML response content
            
        Returns:
            Decoded msgList as list of dictionaries
        """
        try:
            # Find msgList in the HTML
            # Pattern: var msgList = '...' or msgList: '...'
            patterns = [
                r'var\s+msgList\s*=\s*["\'](.+?)["\'];',
                r'msgList\s*:\s*["\'](.+?)["\']',
                r'"msgList"\s*:\s*"(.+?)"'
            ]
            
            encoded_json = None
            for pattern in patterns:
                match = re.search(pattern, html_content, re.DOTALL)
                if match:
                    encoded_json = match.group(1)
                    break
            
            if not encoded_json:
                ctx.log.warn("msgList not found in HTML")
                return None
            
            # Decode HTML entities (&quot; -> ", &amp; -> &, etc.)
            decoded_json = html.unescape(encoded_json)
            
            # Parse JSON
            msg_data = json.loads(decoded_json)
            
            # msgList can be a list or dict with 'list' key
            if isinstance(msg_data, dict):
                msg_list = msg_data.get('list', [])
            else:
                msg_list = msg_data
            
            return msg_list if isinstance(msg_list, list) else []
            
        except json.JSONDecodeError as e:
            ctx.log.error(f"Failed to decode msgList JSON: {e}")
            # Try to save the problematic JSON for debugging
            # 使用中国时区 (UTC+8)
            china_tz = timezone(timedelta(hours=8))
            now_china = datetime.now(china_tz)
            debug_file = self.output_dir / f"debug_json_{now_china.strftime('%Y%m%d_%H%M%S')}.txt"
            debug_file.write_text(encoded_json if encoded_json else "No JSON found")
            ctx.log.info(f"Saved debug JSON to: {debug_file}")
            return None
        except Exception as e:
            ctx.log.error(f"Error extracting msgList: {e}")
            return None
    
    def _parse_article_item(self, item: Dict[str, Any], comm_msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse a single article item.
        
        Args:
            item: Article item dictionary
            comm_msg: Common message info dictionary
            
        Returns:
            Parsed article dictionary or None
        """
        try:
            # Extract title
            title = item.get('title', '').strip()
            if not title:
                return None
            
            # Decode content_url (replace &amp; with &)
            content_url = item.get('content_url', item.get('link', ''))
            if content_url:
                content_url = html.unescape(content_url)
                # Ensure it's a full URL
                if content_url and not content_url.startswith('http'):
                    content_url = 'https://mp.weixin.qq.com' + content_url
            
            # Parse publish time
            # Try different timestamp fields
            publish_timestamp = (
                item.get('datetime') or 
                item.get('update_time') or 
                comm_msg.get('datetime') or 
                0
            )
            
            if publish_timestamp:
                try:
                    # 将时间戳转换为中国时区时间 (UTC+8)
                    china_tz = timezone(timedelta(hours=8))
                    publish_time = datetime.fromtimestamp(int(publish_timestamp), tz=china_tz)
                    publish_time_str = publish_time.strftime('%Y-%m-%d %H:%M:%S')
                except:
                    publish_time_str = str(publish_timestamp)
            else:
                publish_time_str = 'Unknown'
            
            # Extract other fields
            digest = item.get('digest', '').strip()
            cover = item.get('cover', '').strip()
            author = item.get('author', '').strip()
            source_url = item.get('source_url', '').strip()
            
            article = {
                'title': title,
                'url': content_url,
                'publish_time': publish_time_str,
                'digest': digest,
                'cover': cover,
                'author': author,
                'source_url': source_url
            }
            
            return article
            
        except Exception as e:
            ctx.log.error(f"Error parsing article item: {e}")
            return None
    
    def _save_articles(self, articles: List[Dict[str, Any]], source_url: str) -> None:
        """Save articles to JSON file.
        
        Args:
            articles: List of article dictionaries
            source_url: Source URL where articles were extracted from
        """
        try:
            # Extract biz parameter from URL as account identifier
            import re
            biz_match = re.search(r'__biz=([^&#]+)', source_url)
            account_id = biz_match.group(1) if biz_match else 'unknown'
            
            # Use China timezone for file naming and timestamps (UTC+8)
            china_tz = timezone(timedelta(hours=8))
            now_china = datetime.now(china_tz)
            date_str = now_china.strftime('%Y%m%d')
            output_file = self.output_dir / f"articles_{account_id}_{date_str}.json"
            
            data = {
                'source_url': source_url,
                'extracted_at': now_china.isoformat(),
                'article_count': len(articles),
                'articles': articles
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            ctx.log.info(f"✓ Saved {len(articles)} articles to: {output_file}")
            
        except Exception as e:
            ctx.log.error(f"Error saving articles: {e}")
    
    def _print_summary(self, articles: List[Dict[str, Any]]) -> None:
        """Print article summary to console.
        
        Args:
            articles: List of article dictionaries
        """
        print("\n" + "=" * 80)
        print(f"✓ Extracted {len(articles)} WeChat Articles")
        print("=" * 80)
        
        for i, article in enumerate(articles[:10], 1):  # Show first 10
            print(f"\n[{i}] {article['title']}")
            print(f"    Published: {article['publish_time']}")
            print(f"    URL: {article['url'][:80]}...")
            if article.get('author'):
                print(f"    Author: {article['author']}")
        
        if len(articles) > 10:
            print(f"\n... and {len(articles) - 10} more articles")
        
        print("\n" + "=" * 80 + "\n")


# Create addon instance
addons = [WeChatArticleParser()]
