"""定时任务调度器 - 每天晚上12点执行微信公众号文章抓取."""

import time
import random
import schedule
from datetime import datetime, timezone, timedelta
from typing import List

from src.utils.logger import get_logger
from src.utils.config_loader import load_config
from src.services.wechat_controller import WeChatController
from src.services.article_aggregator import ArticleAggregator

log = get_logger("Scheduler")


class WeChatScheduler:
    """定时任务调度器，负责按计划执行文章抓取任务.
    
    Attributes:
        config: 系统配置对象
        controller: 微信控制器
        aggregator: 文章聚合器
    """
    
    def __init__(self, config_path: str = "config.yaml"):
        """初始化调度器.
        
        Args:
            config_path: 配置文件路径
        """
        self.config = load_config(config_path)
        self.controller = WeChatController(
            window_title=self.config.wechat_window_title,
            file_transfer_name=self.config.file_transfer_name
        )
        self.aggregator = ArticleAggregator(self.config)
        log.info("调度器初始化完成")
    
    def scrape_all_accounts(self) -> bool:
        """抓取所有配置的公众号文章.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # 使用中国时区 (UTC+8)
            china_tz = timezone(timedelta(hours=8))
            current_time = datetime.now(china_tz)
            
            log.info("=" * 80)
            log.info(f"开始执行定时任务 - {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
            log.info("=" * 80)
            
            # 确保微信已准备好
            if not self.controller.ensure_wechat_ready(max_retries=5):
                log.error("微信客户端未就绪，任务取消")
                return False
            
            urls = self.config.input_urls
            if not urls:
                log.warning("配置文件中没有公众号URL")
                return False
            
            log.info(f"共有 {len(urls)} 个公众号需要抓取")
            
            # 逐个打开公众号历史文章页面
            for i, url in enumerate(urls, 1):
                log.info(f"[{i}/{len(urls)}] 正在打开公众号: {url[:60]}...")
                
                # wait_after_send: 页面加载等待时间（15秒）
                success = self.controller.send_to_file_transfer(url, wait_after_send=15.0)
                
                if success:
                    log.info(f"✓ 成功打开第 {i} 个公众号")
                    # 额外等待mitmproxy抓取数据
                    log.info("等待数据抓取完成...")
                    time.sleep(10)
                else:
                    log.warning(f"✗ 打开第 {i} 个公众号失败")
                
                # 随机间隔时间（30~60秒），避免操作过快
                if i < len(urls):
                    wait_time = random.randint(30, 60)
                    log.info(f"等待 {wait_time} 秒后打开下一个公众号...")
                    time.sleep(wait_time)
            
            log.info("所有公众号页面已打开，等待数据抓取完成...")
            time.sleep(15)  # 额外等待时间确保所有数据都被抓取
            
            # 聚合并上传文章
            log.info("开始聚合文章数据...")
            success = self.aggregator.aggregate_and_upload()
            
            if success:
                log.info("✓ 定时任务执行成功")
            else:
                log.error("✗ 文章聚合或上传失败")
            
            return success
            
        except Exception as e:
            log.error(f"定时任务执行失败: {e}")
            import traceback
            log.debug(traceback.format_exc())
            return False
    
    def schedule_daily_task(self, time_str: str = "00:00"):
        """设置每天定时执行任务.
        
        Args:
            time_str: 执行时间，格式为 "HH:MM" (默认: "00:00" 即晚上12点)
        """
        schedule.every().day.at(time_str).do(self.scrape_all_accounts)
        log.info(f"已设置定时任务: 每天 {time_str} 执行文章抓取")
    
    def run_forever(self):
        """持续运行调度器，等待定时任务触发."""
        log.info("调度器开始运行，等待定时任务...")
        log.info("按 Ctrl+C 停止调度器")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # 每分钟检查一次
        except KeyboardInterrupt:
            log.info("调度器已停止")
            self.controller.close()
    
    def run_once(self):
        """立即执行一次任务（用于测试）."""
        log.info("立即执行任务（测试模式）")
        return self.scrape_all_accounts()
