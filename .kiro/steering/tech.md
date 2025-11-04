# Technology Stack

## Language & Runtime

- Python 3.7+
- Windows-specific (uses pywinauto, pyautogui, psutil)

## Core Dependencies

- **mitmproxy** (10.1.0+) - HTTPS traffic interception and addon system
- **pywinauto** (0.6.8+) - Windows UI automation
- **pyautogui** (0.9.54+) - Mouse/keyboard automation
- **psutil** (5.9.0+) - Process detection
- **loguru** (0.7.0+) - Structured logging
- **PyYAML** (6.0+) - Configuration management
- **requests** (2.31.0+) - HTTP client
- **beautifulsoup4** (4.12.0+) - HTML parsing

## Project Structure

```
src/
├── addons/          # mitmproxy addons
├── cli/             # Command-line interface
├── models/          # Data models (dataclasses)
├── services/        # Business logic (WeChat controller)
└── utils/           # Utilities (logging, config, validation)
```

## Common Commands

### Running the Parser

```bash
# Recommended: Use batch file
start_wechat_parser.bat

# Python script
python run_wechat_parser.py

# Direct mitmproxy
mitmdump --mode local:WeChatAppEx.exe -s src/addons/wechat_article_parser.py
```

### Testing

```bash
# Run tests
pytest

# Run specific test
python test_file_transfer.py
```

### Development

```bash
# Install dependencies
pip install -r requirements.txt

# Check WeChat process
Get-Process | Where-Object {$_.ProcessName -like "*WeChat*"}

# View logs
type logs\scraper.log
```

## Configuration

- Primary: `config.yaml` (copy from `config.yaml.template`)
- Environment variables: `AI_API_KEY`, `WECHAT_SCRAPER_LOG_LEVEL`, `WECHAT_SCRAPER_OUTPUT_PATH`
- Defaults defined in `ConfigLoader.DEFAULT_CONFIG`
