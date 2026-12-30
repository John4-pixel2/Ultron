#!/usr/bin/env python3
"""
Masterschool Session Manager
Persistent session management for Masterschool login
"""

import json
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Optional, Any
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, WebDriverException


class MasterschoolSessionManager:
    """Persistent session management for Masterschool"""
    
    def __init__(self, project_root: Optional[Path] = None):
        self.project_root = project_root or Path(__file__).parent.parent.parent.parent
        self.session_file = self.project_root / "masterschool_session.json"
        self.progress_file = self.project_root / "masterschool_progress.json"
        self.login_url = "https://app.masterschool.com/campus/login"
        self.session_timeout = timedelta(hours=23)  # 23 hours buffer
        
        # Chrome options for headless operation
        self.chrome_options = Options()
        self.chrome_options.add_argument("--headless")
        self.chrome_options.add_argument("--no-sandbox")
        self.chrome_options.add_argument("--disable-dev-shm-usage")
        self.chrome_options.add_argument("--disable-gpu")
        self.chrome_options.add_argument("--window-size=1920,1080")
        
    def get_persistent_session(self) -> Dict[str, Any]:
        """Get or create persistent session"""
        print("## MASTERSCHOOL SESSION MANAGER ##")
        print("=" * 50)
        
        # Try to load existing session
        if self.session_file.exists():
            print("Loading existing session...")
            session_data = self._load_session()
            
            if self._is_session_valid(session_data):
                print("Session is valid and active")
                return session_data
            else:
                print("Session expired, creating new one...")
        
        # Create new session
        print("Creating new session...")
        session_data = self._create_new_session()
        return session_data
    
    def _load_session(self) -> Dict[str, Any]:
        """Load session from file"""
        try:
            with open(self.session_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError) as e:
            print(f"Error loading session: {e}")
            return {}
    
    def _is_session_valid(self, session_data: Dict[str, Any]) -> bool:
        """Check if session is still valid"""
        if not session_data:
            return False
        
        try:
            expires_at = datetime.fromisoformat(session_data.get("expires_at", ""))
            return datetime.now() < expires_at
        except (ValueError, TypeError):
            return False
    
    def _create_new_session(self) -> Dict[str, Any]:
        """Create new session via automated login"""
        # Get login link from progress file
        login_link = self._get_login_link()
        if not login_link:
            raise ValueError("No login link available in progress file")
        
        print(f"Using login link: {login_link[:50]}...")
        
        # Initialize browser
        driver = None
        try:
            driver = webdriver.Chrome(options=self.chrome_options)
            
            # Navigate to login link
            print("Navigating to login page...")
            driver.get(login_link)
            
            # Wait for page to load
            wait = WebDriverWait(driver, 30)
            
            # Check if we're already logged in
            if self._check_if_logged_in(driver):
                print("Already logged in, capturing session...")
                session_data = self._capture_session(driver)
                self._save_session(session_data)
                return session_data
            
            # Wait for login form
            print("Waiting for login form...")
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "form")))
            
            # Check if it's Masterschool login page
            if "masterschool.com" not in driver.current_url:
                raise ValueError("Not redirected to Masterschool login page")
            
            print("On Masterschool login page")
            
            # Wait a bit for any redirects
            time.sleep(5)
            
            # Check if login succeeded automatically
            if self._check_if_logged_in(driver):
                print("Automatic login successful")
                session_data = self._capture_session(driver)
                self._save_session(session_data)
                return session_data
            
            # If still on login page, we need manual intervention
            raise ValueError("Manual login required - please login via browser")
            
        except TimeoutException:
            print("Timeout waiting for login page")
            raise
        except WebDriverException as e:
            print(f"WebDriver error: {e}")
            raise
        finally:
            if driver:
                driver.quit()
    
    def _get_login_link(self) -> Optional[str]:
        """Get login link from progress file"""
        try:
            with open(self.progress_file, 'r') as f:
                progress_data = json.load(f)
                return progress_data.get("last_login_link")
        except (json.JSONDecodeError, FileNotFoundError):
            return None
    
    def _check_if_logged_in(self, driver) -> bool:
        """Check if user is logged in"""
        current_url = driver.current_url
        
        # If we're on campus page, we're logged in
        if "campus" in current_url and "masterschool.com" in current_url:
            return True
        
        # If we're still on login page, we're not logged in
        if "login" in current_url:
            return False
        
        # Check for dashboard/course elements
        try:
            WebDriverWait(driver, 5).until(
                EC.any_of(
                    EC.presence_of_element_located((By.CLASS_NAME, "course")),
                    EC.presence_of_element_located((By.CLASS_NAME, "dashboard")),
                    EC.presence_of_element_located((By.CLASS_NAME, "curriculum"))
                )
            )
            return True
        except TimeoutException:
            return False
    
    def _capture_session(self, driver) -> Dict[str, Any]:
        """Capture session data"""
        cookies = driver.get_cookies()
        
        # Extract relevant cookies
        session_cookies = {}
        for cookie in cookies:
            if cookie.get('name') in ['session', 'token', 'jwt', 'auth']:
                session_cookies[cookie['name']] = cookie['value']
        
        # Calculate expiration
        expires_at = datetime.now() + self.session_timeout
        
        session_data = {
            "cookies": session_cookies,
            "current_url": driver.current_url,
            "user_agent": driver.execute_script("return navigator.userAgent;"),
            "created_at": datetime.now().isoformat(),
            "expires_at": expires_at.isoformat(),
            "login_method": "automated"
        }
        
        return session_data
    
    def _save_session(self, session_data: Dict[str, Any]) -> None:
        """Save session to file"""
        with open(self.session_file, 'w') as f:
            json.dump(session_data, f, indent=2)
        print(f"Session saved to: {self.session_file}")
    
    def get_authenticated_session(self) -> requests.Session:
        """Get authenticated requests session"""
        session_data = self.get_persistent_session()
        
        # Create requests session
        req_session = requests.Session()
        
        # Add cookies
        for name, value in session_data.get("cookies", {}).items():
            req_session.cookies.set(name, value)
        
        # Add headers
        req_session.headers.update({
            "User-Agent": session_data.get("user_agent", ""),
            "Referer": session_data.get("current_url", "")
        })
        
        return req_session
    
    def test_session(self) -> bool:
        """Test if session is working"""
        try:
            session = self.get_authenticated_session()
            
            # Test access to protected page
            test_url = "https://app.masterschool.com/campus"
            response = session.get(test_url, timeout=30)
            
            return response.status_code == 200 and "login" not in response.url.lower()
            
        except Exception as e:
            print(f"Session test failed: {e}")
            return False
    
    def refresh_session(self) -> Dict[str, Any]:
        """Force refresh session"""
        print("Forcing session refresh...")
        
        # Remove existing session file
        if self.session_file.exists():
            self.session_file.unlink()
            print("Removed existing session file")
        
        # Create new session
        return self._create_new_session()
    
    def get_session_info(self) -> Dict[str, Any]:
        """Get session information"""
        session_data = self._load_session()
        
        if not session_data:
            return {"status": "no_session"}
        
        is_valid = self._is_session_valid(session_data)
        
        return {
            "status": "valid" if is_valid else "expired",
            "created_at": session_data.get("created_at"),
            "expires_at": session_data.get("expires_at"),
            "login_method": session_data.get("login_method"),
            "current_url": session_data.get("current_url"),
            "cookies_count": len(session_data.get("cookies", {}))
        }


def main():
    """Main execution function"""
    print("## MASTERSCHOOL SESSION MANAGER ##")
    print("=" * 50)
    
    try:
        manager = MasterschoolSessionManager()
        
        # Get session info
        print("Getting session information...")
        session_info = manager.get_session_info()
        
        print(f"Session Status: {session_info['status']}")
        if session_info['status'] != 'no_session':
            print(f"Created At: {session_info['created_at']}")
            print(f"Expires At: {session_info['expires_at']}")
            print(f"Login Method: {session_info['login_method']}")
            print(f"Cookies: {session_info['cookies_count']}")
        
        # Test session
        print("\nTesting session...")
        is_working = manager.test_session()
        
        if is_working:
            print("Session is working correctly!")
        else:
            print("Session test failed, may need manual login")
        
        # Get authenticated session
        print("\nGetting authenticated session...")
        auth_session = manager.get_authenticated_session()
        print("Authenticated session ready for use")
        
    except Exception as e:
        print(f"Error: {e}")
        print("\n## MANUAL LOGIN REQUIRED ##")
        print("Please login to Masterschool via browser and retry")
        return
    
    print("\n## SESSION MANAGER COMPLETE ##")
    print("Session is ready for automated course access")


if __name__ == "__main__":
    main()
