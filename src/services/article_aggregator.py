"""文章聚合器 - 整合多个公众号的文章并上传到S3."""

import json
import boto3
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any

from src.utils.logger import get_logger
from src.models.config import Config

log = get_logger("ArticleAggregator")


class ArticleAggregator:
    """文章聚合器，负责过滤、整合和上传文章数据.
    
    Attributes:
        config: 系统配置对象
        output_dir: 输出目录路径
        s3_client: AWS S3客户端
    """
    
    def __init__(self, config: Config):
        """初始化聚合器.
        
        Args:
            config: 系统配置对象
        """
        self.config = config
        self.output_dir = Path("output")
        self.s3_client = None
        
        # 初始化S3客户端
        try:
            # 如果配置中有AWS凭证，使用配置中的凭证
            if config.aws_access_key_id and config.aws_secret_access_key:
                log.info("使用配置文件中的AWS凭证")
                self.s3_client = boto3.client(
                    's3',
                    aws_access_key_id=config.aws_access_key_id,
                    aws_secret_access_key=config.aws_secret_access_key,
                    region_name=config.aws_region
                )
            else:
                # 否则使用默认凭证链（环境变量、配置文件等）
                log.info("使用默认AWS凭证链（环境变量或~/.aws/配置文件）")
                self.s3_client = boto3.client('s3', region_name=config.aws_region)
            
            log.info("S3客户端初始化成功")
        except Exception as e:
            log.warning(f"S3客户端初始化失败: {e}")
            log.warning("将只保存到本地文件")
    
    def filter_today_articles(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """过滤出从前一天晚上11点到当前时间发布的文章（北京时间）.
        
        筛选范围：昨天23:00 到 现在
        
        Args:
            articles: 文章列表
            
        Returns:
            过滤后的文章列表
        """
        if not articles:
            return []
        
        # 使用北京时间（UTC+8）
        from datetime import timezone
        beijing_tz = timezone(timedelta(hours=8))
        now_beijing = datetime.now(beijing_tz)
        
        # 筛选范围：前一天晚上11点到现在
        yesterday = now_beijing - timedelta(days=1)
        filter_start = yesterday.replace(hour=23, minute=0, second=0, microsecond=0)
        filter_end = now_beijing  # 截止到当前时间
        
        log.info(f"筛选文章发布时间范围: {filter_start.strftime('%Y-%m-%d %H:%M')} 到 {filter_end.strftime('%Y-%m-%d %H:%M')} (北京时间)")
        
        filtered = []
        for article in articles:
            try:
                publish_time_str = article.get('publish_time', '')
                
                # 跳过无效时间
                if not publish_time_str or publish_time_str == 'Unknown':
                    log.debug(f"跳过无效时间的文章: {article.get('title', 'Unknown')}")
                    continue
                
                # 解析发布时间（假设是北京时间）
                try:
                    publish_time = datetime.strptime(publish_time_str, '%Y-%m-%d %H:%M:%S')
                    # 添加北京时区信息
                    publish_time = publish_time.replace(tzinfo=beijing_tz)
                except ValueError:
                    # 尝试其他格式
                    try:
                        publish_time = datetime.fromisoformat(publish_time_str)
                        if publish_time.tzinfo is None:
                            publish_time = publish_time.replace(tzinfo=beijing_tz)
                    except:
                        log.debug(f"无法解析时间格式: {publish_time_str}")
                        continue
                
                # 检查是否在时间范围内（昨天23:00到现在）
                if filter_start <= publish_time <= filter_end:
                    filtered.append(article)
                    log.debug(f"✓ 符合条件的文章: {article.get('title', 'Unknown')[:30]}... ({publish_time_str})")
                else:
                    log.debug(f"✗ 不符合条件的文章: {article.get('title', 'Unknown')[:30]}... ({publish_time_str})")
                    
            except Exception as e:
                log.error(f"过滤文章时出错: {e}")
                continue
        
        log.info(f"过滤完成: {len(articles)} 篇文章 -> {len(filtered)} 篇符合条件的文章")
        return filtered
    
    def collect_today_articles(self) -> List[Dict[str, Any]]:
        """收集output目录下今天抓取的文章（按文件名日期判断）.
        
        Returns:
            今天抓取的所有文章列表
        """
        all_articles = []
        
        if not self.output_dir.exists():
            log.warning(f"输出目录不存在: {self.output_dir}")
            return all_articles
        
        # 今天的日期（使用中国时区 UTC+8）
        from datetime import timezone, timedelta
        china_tz = timezone(timedelta(hours=8))
        today_str = datetime.now(china_tz).strftime('%Y%m%d')
        
        # 查找今天的文章文件：articles_*_YYYYMMDD.json
        pattern = f"articles_*_{today_str}.json"
        json_files = list(self.output_dir.glob(pattern))
        
        if not json_files:
            log.warning(f"未找到今天的文章文件（{today_str}）")
            return all_articles
        
        log.info(f"找到 {len(json_files)} 个今天的文章文件")
        
        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                articles = data.get('articles', [])
                source_url = data.get('source_url', 'Unknown')
                
                # 从文件名提取公众号ID
                import re
                filename = json_file.stem  # articles_MzA3MzI4MjgzMw_20251104
                match = re.match(r'articles_([^_]+)_\d{8}', filename)
                account_id = match.group(1) if match else 'unknown'
                
                # 为每篇文章添加来源信息
                for article in articles:
                    article['source_profile_url'] = source_url
                    article['extracted_at'] = data.get('extracted_at', '')
                    article['account_id'] = account_id  # 添加公众号ID
                
                all_articles.extend(articles)
                log.info(f"从 {json_file.name} 收集了 {len(articles)} 篇文章")
                
            except Exception as e:
                log.error(f"读取文件失败 {json_file}: {e}")
                continue
        
        log.info(f"总共收集了 {len(all_articles)} 篇今天抓取的文章")
        return all_articles
    
    def aggregate_and_upload(self) -> bool:
        """聚合当天发布的文章并上传到S3.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # 收集今天抓取的所有文章
            all_articles = self.collect_today_articles()
            
            if not all_articles:
                log.warning("没有今天抓取的文章")
                return False
            
            # 过滤出当天发布的文章
            today_articles = self.filter_today_articles(all_articles)
            
            if not today_articles:
                log.warning("没有找到当天发布的文章")
                return False
            
            # 按发布时间排序（最新的在前）
            today_articles.sort(
                key=lambda x: x.get('publish_time', ''),
                reverse=True
            )
            
            # 按公众号分组统计
            from collections import defaultdict
            account_stats = defaultdict(int)
            for article in today_articles:
                account_id = article.get('account_id', 'unknown')
                account_stats[account_id] += 1
            
            log.info(f"各公众号当天发布的文章数: {dict(account_stats)}")
            
            # 准备聚合数据
            from datetime import timezone
            beijing_tz = timezone(timedelta(hours=8))
            now_beijing = datetime.now(beijing_tz)
            today_date = now_beijing.strftime('%Y-%m-%d')
            
            aggregated_data = {
                'aggregated_at': now_beijing.isoformat(),
                'date': today_date,  # 当天的日期
                'timezone': 'Asia/Shanghai',
                'total_articles': len(today_articles),
                'accounts_count': len(account_stats),
                'account_stats': dict(account_stats),
                'articles': today_articles
            }
            
            # 生成文件名（使用当天的日期）
            today_str = now_beijing.strftime('%Y%m%d')
            filename = f"daily_articles_{today_str}.json"
            
            # 保存到本地
            local_path = self.output_dir / filename
            with open(local_path, 'w', encoding='utf-8') as f:
                json.dump(aggregated_data, f, ensure_ascii=False, indent=2)
            
            log.info(f"✓ 聚合数据已保存到本地: {local_path}")
            log.info(f"✓ 当天({today_date})共 {len(today_articles)} 篇文章，来自 {len(account_stats)} 个公众号")
            
            # 上传到S3
            if self.s3_client:
                success = self._upload_to_s3(aggregated_data, filename)
                if success:
                    log.info("✓ 文章数据已成功上传到S3")
                    return True
                else:
                    log.error("✗ S3上传失败，但本地文件已保存")
                    return False
            else:
                log.warning("S3客户端未初始化，仅保存到本地")
                return True
                
        except Exception as e:
            log.error(f"聚合和上传失败: {e}")
            import traceback
            log.debug(traceback.format_exc())
            return False
    
    def _upload_to_s3(self, data: Dict[str, Any], filename: str) -> bool:
        """上传数据到S3.
        
        Args:
            data: 要上传的数据
            filename: S3中的文件名
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # 从配置获取S3桶名称，如果没有配置则使用默认值
            bucket_name = getattr(self.config, 's3_bucket', 'wechat-articles-xiaowely-us')
            s3_prefix = getattr(self.config, 's3_prefix', 'articles/')
            
            # 构建S3 key
            s3_key = f"{s3_prefix}{filename}"
            
            # 转换为JSON字符串
            json_data = json.dumps(data, ensure_ascii=False, indent=2)
            
            log.info(f"准备上传到 s3://{bucket_name}/{s3_key}")
            
            # 上传到S3
            response = self.s3_client.put_object(
                Bucket=bucket_name,
                Key=s3_key,
                Body=json_data.encode('utf-8'),
                ContentType='application/json; charset=utf-8',
                Metadata={
                    'aggregated_at': data.get('aggregated_at', ''),
                    'total_articles': str(data.get('total_articles', 0)),
                    'date': data.get('date', '')
                }
            )
            
            log.info(f"✓ 已成功上传到 s3://{bucket_name}/{s3_key}")
            log.info(f"✓ ETag: {response.get('ETag', 'N/A')}")
            return True
            
        except Exception as e:
            log.error(f"S3上传失败: {e}")
            import traceback
            log.debug(traceback.format_exc())
            return False
