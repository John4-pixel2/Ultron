#!/usr/bin/env python3
"""
📊 Beta Feedback Collection System
Minimal viable feedback collection for Telegram Bot testing
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional
from dataclasses import dataclass, asdict


@dataclass
class FeedbackEntry:
    """Single feedback entry"""
    timestamp: str
    user_id: str
    username: Optional[str]
    command: str
    rating: int  # 1-5 or thumbs: 1=down, 5=up
    comment: Optional[str]
    session_id: str
    metadata: Dict


class BetaFeedbackCollector:
    """
    📊 Collect and analyze beta feedback
    
    Features:
    - Simple JSONL storage (append-only)
    - Basic analytics (rating distribution, trends)
    - Export to various formats
    """
    
    def __init__(self, feedback_dir: str = "feedback"):
        self.feedback_dir = Path(feedback_dir)
        self.feedback_dir.mkdir(exist_ok=True)
        
        self.feedback_file = self.feedback_dir / "beta_responses.jsonl"
        self.session_counter = 0
        
    def log_feedback(
        self,
        user_id: str,
        username: Optional[str],
        command: str,
        rating: int,
        comment: str = "",
        metadata: Optional[Dict] = None
    ) -> FeedbackEntry:
        """
        Log structured feedback for analysis
        
        Args:
            user_id: Telegram user ID
            username: Telegram username (optional)
            command: Which command was used (/swarm study, /brief, etc.)
            rating: 1-5 (1=very bad, 5=excellent) or use 1/5 for thumbs
            comment: Optional text feedback
            metadata: Any additional data (agent used, duration, etc.)
        """
        self.session_counter += 1
        session_id = f"beta_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{self.session_counter}"
        
        entry = FeedbackEntry(
            timestamp=datetime.now().isoformat(),
            user_id=str(user_id),
            username=username,
            command=command,
            rating=rating,
            comment=comment,
            session_id=session_id,
            metadata=metadata or {}
        )
        
        # Append to JSONL
        with open(self.feedback_file, "a") as f:
            f.write(json.dumps(asdict(entry), ensure_ascii=False) + "\n")
        
        return entry
    
    def get_analytics(self) -> Dict:
        """Get basic analytics from collected feedback"""
        if not self.feedback_file.exists():
            return {"status": "no_data"}
        
        entries = []
        with open(self.feedback_file, "r") as f:
            for line in f:
                if line.strip():
                    entries.append(json.loads(line))
        
        if not entries:
            return {"status": "no_data"}
        
        # Calculate metrics
        total = len(entries)
        ratings = [e["rating"] for e in entries]
        avg_rating = sum(ratings) / len(ratings)
        
        # Distribution
        distribution = {i: ratings.count(i) for i in range(1, 6)}
        
        # By command
        command_stats = {}
        for e in entries:
            cmd = e["command"]
            if cmd not in command_stats:
                command_stats[cmd] = {"count": 0, "ratings": []}
            command_stats[cmd]["count"] += 1
            command_stats[cmd]["ratings"].append(e["rating"])
        
        # Calculate avg per command
        for cmd in command_stats:
            ratings = command_stats[cmd]["ratings"]
            command_stats[cmd]["avg_rating"] = sum(ratings) / len(ratings)
            del command_stats[cmd]["ratings"]
        
        # Thumbs ratio (1 vs 5)
        thumbs_up = ratings.count(5)
        thumbs_down = ratings.count(1)
        neutral = total - thumbs_up - thumbs_down
        
        return {
            "status": "ok",
            "total_responses": total,
            "average_rating": round(avg_rating, 2),
            "rating_distribution": distribution,
            "thumbs_ratio": {
                "up": thumbs_up,
                "down": thumbs_down,
                "neutral": neutral,
                "positive_pct": round(thumbs_up / total * 100, 1) if total > 0 else 0
            },
            "by_command": command_stats,
            "latest_entries": entries[-5:]  # Last 5
        }
    
    def export_to_markdown(self, output_file: Optional[str] = None) -> str:
        """Export feedback to markdown report"""
        analytics = self.get_analytics()
        
        if analytics["status"] == "no_data":
            return "# Beta Feedback Report\n\nNo data collected yet."
        
        output_file = output_file or f"feedback/beta_report_{datetime.now().strftime('%Y%m%d')}.md"
        
        lines = [
            "# 🍷 Beta Feedback Report",
            f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"\n## 📊 Overview",
            f"\n- Total Responses: **{analytics['total_responses']}**",
            f"- Average Rating: **{analytics['average_rating']}/5**",
            f"- Positive Feedback: **{analytics['thumbs_ratio']['positive_pct']}%** 👍",
            "",
            "## ⭐ Rating Distribution",
        ]
        
        for rating, count in sorted(analytics['rating_distribution'].items(), reverse=True):
            pct = count / analytics['total_responses'] * 100
            bar = "█" * int(pct / 2)
            lines.append(f"- {rating}★: {count:3d} ({pct:5.1f}%) {bar}")
        
        lines.extend([
            "",
            "## 🎯 By Command",
            ""
        ])
        
        for cmd, stats in analytics['by_command'].items():
            lines.append(f"- `{cmd}`: {stats['count']} uses, avg {stats['avg_rating']:.1f}★")
        
        lines.extend([
            "",
            "## 📝 Recent Feedback",
            ""
        ])
        
        for entry in analytics['latest_entries']:
            emoji = "👍" if entry['rating'] >= 4 else "👎" if entry['rating'] <= 2 else "😐"
            lines.append(f"### {emoji} {entry['command']} ({entry['timestamp'][:10]})")
            if entry.get('username'):
                lines.append(f"**User:** @{entry['username']}")
            if entry.get('comment'):
                lines.append(f"**Comment:** {entry['comment']}")
            lines.append("")
        
        content = "\n".join(lines)
        
        with open(output_file, "w") as f:
            f.write(content)
        
        return content


# Telegram Integration Helper
class TelegramFeedbackHandler:
    """
    🤖 Telegram Inline Feedback Handler
    
    Usage in telegram bot:
        from scripts.beta_feedback import TelegramFeedbackHandler
        
        feedback_handler = TelegramFeedbackHandler()
        
        # After sending a response:
        await feedback_handler.send_rating_buttons(message, command="/swarm study")
    """
    
    def __init__(self):
        self.collector = BetaFeedbackCollector()
    
    async def send_rating_buttons(
        self,
        message,  # aiogram.types.Message
        command: str,
        metadata: Optional[Dict] = None
    ):
        """
        Send inline rating buttons after a command response
        
        Usage:
            await feedback_handler.send_rating_buttons(message, "/swarm study")
        """
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        
        # Create session ID for this feedback request
        session_id = f"feedback_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="👍", callback_data=f"rate:{session_id}:5:{command}"),
                InlineKeyboardButton(text="😐", callback_data=f"rate:{session_id}:3:{command}"),
                InlineKeyboardButton(text="👎", callback_data=f"rate:{session_id}:1:{command}"),
            ]
        ])
        
        await message.answer(
            "<i>War das hilfreich?</i>",
            reply_markup=keyboard,
            parse_mode="HTML"
        )
    
    async def handle_rating_callback(
        self,
        callback,  # aiogram.types.CallbackQuery
        bot=None
    ):
        """Handle rating callback"""
        data = callback.data
        if not data.startswith("rate:"):
            return False
        
        parts = data.split(":")
        if len(parts) != 4:
            return False
        
        _, session_id, rating, command = parts
        rating = int(rating)
        
        # Log feedback
        self.collector.log_feedback(
            user_id=callback.from_user.id,
            username=callback.from_user.username,
            command=command,
            rating=rating,
            comment="",  # Could add text input flow
            metadata={"session_id": session_id}
        )
        
        # Acknowledge
        emoji = "👍" if rating >= 4 else "👎" if rating <= 2 else "😐"
        await callback.answer(f"Danke! {emoji}", show_alert=False)
        
        # Edit message to remove buttons
        await callback.message.edit_text(
            f"<i>Feedback: {emoji} ({rating}/5)</i>",
            parse_mode="HTML"
        )
        
        return True


# CLI for manual testing
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Beta Feedback System")
    parser.add_argument("--report", action="store_true", help="Generate markdown report")
    parser.add_argument("--analytics", action="store_true", help="Show analytics")
    parser.add_argument("--demo", action="store_true", help="Add demo entries")
    
    args = parser.parse_args()
    
    collector = BetaFeedbackCollector()
    
    if args.demo:
        # Add demo entries
        test_data = [
            ("user1", "/swarm study", 5, "Sehr cool!"),
            ("user2", "/brief", 4, ""),
            ("user3", "/swarm study", 5, "Compound score ist super"),
            ("user4", "/ask", 3, "Gut aber langsam"),
            ("user5", "/swarm status", 5, ""),
            ("user6", "/swarm study", 1, "Hat nicht funktioniert"),
        ]
        for user_id, cmd, rating, comment in test_data:
            collector.log_feedback(user_id, f"user_{user_id}", cmd, rating, comment)
        print("✅ Demo entries added")
    
    if args.analytics or args.demo:
        import pprint
        print("\n📊 Analytics:")
        pprint.pprint(collector.get_analytics())
    
    if args.report:
        content = collector.export_to_markdown()
        print(f"\n📄 Report generated:\n{content[:500]}...")
