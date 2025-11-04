# Project Structure & Conventions

## Directory Organization

```
spider-wechat/
├── src/                          # Source code
│   ├── addons/                   # mitmproxy addons
│   │   └── wechat_article_parser.py
│   ├── cli/                      # CLI entry points
│   ├── models/                   # Data models
│   │   ├── article.py
│   │   ├── config.py            # Config dataclass
│   │   └── execution_result.py
│   ├── services/                 # Business logic
│   │   └── wechat_controller.py # WeChat automation
│   └── utils/                    # Shared utilities
│       ├── config_loader.py     # YAML config loading
│       ├── logger.py            # Loguru setup
│       ├── url_manager.py
│       └── url_validator.py
├── output/                       # Generated article JSON files
├── logs/                         # Application logs
├── config.yaml                   # User configuration
├── config.yaml.template          # Configuration template
├── requirements.txt              # Python dependencies
├── run_wechat_parser.py         # Python launcher
└── start_wechat_parser.bat      # Windows launcher
```

## Code Conventions

### Imports

- Standard library first, then third-party, then local imports
- Use absolute imports: `from src.utils.logger import get_logger`

### Logging

- Use loguru via `get_logger(component_name)`
- Component names match class/module names (e.g., "WeChatController", "URLManager")
- Log format: `{timestamp} | {level} | {component} | {message}`

### Documentation

- All modules have docstrings explaining purpose
- Classes use Google-style docstrings with Attributes section
- Methods include Args, Returns, Raises, and Example sections
- Chinese comments/messages for user-facing output

### Error Handling

- Custom exceptions inherit from base Exception (e.g., `InvalidURLError`, `ConfigError`)
- Try-except blocks log errors before re-raising or returning False
- User-facing errors include emoji indicators (✓, ✗, ⚠️)

### Data Models

- Use `@dataclass` for configuration and data structures
- Type hints on all function signatures
- Optional types use `Optional[T]` from typing

### Configuration

- YAML files for user configuration
- Environment variables override file config
- Defaults in `ConfigLoader.DEFAULT_CONFIG`
- Validation in `_validate_config()` method

### File Naming

- Snake_case for Python files
- Descriptive names: `wechat_controller.py`, `url_validator.py`
- Test files: `test_*.py`
- Output files: `articles_YYYYMMDD_HHMMSS.json`

## Architecture Patterns

### Addon Pattern (mitmproxy)

- Addons in `src/addons/` implement mitmproxy lifecycle methods
- `load()` - initialization
- `response()` - HTTP response interception
- Instance exported as `addons = [ClassName()]`

### Controller Pattern

- Services encapsulate external system interaction
- `WeChatController` manages WeChat client automation
- Methods return bool for success/failure
- Retry logic with configurable attempts

### Configuration Loading

- Three-layer merge: defaults → YAML file → environment variables
- Deep merge for nested dictionaries
- Validation after loading, before use

### Logging Strategy

- Component-based loggers with `logger.bind(component=name)`
- Console output: colored, user-friendly
- File output: structured, rotated (10MB), compressed
- Separate log levels for console vs file possible
