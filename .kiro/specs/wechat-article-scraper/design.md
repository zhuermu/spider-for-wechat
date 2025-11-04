# 设计文档

## 概述

微信公众号文章读取系统是一个自动化工具，通过集成Windows自动化、HTTP抓包和网络爬虫技术，实现批量提取微信公众号历史文章的元数据。系统采用模块化设计，支持可选的AI视觉识别能力，确保在不同环境下的稳定运行。

## 架构

系统采用分层架构，包含以下核心层：

### 1. 应用层 (Application Layer)
- 命令行接口 (CLI)
- 配置管理
- 日志记录

### 2. 业务逻辑层 (Business Logic Layer)
- 工作流编排器 (Workflow Orchestrator)
- URL管理器
- 数据提取器

### 3. 集成层 (Integration Layer)
- 微信客户端控制器
- Fiddler抓包监听器
- HTTP爬虫客户端
- AI视觉识别服务（可选）

### 4. 数据层 (Data Layer)
- 文章数据模型
- 输出格式化器

### 架构图

```mermaid
graph TB
    CLI[命令行接口] --> Orchestrator[工作流编排器]
    Orchestrator --> URLManager[URL管理器]
    Orchestrator --> WeChatController[微信控制器]
    Orchestrator --> FiddlerListener[Fiddler监听器]
    Orchestrator --> Scraper[HTTP爬虫]
    
    WeChatController --> UIAutomation[UI自动化]
    WeChatController --> AIVision[AI视觉识别]
    
    FiddlerListener --> ProxyAPI[Fiddler API]
    
    Scraper --> DataExtractor[数据提取器]
    DataExtractor --> OutputFormatter[输出格式化器]
    
    OutputFormatter --> FileWriter[文件写入]
```

## 组件和接口

### 1. 命令行接口 (CLI)

**职责**: 接收用户输入，启动工作流，显示进度和结果

**接口**:
```python
class CLI:
    def parse_arguments() -> Config
    def display_progress(current: int, total: int, message: str)
    def display_results(articles: List[Article])
    def display_error(error: Exception)
```

### 2. 工作流编排器 (WorkflowOrchestrator)

**职责**: 协调各个组件，执行完整的文章提取流程

**接口**:
```python
class WorkflowOrchestrator:
    def __init__(config: Config)
    def execute(urls: List[str]) -> ExecutionResult
    def process_single_url(url: str) -> List[Article]
    def generate_summary() -> ExecutionSummary
```

**工作流程**:
1. 验证前置条件（微信和Fiddler运行状态）
2. 遍历每个公众号URL
3. 发送URL到文件传输助手
4. 自动点击打开链接
5. 监听Fiddler抓包
6. 爬取文章数据
7. 汇总并输出结果

### 3. 微信客户端控制器 (WeChatController)

**职责**: 自动化控制微信客户端操作

**接口**:
```python
class WeChatController:
    def is_running() -> bool
    def send_to_file_transfer(url: str) -> bool
    def click_link(url: str) -> bool
    def find_link_coordinates(url: str) -> Tuple[int, int]
    def take_screenshot() -> Image
```

**实现方案**:
- 使用 `pywinauto` 或 `pyautogui` 进行Windows UI自动化
- 通过窗口标题定位微信主窗口
- 使用剪贴板发送消息到文件传输助手
- 优先使用OCR或图像识别定位链接
- 备用方案：调用AI视觉识别API

### 4. AI视觉识别服务 (AIVisionService)

**职责**: 使用Claude Sonnet 4.5识别屏幕截图中的链接坐标

**接口**:
```python
class AIVisionService:
    def __init__(api_key: str, model: str = "claude-sonnet-4.5")
    def locate_link_in_screenshot(image: Image, url_pattern: str) -> Tuple[int, int]
    def is_available() -> bool
```

**实现细节**:
- 仅在传统方法失败时调用
- 发送屏幕截图和目标URL模式
- 解析模型返回的坐标信息
- 处理API调用失败的情况

### 5. Fiddler监听器 (FiddlerListener)

**职责**: 监控Fiddler抓包数据，提取目标URL

**接口**:
```python
class FiddlerListener:
    def is_fiddler_running() -> bool
    def start_monitoring()
    def stop_monitoring()
    def get_captured_urls(pattern: str, timeout: int = 5) -> List[str]
```

**实现方案**:
- 使用Fiddler的.NET API或通过SAZ文件读取
- 备用方案：监控Fiddler日志文件或使用mitmproxy
- 过滤URL前缀: `https://mp.weixin.qq.com/mp/profile_ext?`
- 提取完整的查询参数（包括认证token）

### 6. HTTP爬虫客户端 (ScraperClient)

**职责**: 发送HTTP请求，获取文章列表数据

**接口**:
```python
class ScraperClient:
    def __init__(headers: Dict[str, str])
    def fetch_articles(url: str, max_retries: int = 3) -> Response
    def parse_response(response: Response) -> List[Article]
```

**实现细节**:
- 使用 `requests` 库发送GET请求
- 模拟微信浏览器的User-Agent
- 处理分页逻辑（如果存在）
- 实现重试机制（最多3次，间隔2秒）
- 超时设置：30秒

