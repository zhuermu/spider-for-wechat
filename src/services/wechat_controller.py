"""WeChat client controller for automation.

This module provides functionality to detect and interact with the WeChat desktop client.
It handles process detection, window location, and provides retry logic for user prompts.
"""

import time
import psutil
import pyperclip
from typing import Optional, Tuple
from pywinauto import Application, findwindows
from pywinauto.controls.uiawrapper import UIAWrapper
from pywinauto.keyboard import send_keys

from src.utils.logger import get_logger


log = get_logger("WeChatController")


class WeChatController:
    """Controls and automates WeChat desktop client operations.
    
    This class provides methods to detect if WeChat is running, locate the main window,
    and handle scenarios where WeChat is not available.
    
    Attributes:
        window_title: The title of the WeChat main window (default: '微信')
        retry_wait_seconds: Seconds to wait before retrying when WeChat is not running (default: 10)
    """
    
    def __init__(self, window_title: str = "微信", file_transfer_name: str = "文件传输助手", retry_wait_seconds: int = 10):
        """Initialize the WeChat controller.
        
        Args:
            window_title: The title of the WeChat main window
            file_transfer_name: The name of the file transfer assistant
            retry_wait_seconds: Seconds to wait before retrying when WeChat is not running
        """
        self.window_title = window_title
        self.file_transfer_name = file_transfer_name
        self.retry_wait_seconds = retry_wait_seconds
        self._app: Optional[Application] = None
        self._main_window: Optional[UIAWrapper] = None
    
    def is_wechat_running(self) -> bool:
        """Check if WeChat process is running.
        
        Scans all running processes to detect if WeChat.exe or WeChatAppEx.exe is active.
        
        Returns:
            True if WeChat process is found, False otherwise
        
        Example:
            >>> controller = WeChatController()
            >>> if controller.is_wechat_running():
            ...     print("WeChat is running")
        """
        try:
            wechat_process_names = ['WeChat.exe', 'WeChatAppEx.exe']
            
            for proc in psutil.process_iter(['name']):
                try:
                    if proc.info['name']:
                        for process_name in wechat_process_names:
                            if process_name in proc.info['name']:
                                log.info(f"WeChat process detected: {proc.info['name']}")
                                return True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
            
            log.warning("WeChat process not found")
            return False
        
        except Exception as e:
            log.error(f"Error checking WeChat process: {e}")
            return False
    
    def locate_main_window(self) -> bool:
        """Locate and connect to the WeChat main window.
        
        Uses pywinauto to find the WeChat main window by title and establishes
        a connection for further automation operations.
        
        Returns:
            True if window is successfully located, False otherwise
        
        Example:
            >>> controller = WeChatController()
            >>> if controller.locate_main_window():
            ...     print("WeChat window located")
        """
        try:
            # Find WeChat window by title
            windows = findwindows.find_windows(title=self.window_title)
            
            if not windows:
                log.warning(f"WeChat window with title '{self.window_title}' not found")
                return False
            
            # Connect to the first matching window
            window_handle = windows[0]
            self._app = Application(backend="uia").connect(handle=window_handle)
            self._main_window = self._app.window(handle=window_handle)
            
            log.info(f"Successfully located WeChat main window (handle: {window_handle})")
            return True
        
        except findwindows.ElementNotFoundError:
            log.warning(f"WeChat window with title '{self.window_title}' not found")
            return False
        
        except Exception as e:
            log.error(f"Error locating WeChat main window: {e}")
            return False
    
    def ensure_wechat_ready(self, max_retries: int = 3) -> bool:
        """Ensure WeChat is running and ready for automation.
        
        Checks if WeChat is running and attempts to locate the main window.
        If WeChat is not running, prompts the user and waits for retry.
        
        Args:
            max_retries: Maximum number of retry attempts (default: 3)
        
        Returns:
            True if WeChat is ready, False if all retries are exhausted
        
        Example:
            >>> controller = WeChatController()
            >>> if controller.ensure_wechat_ready():
            ...     # Proceed with automation
            ...     pass
        """
        for attempt in range(1, max_retries + 1):
            log.info(f"Checking WeChat status (attempt {attempt}/{max_retries})")
            
            # Check if WeChat process is running
            if not self.is_wechat_running():
                log.warning("WeChat is not running")
                print(f"\n⚠️  WeChat未运行，请启动微信客户端")
                print(f"等待 {self.retry_wait_seconds} 秒后重试... (尝试 {attempt}/{max_retries})")
                time.sleep(self.retry_wait_seconds)
                continue
            
            # Try to locate the main window
            if self.locate_main_window():
                log.info("WeChat is ready for automation")
                return True
            else:
                log.warning("WeChat is running but main window not found")
                print(f"\n⚠️  无法定位微信主窗口，请确保微信已完全启动")
                print(f"等待 {self.retry_wait_seconds} 秒后重试... (尝试 {attempt}/{max_retries})")
                time.sleep(self.retry_wait_seconds)
        
        log.error(f"Failed to ensure WeChat is ready after {max_retries} attempts")
        print(f"\n❌ 无法连接到微信客户端，请检查微信是否正常运行")
        return False
    
    def get_main_window(self) -> Optional[UIAWrapper]:
        """Get the WeChat main window object.
        
        Returns:
            The main window wrapper object, or None if not located
        """
        return self._main_window
    
    def send_to_file_transfer(self, url: str, wait_after_send: float = 1.0, max_retries: int = 2) -> bool:
        """Open a URL in WeChat by searching for it.
        
        Uses Ctrl+F to search for the URL, then opens it via search results.
        This method requires that WeChat is already running and the main window is located.
        
        Args:
            url: The URL to open in WeChat
            wait_after_send: Seconds to wait after opening (default: 1.0)
            max_retries: Maximum number of retry attempts (default: 2)
        
        Returns:
            True if URL was opened successfully, False otherwise
        
        Example:
            >>> controller = WeChatController()
            >>> if controller.ensure_wechat_ready():
            ...     controller.send_to_file_transfer("https://example.com")
        """
        for attempt in range(1, max_retries + 1):
            try:
                if attempt > 1:
                    log.info(f"Retry attempt {attempt}/{max_retries}")
                    time.sleep(2)  # Wait before retry
                
                success = self._try_open_url(url, wait_after_send)
                if success:
                    return True
                    
            except Exception as e:
                log.error(f"Attempt {attempt} failed: {e}")
                if attempt == max_retries:
                    import traceback
                    log.debug(traceback.format_exc())
        
        return False
    
    def _try_open_url(self, url: str, wait_after_send: float) -> bool:
        """Try to open a URL once.
        
        Args:
            url: The URL to open
            wait_after_send: Seconds to wait after opening
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not self._main_window:
                log.error("WeChat main window not located. Call ensure_wechat_ready() first.")
                return False
            
            log.info(f"Attempting to open URL in WeChat: {url[:50]}...")
            
            # Focus on the main window
            self._main_window.set_focus()
            time.sleep(0.5)
            
            # Use Ctrl+F to open the global search
            log.debug("Opening search with Ctrl+F")
            send_keys('^f')
            time.sleep(0.8)
            
            # Type the URL
            log.debug(f"Typing URL: {url[:50]}...")
            send_keys(url, with_spaces=True)
            
            # Wait longer for search results to appear
            log.debug("Waiting for search results to load...")
            time.sleep(3.0)  # Increased wait time for search results
            
            # Press Down multiple times to reach the bottom "搜索网络结果" (Web Search Result)
            log.debug("Navigating to '搜索网络结果' at the bottom")
            for i in range(10):  # Press Down 10 times to reach bottom
                send_keys('{DOWN}')
                time.sleep(0.1)
            
            time.sleep(0.5)
            
            # Press Enter to open "搜索网络结果"
            log.debug("Pressing Enter to open '搜索网络结果'")
            send_keys('{ENTER}')
            time.sleep(3.0)  # Wait for web search result page to open
            
            # Now we should see the web search results page with "访问网页" link
            # Click on the "访问网页" link (usually at the top of the results)
            log.debug("Clicking on '访问网页' link")
            
            try:
                import pyautogui
                
                # Get window rectangle
                rect = self._main_window.rectangle()
                
                # The "访问网页" link is typically in the upper area
                # Based on the screenshot, it's around:
                # - X: center-left area, about 40% from left
                # - Y: upper area, about 180-200 pixels from top
                visit_x = rect.left + int(rect.width() * 0.4)  # 40% from left
                visit_y = rect.top + 190  # 190 pixels from top
                
                log.debug(f"Clicking at position ({visit_x}, {visit_y})")
                pyautogui.click(visit_x, visit_y)
                time.sleep(2.0)  # Wait for browser window to start loading
                
            except Exception as e:
                log.error(f"Failed to click '访问网页' link: {e}")
                # Fallback: try pressing Enter
                log.debug("Fallback: pressing Enter")
                send_keys('{ENTER}')
                time.sleep(2.0)
            
            log.info("URL opened successfully in WeChat browser")
            
            # Wait for page to fully load (longer time)
            log.debug(f"Waiting {wait_after_send} seconds for page to load...")
            time.sleep(wait_after_send)
            
            # Close the browser window with Alt+F4
            log.debug("Closing browser window with Alt+F4")
            send_keys('%{F4}')
            time.sleep(0.5)
            
            return True
            
        except Exception as e:
            log.error(f"Error opening URL in WeChat: {e}")
            import traceback
            log.debug(traceback.format_exc())
            return False
    
    def close(self) -> None:
        """Clean up resources and close connections.
        
        Should be called when automation is complete.
        """
        self._app = None
        self._main_window = None
        log.info("WeChat controller closed")
