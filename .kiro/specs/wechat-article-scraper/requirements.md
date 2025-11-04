# 需求文档

## 简介

本系统旨在自动化微信公众号历史文章的读取和提取，通过集成微信客户端、Fiddler抓包工具和网络爬虫技术，实现从多个公众号链接中批量提取文章标题、发布时间和链接地址的功能。

## 术语表

- **System**: 微信公众号文章读取系统
- **WeChat Client**: 微信桌面客户端应用程序
- **Fiddler**: Fiddler Classic HTTP抓包工具
- **File Transfer Assistant**: 微信文件传输助手
- **Profile URL**: 微信公众号历史文章页面链接，格式为 https://mp.weixin.qq.com/mp/profile_ext?action=home&__biz=...
- **Captured URL**: 通过Fiddler抓取到的包含完整参数的profile_ext接口地址
- **Article Metadata**: 文章元数据，包括标题、发布时间和链接地址
- **AI Vision Model**: Claude Sonnet 4.5 大模型，用于图像识别和坐标定位

## 需求

### 需求 1

**用户故事:** 作为用户，我希望能够输入多个公众号历史文章链接，以便批量处理多个公众号的文章数据

#### 验收标准

1. THE System SHALL 接受一个或多个微信公众号Profile URL作为输入
2. THE System SHALL 验证输入的URL格式符合 https://mp.weixin.qq.com/mp/profile_ext 前缀
3. THE System SHALL 存储所有有效的Profile URL供后续处理
4. THE System SHALL 在URL格式无效时向用户提供明确的错误提示

### 需求 2

**用户故事:** 作为用户，我希望系统能够自动控制微信客户端打开链接，以便无需手动操作

#### 验收标准

1. THE System SHALL 检测WeChat Client是否正在运行
2. WHEN 需要打开Profile URL时，THE System SHALL 自动将URL发送到File Transfer Assistant
3. THE System SHALL 自动在File Transfer Assistant中点击打开URL链接
4. WHEN 无法通过传统方法定位链接坐标时，THE System SHALL 调用AI Vision Model识别屏幕截图并获取链接坐标
5. THE System SHALL 在AI Vision Model不可用时使用备用的坐标定位方法

### 需求 3

**用户故事:** 作为用户，我希望系统能够自动从Fiddler中提取抓包数据，以便获取完整的API请求地址

#### 验收标准

1. THE System SHALL 检测Fiddler Classic是否正在运行
2. WHEN WeChat Client加载公众号历史文章页面时，THE System SHALL 监控Fiddler的抓包数据
3. THE System SHALL 识别并提取所有以 https://mp.weixin.qq.com/mp/profile_ext? 为前缀的Captured URL
4. THE System SHALL 保存Captured URL中的所有查询参数（包括认证token等）
5. THE System SHALL 在5秒内未检测到有效抓包数据时提示用户

### 需求 4

**用户故事:** 作为用户，我希望系统能够爬取文章数据并提取关键信息，以便获得结构化的文章列表

#### 验收标准

1. WHEN 获取到Captured URL后，THE System SHALL 发送HTTP请求获取文章列表数据
2. THE System SHALL 解析响应数据并提取每篇文章的标题、发布时间和链接地址
3. THE System SHALL 过滤出最近一天内发布的文章
4. THE System SHALL 处理分页数据以获取完整的文章列表
5. IF HTTP请求失败，THEN THE System SHALL 重试最多3次，每次间隔2秒

### 需求 5

**用户故事:** 作为用户，我希望系统能够输出清晰的文章列表，以便我可以查看和使用提取的数据

#### 验收标准

1. THE System SHALL 将提取的Article Metadata输出为结构化格式（JSON或CSV）
2. THE System SHALL 在输出中包含文章标题、完整的发布时间（精确到秒）和可访问的文章链接
3. THE System SHALL 按发布时间倒序排列文章列表
4. THE System SHALL 在控制台显示处理进度和统计信息（处理的公众号数量、提取的文章数量）
5. THE System SHALL 将输出结果保存到指定的文件路径

### 需求 6

**用户故事:** 作为用户，我希望系统能够处理异常情况，以便在出现问题时获得清晰的反馈

#### 验收标准

1. IF WeChat Client未运行，THEN THE System SHALL 提示用户启动微信
2. IF Fiddler未运行，THEN THE System SHALL 提示用户启动Fiddler Classic
3. IF 网络请求超时（超过30秒），THEN THE System SHALL 记录错误并继续处理下一个URL
4. THE System SHALL 记录所有错误和警告信息到日志文件
5. THE System SHALL 在处理完成后生成执行摘要报告，包括成功和失败的操作数量
