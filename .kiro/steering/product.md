# Product Overview

WeChat Article Scraper - A mitmproxy-based tool for extracting WeChat public account article metadata from the desktop client.

## Core Functionality

- Intercepts HTTPS traffic from WeChat desktop client (WeChatAppEx.exe)
- Parses article lists from `mp.weixin.qq.com/mp/profile_ext` responses
- Extracts metadata: title, URL, publish time, author, digest, cover image
- Supports both single and multi-article messages
- Outputs structured JSON data with timestamps

## Key Features

- Zero-configuration transparent proxy mode
- Real-time article extraction during browsing
- Automatic retry logic for WeChat client detection
- Windows UI automation for link opening
- Comprehensive logging with loguru
- YAML-based configuration with environment variable overrides

## Target Platform

Windows desktop with WeChat client (WeChatAppEx.exe)
