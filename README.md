# 微信公众号文章抓取工具

基于 mitmproxy 的微信公众号历史文章自动提取工具，支持手动抓取和定时任务两种模式。

## 功能

- 🔍 **手动抓取** - 实时拦截微信访问公众号历史文章页面
- ⏰ **定时任务** - 每天自动执行，抓取多个公众号
- 🕒 **时间过滤** - 只保留最近N天内发布的文章
- ☁️ **S3上传** - 整合多个公众号并上传到AWS S3
- 📊 **智能解析** - 支持单图文和多图文消息

## 快速开始

### 前置要求

- Python 3.7+
- 微信桌面版（Windows）
- 管理员权限（透明代理需要）

### 安装

```bash
pip install -r requirements.txt
```

## 使用方式

### 方式1：手动抓取（实时）

适合临时抓取某个公众号的场景。

```bash
# 1. 启动解析器
start_wechat_parser.bat

# 2. 在微信中操作
# - 找到公众号历史文章链接
# - 发送到"文件传输助手"
# - 点击链接打开

# 3. 查看结果
dir output\articles_*.json
```

### 方式2：定时任务（自动）

适合每天定时收集多个公众号的场景。

```bash
# 1. 配置AWS凭证（四种方式任选其一）

# 方式A：在config.yaml中配置（推荐）
# 编辑 config.yaml，添加：
# s3:
#   aws_access_key_id: "your_key"
#   aws_secret_access_key: "your_secret"

# 方式B：使用配置工具
python setup_aws_config.py

# 方式C：使用环境变量（PowerShell）
$env:AWS_ACCESS_KEY_ID = "your_key"
$env:AWS_SECRET_ACCESS_KEY = "your_secret"

# 方式D：使用AWS CLI
aws configure

# 2. 编辑 config.yaml
input_urls:
  - "https://mp.weixin.qq.com/mp/profile_ext?action=home&__biz=..."
  - "https://mp.weixin.qq.com/mp/profile_ext?action=home&__biz=..."

output:
  filter_days: 1  # 只抓取最近1天

s3:
  bucket: "your-bucket-name"

scheduler:
  time: "00:00"  # 每天晚上12点

# 3. 测试运行
python scheduled_scraper.py --run-once

# 4. 启动定时任务
start_scheduled_scraper.bat
```

## 配置文件

`config.yaml` 主要配置项：

```yaml
# 公众号URL列表
input_urls:
  - "公众号1的历史文章URL"
  - "公众号2的历史文章URL"

# 输出设置
output:
  filter_days: 1  # 只保留最近N天的文章

# S3设置（定时任务用）
s3:
  bucket: "your-bucket-name"
  prefix: "articles/"

# 调度器设置
scheduler:
  enabled: true
  time: "00:00"  # 执行时间（HH:MM格式）
```

## 输出格式

```json
{
  "source_url": "https://mp.weixin.qq.com/mp/profile_ext?...",
  "extracted_at": "2025-11-03T20:30:00",
  "article_count": 10,
  "articles": [
    {
      "title": "文章标题",
      "url": "https://mp.weixin.qq.com/s?__biz=...",
      "publish_time": "2025-11-03 10:30:00",
      "digest": "文章摘要",
      "cover": "封面图片URL",
      "author": "作者名"
    }
  ]
}
```

## 常用命令

### 手动抓取

```bash
# 启动解析器
start_wechat_parser.bat

# 或使用Python
python run_wechat_parser.py

# 直接运行mitmproxy
mitmdump --mode local:WeChatAppEx.exe -s src/addons/wechat_article_parser.py
```

### 定时任务

```bash
# 立即执行一次（测试）
python scheduled_scraper.py --run-once

# 自定义执行时间
python scheduled_scraper.py --time "08:00"

# 查看日志
type logs\scraper.log
```

## 项目结构

```
spider-wechat/
├── src/
│   ├── addons/
│   │   └── wechat_article_parser.py      # mitmproxy文章解析器
│   ├── services/
│   │   ├── scheduler.py                  # 定时任务调度器
│   │   ├── article_aggregator.py         # 文章聚合和S3上传
│   │   └── wechat_controller.py          # 微信客户端控制
│   └── utils/
│       ├── logger.py                     # 日志工具
│       └── config_loader.py              # 配置加载器
├── output/                               # 输出目录
│   ├── articles_*.json                   # 原始抓取数据
│   └── aggregated_articles_*.json        # 聚合数据（定时任务）
├── config.yaml                           # 配置文件
├── requirements.txt                      # Python依赖
├── start_wechat_parser.bat              # 手动抓取启动脚本
├── start_scheduled_scraper.bat          # 定时任务启动脚本
└── README.md                            # 本文件
```

## 常见问题

**Q: 没有拦截到数据？**  
A: 确认mitmproxy正常运行，在微信内置浏览器中打开公众号链接

**Q: 如何修改定时任务执行时间？**  
A: 编辑 `config.yaml` 中的 `scheduler.time` 或使用 `--time` 参数

**Q: 如何修改文章过滤天数？**  
A: 编辑 `config.yaml` 中的 `output.filter_days`

**Q: S3上传失败怎么办？**  
A: 检查AWS凭证配置，即使上传失败数据也会保存到本地

**Q: 微信客户端未运行？**  
A: 定时任务会自动重试5次，每次等待10秒

## 工作原理

### 手动抓取流程

```
微信客户端 → mitmproxy拦截 → 解析文章数据 → 保存JSON
```

### 定时任务流程

```
定时触发 → 检查微信 → 打开公众号 → 抓取文章 
→ 时间过滤 → 整合数据 → 保存本地 + 上传S3
```

## 技术栈

- **mitmproxy** - HTTPS流量拦截
- **pywinauto** - Windows UI自动化
- **schedule** - 定时任务调度
- **boto3** - AWS S3客户端
- **loguru** - 日志记录

## 注意事项

1. **微信客户端必须运行** - 定时任务执行时需要微信在线
2. **mitmproxy必须运行** - 使用透明代理模式拦截流量
3. **需要管理员权限** - 透明代理需要
4. **网络连接** - 需要稳定的网络连接

## 许可证

MIT License
