"""
Developer Chatbubble - Cross-Platform Feedback System
Hovers over all pages for real-time process improvement
"""

import json
import time
from datetime import datetime
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

class FeedbackType(Enum):
    BUG = "bug"
    IMPROVEMENT = "improvement"
    QUESTION = "question"
    FEATURE = "feature"
    PROCESS = "process"

class FeedbackPriority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class FeedbackItem:
    type: FeedbackType
    priority: FeedbackPriority
    message: str
    page: str
    user_action: str
    timestamp: datetime
    context: Dict[str, Any]
    resolved: bool = False

class DeveloperChatbubble:
    """Cross-page developer chatbubble for real-time feedback"""
    
    def __init__(self):
        self.feedback_queue: List[FeedbackItem] = []
        self.active_sessions: Dict[str, datetime] = {}
        self.quick_actions = self._init_quick_actions()
        self.process_patterns = self._load_process_patterns()
        
    def _init_quick_actions(self) -> Dict[str, str]:
        """Quick actions for common feedback"""
        return {
            "bug": "Report Bug",
            "slow": "Performance Issue", 
            "confusing": "UX Confusion",
            "feature": "Feature Request",
            "process": "Process Improvement"
        }
    
    def _load_process_patterns(self) -> Dict[str, List[str]]:
        """Load known process improvement patterns"""
        return {
            "navigation": [
                "Add breadcrumbs",
                "Improve menu structure",
                "Add search functionality"
            ],
            "performance": [
                "Optimize loading time",
                "Add lazy loading",
                "Cache frequent operations"
            ],
            "ux": [
                "Add tooltips",
                "Improve visual hierarchy",
                "Add progress indicators"
            ]
        }
    
    def capture_feedback(self, 
                       feedback_type: FeedbackType,
                       message: str,
                       page: str,
                       user_action: str,
                       context: Dict[str, Any] = None) -> FeedbackItem:
        """Capture new feedback item"""
        
        feedback = FeedbackItem(
            type=feedback_type,
            priority=self._assess_priority(feedback_type, message),
            message=message,
            page=page,
            user_action=user_action,
            timestamp=datetime.now(),
            context=context or {}
        )
        
        self.feedback_queue.append(feedback)
        self._trigger_immediate_analysis(feedback)
        
        return feedback
    
    def _assess_priority(self, feedback_type: FeedbackType, message: str) -> FeedbackPriority:
        """Assess feedback priority based on content"""
        
        critical_keywords = ["crash", "broken", "error", "not working", "failed"]
        high_keywords = ["slow", "confusing", "missing", "bug"]
        
        message_lower = message.lower()
        
        if any(keyword in message_lower for keyword in critical_keywords):
            return FeedbackPriority.CRITICAL
        elif any(keyword in message_lower for keyword in high_keywords):
            return FeedbackPriority.HIGH
        elif feedback_type == FeedbackType.BUG:
            return FeedbackPriority.MEDIUM
        else:
            return FeedbackPriority.LOW
    
    def _trigger_immediate_analysis(self, feedback: FeedbackItem):
        """Trigger immediate analysis for critical feedback"""
        if feedback.priority in [FeedbackPriority.CRITICAL, FeedbackPriority.HIGH]:
            self._suggest_immediate_fixes(feedback)
    
    def _suggest_immediate_fixes(self, feedback: FeedbackItem):
        """Suggest immediate fixes based on feedback patterns"""
        
        if feedback.type == FeedbackType.PROCESS:
            pattern_matches = self._find_process_matches(feedback.message)
            if pattern_matches:
                feedback.context["suggested_fixes"] = pattern_matches
        
        elif feedback.type == FeedbackType.BUG:
            feedback.context["suggested_fixes"] = [
                "Add error handling",
                "Implement validation",
                "Add retry mechanism"
            ]
    
    def _find_process_matches(self, message: str) -> List[str]:
        """Find matching process improvement patterns"""
        message_lower = message.lower()
        matches = []
        
        for category, patterns in self.process_patterns.items():
            if category in message_lower:
                matches.extend(patterns)
        
        return matches[:3]  # Top 3 suggestions
    
    def get_feedback_summary(self) -> Dict[str, Any]:
        """Get feedback summary for process improvement"""
        
        # Group by type
        by_type = {}
        for feedback in self.feedback_queue:
            if feedback.type.value not in by_type:
                by_type[feedback.type.value] = []
            by_type[feedback.type.value].append(feedback)
        
        # Group by priority
        by_priority = {}
        for feedback in self.feedback_queue:
            if feedback.priority.value not in by_priority:
                by_priority[feedback.priority.value] = []
            by_priority[feedback.priority.value].append(feedback)
        
        # Most common issues
        issue_frequency = {}
        for feedback in self.feedback_queue:
            key = f"{feedback.type.value}: {feedback.message[:50]}"
            issue_frequency[key] = issue_frequency.get(key, 0) + 1
        
        return {
            "total_feedback": len(self.feedback_queue),
            "by_type": by_type,
            "by_priority": by_priority,
            "most_common": sorted(issue_frequency.items(), key=lambda x: x[1], reverse=True)[:5],
            "recent_critical": [f for f in self.feedback_queue if f.priority == FeedbackPriority.CRITICAL][-5:],
            "unresolved": [f for f in self.feedback_queue if not f.resolved]
        }
    
    def generate_process_improvements(self) -> List[Dict[str, Any]]:
        """Generate process improvement suggestions based on feedback"""
        
        summary = self.get_feedback_summary()
        improvements = []
        
        # Analyze patterns
        if summary["most_common"]:
            top_issue = summary["most_common"][0]
            improvements.append({
                "type": "pattern_fix",
                "issue": top_issue[0],
                "frequency": top_issue[1],
                "suggestion": f"Address recurring issue: {top_issue[0]}",
                "priority": "high" if top_issue[1] > 3 else "medium"
            })
        
        # Critical issues
        for feedback in summary["recent_critical"]:
            improvements.append({
                "type": "critical_fix",
                "issue": feedback.message,
                "page": feedback.page,
                "suggestion": "Immediate attention required",
                "priority": "critical"
            })
        
        # Process improvements
        process_feedback = summary["by_type"].get("process", [])
        if process_feedback:
            improvements.append({
                "type": "process_optimization",
                "count": len(process_feedback),
                "suggestion": "Review and optimize user workflows",
                "priority": "medium"
            })
        
        return improvements
    
    def render_chatbubble_html(self, current_page: str) -> str:
        """Render chatbubble HTML for current page"""
        
        return f"""
        <div id="developer-chatbubble" class="developer-chatbubble">
            <div class="chatbubble-toggle" onclick="toggleChatbubble()">
                <span>?</span>
            </div>
            <div class="chatbubble-content" id="chatbubble-content">
                <div class="chatbubble-header">
                    <h4>Developer Feedback</h4>
                    <button onclick="toggleChatbubble()" class="close-btn">×</button>
                </div>
                <div class="chatbubble-body">
                    <div class="quick-actions">
                        {self._render_quick_actions()}
                    </div>
                    <div class="feedback-input">
                        <textarea id="feedback-message" placeholder="What needs improvement?"></textarea>
                        <button onclick="submitFeedback()">Send Feedback</button>
                    </div>
                </div>
            </div>
        </div>
        
        <style>
        .developer-chatbubble {{
            position: fixed;
            bottom: 20px;
            right: 20px;
            z-index: 10000;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}
        
        .chatbubble-toggle {{
            width: 60px;
            height: 60px;
            border-radius: 50%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
            transition: all 0.3s ease;
            font-size: 24px;
            font-weight: bold;
        }}
        
        .chatbubble-toggle:hover {{
            transform: scale(1.1);
            box-shadow: 0 6px 25px rgba(0,0,0,0.4);
        }}
        
        .chatbubble-content {{
            position: absolute;
            bottom: 80px;
            right: 0;
            width: 350px;
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            display: none;
            overflow: hidden;
        }}
        
        .chatbubble-content.active {{
            display: block;
            animation: slideUp 0.3s ease;
        }}
        
        @keyframes slideUp {{
            from {{ opacity: 0; transform: translateY(20px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        
        .chatbubble-header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        .chatbubble-header h4 {{
            margin: 0;
            font-size: 16px;
        }}
        
        .close-btn {{
            background: none;
            border: none;
            color: white;
            font-size: 20px;
            cursor: pointer;
            padding: 0;
            width: 24px;
            height: 24px;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        
        .chatbubble-body {{
            padding: 15px;
        }}
        
        .quick-actions {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 8px;
            margin-bottom: 15px;
        }}
        
        .quick-action-btn {{
            padding: 8px 12px;
            border: 1px solid #e0e0e0;
            border-radius: 6px;
            background: #f8f9fa;
            cursor: pointer;
            font-size: 12px;
            transition: all 0.2s ease;
        }}
        
        .quick-action-btn:hover {{
            background: #e9ecef;
            border-color: #667eea;
        }}
        
        .feedback-input textarea {{
            width: 100%;
            min-height: 80px;
            border: 1px solid #e0e0e0;
            border-radius: 6px;
            padding: 10px;
            font-size: 14px;
            resize: vertical;
            margin-bottom: 10px;
        }}
        
        .feedback-input button {{
            width: 100%;
            padding: 10px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 600;
        }}
        
        .feedback-input button:hover {{
            opacity: 0.9;
        }}
        </style>
        
        <script>
        function toggleChatbubble() {{
            const content = document.getElementById('chatbubble-content');
            content.classList.toggle('active');
        }}
        
        function submitFeedback() {{
            const message = document.getElementById('feedback-message').value;
            if (message.trim()) {{
                // Send feedback to backend
                fetch('/api/feedback', {{
                    method: 'POST',
                    headers: {{
                        'Content-Type': 'application/json',
                    }},
                    body: JSON.stringify({{
                        message: message,
                        page: '{current_page}',
                        timestamp: new Date().toISOString()
                    }})
                }}).then(response => response.json())
                  .then(data => {{
                    // Clear input and show confirmation
                    document.getElementById('feedback-message').value = '';
                    alert('Feedback sent! Thank you for helping us improve.');
                    toggleChatbubble();
                  }});
            }}
        }}
        
        // Add quick action handlers
        document.addEventListener('DOMContentLoaded', function() {{
            const quickBtns = document.querySelectorAll('.quick-action-btn');
            quickBtns.forEach(btn => {{
                btn.addEventListener('click', function() {{
                    const type = this.textContent;
                    document.getElementById('feedback-message').value = type + ': ';
                    document.getElementById('feedback-message').focus();
                }});
            }});
        }});
        </script>
        """
    
    def _render_quick_actions(self) -> str:
        """Render quick action buttons"""
        actions_html = ""
        for key, label in self.quick_actions.items():
            actions_html += f'<button class="quick-action-btn">{label}</button>'
        return actions_html

# Global instance for cross-page usage
chatbubble = DeveloperChatbubble()
