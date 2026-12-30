"""
Security Enhancement

Input validation, rate limiting, and audit logging.
"""

from datetime import datetime
from typing import Dict, List, Optional
from collections import deque
import re


class InputValidator:
    """Input validation for security"""
    
    MAX_COMMAND_LENGTH = 1000
    MAX_AGENT_NAME_LENGTH = 50
    MAX_QUESTION_LENGTH = 5000
    
    @staticmethod
    def validate_command(command: str) -> tuple[bool, Optional[str]]:
        """Validate command input"""
        if not command or not command.strip():
            return False, "Command cannot be empty"
        
        if len(command) > InputValidator.MAX_COMMAND_LENGTH:
            return False, f"Command too long (max {InputValidator.MAX_COMMAND_LENGTH} chars)"
        
        # Check for dangerous patterns
        dangerous_patterns = [
            r'\.\./',  # Path traversal
            r'<script',  # XSS
            r'__import__',  # Python code injection
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, command, re.IGNORECASE):
                return False, f"Command contains dangerous pattern: {pattern}"
        
        return True, None
    
    @staticmethod
    def validate_agent_name(name: str) -> tuple[bool, Optional[str]]:
        """Validate agent name"""
        if not name or not name.strip():
            return False, "Agent name cannot be empty"
        
        if len(name) > InputValidator.MAX_AGENT_NAME_LENGTH:
            return False, f"Agent name too long (max {InputValidator.MAX_AGENT_NAME_LENGTH} chars)"
        
        # Only alphanumeric, spaces, underscores, hyphens
        if not re.match(r'^[a-zA-Z0-9_\- ]+$', name):
            return False, "Agent name contains invalid characters"
        
        return True, None
    
    @staticmethod
    def validate_question(question: str) -> tuple[bool, Optional[str]]:
        """Validate question input"""
        if not question or not question.strip():
            return False, "Question cannot be empty"
        
        if len(question) > InputValidator.MAX_QUESTION_LENGTH:
            return False, f"Question too long (max {InputValidator.MAX_QUESTION_LENGTH} chars)"
        
        return True, None


class RateLimiter:
    """Rate limiting for API endpoints"""
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.request_history: deque = deque()
        
    def is_allowed(self, user_id: str) -> tuple[bool, Optional[str]]:
        """Check if request is allowed"""
        now = datetime.now()
        
        # Remove old requests outside window
        while self.request_history and (now - self.request_history[0]["timestamp"]).total_seconds() > self.window_seconds:
            self.request_history.popleft()
        
        # Count requests from this user
        user_requests = [r for r in self.request_history if r["user_id"] == user_id]
        
        if len(user_requests) >= self.max_requests:
            return False, f"Rate limit exceeded (max {self.max_requests} per {self.window_seconds}s)"
        
        # Record this request
        self.request_history.append({
            "user_id": user_id,
            "timestamp": now
        })
        
        return True, None


class AuditLogger:
    """Audit logging for security events"""
    
    def __init__(self):
        self.audit_log: List[Dict] = []
        
    def log_event(self, event_type: str, user_id: str, details: Dict):
        """Log security event"""
        self.audit_log.append({
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "user_id": user_id,
            "details": details
        })
        
    def get_audit_log(self, user_id: Optional[str] = None) -> List[Dict]:
        """Get audit log, optionally filtered by user"""
        if user_id:
            return [log for log in self.audit_log if log["user_id"] == user_id]
        return self.audit_log


class SecurityManager:
    """Central security manager"""
    
    def __init__(self):
        self.input_validator = InputValidator()
        self.rate_limiter = RateLimiter()
        self.audit_logger = AuditLogger()
        
    def validate_command(self, command: str, user_id: str) -> tuple[bool, Optional[str]]:
        """Validate command with rate limiting"""
        # Rate limit check
        allowed, error = self.rate_limiter.is_allowed(user_id)
        if not allowed:
            self.audit_logger.log_event("rate_limit_exceeded", user_id, {"command": command})
            return False, error
        
        # Input validation
        valid, error = self.input_validator.validate_command(command)
        if not valid:
            self.audit_logger.log_event("invalid_input", user_id, {"command": command, "error": error})
            return False, error
        
        # Log successful validation
        self.audit_logger.log_event("command_validated", user_id, {"command": command})
        return True, None


# Singleton instance
security_manager = SecurityManager()