### 7. 数据提取器 (DataExtractor)

**职责**: 从响应数据中提取文章元数据

**接口**:
```python
class DataExtractor:
    def extract_articles(html_or_json: str) -> List[Article]
    def filter_by_date(articles: List[Article], days: int = 1) -> List[Article]
    def sort_by_publish_time(articles: List[Article]) -> List[Article]
```

**提取逻辑**:
- 解析JSON响应或HTML内容
- 提取字段：标题、发布时间、文章链接
- 时间过滤：保留最近1天的文章
- 按发布时间倒序排序

### 8. 输出格式化器 (OutputFormatter)

**职责**: 将文章数据格式化为指定格式

**接口**:
```python
class OutputFormatter:
    def to_json(articles: List[Article]) -> str
    def to_csv(articles: List[Article]) -> str
    def to_console(articles: List[Article]) -> str
    def save_to_file(data: str, filepath: str)
```

## 数据模型

### Article
```python
@dataclass
class Article:
    title: str
    publish_time: datetime
    url: str
    source_account: str  # 公众号名称（可选）
```

### Config
```python
@dataclass
class Config:
    input_urls: List[str]
    output_format: str  # 'json' | 'csv'
    output_path: str
    filter_days: int = 1
    use_ai_vision: bool = False
    ai_api_key: Optional[str] = None
    log_level: str = 'INFO'
```

### ExecutionResult
```python
@dataclass
class ExecutionResult:
    total_urls: int
    successful: int
    failed: int
    articles: List[Article]
    errors: List[str]
```

## 错误处理

### 1. 前置条件检查
- 微信未运行：提示用户启动微信，等待10秒后重试
- Fiddler未运行：提示用户启动Fiddler，等待10秒后重试

### 2. 自动化操作失败
- 无法定位文件传输助手：记录错误，跳过当前URL
- 无法点击链接：尝试AI视觉识别，失败后跳过

### 3. 网络请求失败
- 连接超时：重试3次，每次间隔2秒
- HTTP错误（4xx/5xx）：记录错误，跳过当前URL
- 解析失败：记录原始响应，跳过当前URL

### 4. 数据提取失败
- 无文章数据：记录警告，返回空列表
- 时间解析失败：使用当前时间作为默认值

### 错误日志格式
```
[TIMESTAMP] [LEVEL] [COMPONENT] Message
例如: [2025-11-03 10:30:45] [ERROR] [WeChatController] Failed to locate link coordinates for URL: https://...
```

## 测试策略

### 1. 单元测试
- 测试每个组件的核心方法
- 使用mock对象模拟外部依赖（微信、Fiddler、HTTP请求）
- 覆盖率目标：80%

**关键测试用例**:
- URL验证逻辑
- 数据提取和过滤
- 错误处理机制
- 输出格式化

### 2. 集成测试
- 测试组件间的交互
- 使用测试数据模拟完整工作流
- 验证端到端流程

**测试场景**:
- 单个URL的完整处理流程
- 多个URL的批量处理
- 异常情况下的降级处理

### 3. 手动测试
- 在真实环境中测试微信和Fiddler集成
- 验证AI视觉识别的准确性
- 测试不同公众号的兼容性

### 4. 性能测试
- 测试处理10个URL的总耗时
- 监控内存使用情况
- 验证并发处理的稳定性

## 技术栈

### 核心依赖
- **Python 3.8+**: 主要开发语言
- **pywinauto / pyautogui**: Windows UI自动化
- **requests**: HTTP客户端
- **beautifulsoup4 / lxml**: HTML解析
- **anthropic**: Claude API客户端（可选）

### 开发工具
- **pytest**: 单元测试框架
- **black**: 代码格式化
- **mypy**: 类型检查
- **loguru**: 日志管理

## 部署和配置

### 配置文件 (config.yaml)
```yaml
wechat:
  window_title: "微信"
  file_transfer_name: "文件传输助手"

fiddler:
  proxy_port: 8888
  capture_filter: "mp.weixin.qq.com"

scraper:
  timeout: 30
  max_retries: 3
  retry_delay: 2
  user_agent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

ai_vision:
  enabled: false
  model: "claude-sonnet-4.5"
  api_key: "${AI_API_KEY}"

output:
  format: "json"
  path: "./output/articles.json"
  filter_days: 1

logging:
  level: "INFO"
  file: "./logs/scraper.log"
```

### 环境变量
- `AI_API_KEY`: Claude API密钥（如果启用AI视觉识别）

### 运行要求
- Windows 10/11
- 微信桌面版
- Fiddler Classic
- Python 3.8+

## 安全考虑

1. **凭证管理**: API密钥通过环境变量传递，不硬编码
2. **数据隐私**: 不存储用户的微信聊天内容，仅处理公开的公众号文章
3. **网络安全**: 验证HTTPS证书，防止中间人攻击
4. **速率限制**: 控制请求频率，避免被微信服务器封禁

## 扩展性

### 未来可能的增强
1. 支持多线程并发处理多个URL
2. 添加GUI界面
3. 支持更多输出格式（Excel、数据库）
4. 集成更多公众号平台（如头条号、知乎专栏）
5. 添加文章内容全文抓取功能
6. 实现定时任务和增量更新
