@echo off
REM 启动微信公众号文章定时抓取工具
REM 每天晚上12点自动执行

echo ========================================
echo 微信公众号文章定时抓取工具
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.7+
    pause
    exit /b 1
)

REM 检查配置文件
if not exist "config.yaml" (
    echo [错误] 未找到config.yaml配置文件
    echo 请从config.yaml.template复制并配置
    pause
    exit /b 1
)

REM 启动定时任务
echo [信息] 启动定时任务调度器...
echo [信息] 将在每天晚上12点自动执行文章抓取
echo [信息] 按 Ctrl+C 停止程序
echo.

python scheduled_scraper.py

pause
