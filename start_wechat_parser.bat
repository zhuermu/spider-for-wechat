@echo off
REM Start mitmproxy with WeChat article parser addon

echo ========================================
echo WeChat Article Parser
echo ========================================
echo.
echo This will start mitmproxy to intercept WeChat traffic
echo and parse article data from profile_ext responses.
echo.
echo Output will be saved to: output\articles_*.json
echo.
echo Press Ctrl+C to stop
echo ========================================
echo.

REM Create output directory
if not exist "output" mkdir output

REM Start mitmproxy with the addon
mitmdump --mode local:WeChatAppEx.exe -s src/addons/wechat_article_parser.py

pause
