"""定时任务启动脚本 - 每天晚上12点自动抓取微信公众号文章."""

import sys
import argparse
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from src.services.scheduler import WeChatScheduler
from src.utils.logger import get_logger

log = get_logger("Main")


def main():
    """主函数."""
    parser = argparse.ArgumentParser(
        description="微信公众号文章定时抓取工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 启动定时任务（每天晚上12点执行）
  python scheduled_scraper.py
  
  # 自定义执行时间（每天早上8点）
  python scheduled_scraper.py --time "08:00"
  
  # 立即执行一次（测试模式）
  python scheduled_scraper.py --run-once
  
  # 指定配置文件
  python scheduled_scraper.py --config custom_config.yaml
        """
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default='config.yaml',
        help='配置文件路径 (默认: config.yaml)'
    )
    
    parser.add_argument(
        '--time',
        type=str,
        default='08:00',
        help='每天执行时间，格式为 HH:MM (默认: 00:00 即晚上12点)'
    )
    
    parser.add_argument(
        '--run-once',
        action='store_true',
        help='立即执行一次任务（测试模式）'
    )
    
    args = parser.parse_args()
    
    try:
        # 初始化调度器
        log.info("=" * 80)
        log.info("微信公众号文章定时抓取工具")
        log.info("=" * 80)
        
        scheduler = WeChatScheduler(config_path=args.config)
        
        if args.run_once:
            # 测试模式：立即执行一次
            log.info("测试模式：立即执行任务")
            success = scheduler.run_once()
            sys.exit(0 if success else 1)
        else:
            # 正常模式：设置定时任务
            scheduler.schedule_daily_task(time_str=args.time)
            scheduler.run_forever()
            
    except KeyboardInterrupt:
        log.info("\n程序已停止")
        sys.exit(0)
    except Exception as e:
        log.error(f"程序异常退出: {e}")
        import traceback
        log.debug(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()
