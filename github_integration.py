#!/usr/bin/env python3
"""
GitHub Integration for Autonomous QA System
Integrates with GitHub repositories to provide automated testing on every PR/commit.

Features:
- Webhook handling for PR events
- Automated testing triggers
- PR status updates with results
- Issue creation for critical findings
- Integration with Windsurf Core runtime
"""

import asyncio
import json
import os
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Try to import aiohttp, fallback to urllib if not available
try:
    import aiohttp

    AIOHTTP_AVAILABLE = True
except ImportError:
    import urllib.parse
    import urllib.request

    AIOHTTP_AVAILABLE = False

# Import our core systems
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from autonomous_qa_system import AutonomousQASystem
from runtime.windsurf_core import Action, ActionType, WindsurfCore
from user_psychology_simulator import UserPsychologySimulator


@dataclass
class GitHubEvent:
    """Represents a GitHub webhook event."""

    event_type: str
    repository: Dict[str, Any]
    pull_request: Optional[Dict[str, Any]] = None
    commit: Optional[Dict[str, Any]] = None
    payload: Dict[str, Any] = None


class GitHubIntegration:
    """
    GitHub integration for autonomous QA testing.

    Provides webhook handling, automated testing triggers,
    and PR status updates with comprehensive QA results.
    """

    def __init__(self, project_path: str, github_token: str = None):
        self.project_path = Path(project_path)
        self.github_token = github_token or os.getenv("GITHUB_TOKEN")
        self.windsurf_core = WindsurfCore(str(project_path))
        self.qa_system = AutonomousQASystem(Path(project_path))
        self.psychology_simulator = UserPsychologySimulator(Path(project_path))

        # Configuration
        self.config_file = self.project_path / ".github_qa_config.json"
        self.webhook_secret = os.getenv("GITHUB_WEBHOOK_SECRET")

        self._load_config()

    def _load_config(self):
        """Load GitHub integration configuration."""
        default_config = {
            "enabled": True,
            "test_on_pr": True,
            "test_on_push": True,
            "test_on_commit": False,
            "auto_comment": True,
            "auto_status": True,
            "block_merge_on_critical": True,
            "test_patterns": {
                "include_files": ["*.py", "*.js", "*.ts", "*.svelte"],
                "exclude_files": ["test_*.py", "*.test.js", "node_modules/*"],
                "exclude_paths": ["venv/*", ".git/*", "dist/*"],
            },
        }

        if self.config_file.exists():
            try:
                with open(self.config_file, "r") as f:
                    config = json.load(f)
                    # Merge with defaults
                    default_config.update(config)
            except Exception as e:
                print(f"⚠️  Error loading config: {e}")

        self.config = default_config

        # Save config if it didn't exist
        if not self.config_file.exists():
            with open(self.config_file, "w") as f:
                json.dump(default_config, f, indent=2)

    async def handle_webhook(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle incoming GitHub webhook event.

        Args:
            event_data: GitHub webhook payload

        Returns:
            Response data
        """
        event_type = event_data.get("x-github-event", "unknown")

        print(f"🔔 GitHub Event: {event_type}")

        if event_type == "pull_request" and self.config["test_on_pr"]:
            return await self._handle_pull_request(event_data)
        elif event_type == "push" and self.config["test_on_push"]:
            return await self._handle_push(event_data)
        else:
            return {
                "status": "ignored",
                "reason": f"Event type {event_type} not configured",
            }

    async def _handle_pull_request(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle pull request event."""
        pr_data = event_data.get("pull_request", {})

        if not pr_data:
            return {"status": "error", "reason": "No PR data found"}

        action = event_data.get("action")
        pr_number = pr_data.get("number")
        repo_name = pr_data.get("head", {}).get("repo", {}).get("full_name")

        print(f"🔄 PR #{pr_number} in {repo_name}: {action}")

        # Only test on opened, synchronize, or reopened
        if action not in ["opened", "synchronize", "reopened"]:
            return {"status": "ignored", "reason": f"Action {action} not tested"}

        try:
            # Set PR status to pending
            await self._set_pr_status(
                repo_name, pr_number, "pending", "Starting autonomous QA testing..."
            )

            # Get PR diff and changed files
            changed_files = await self._get_pr_changed_files(repo_name, pr_number)

            # Run comprehensive testing
            test_results = await self._run_github_testing(changed_files, pr_data)

            # Update PR status with results
            await self._update_pr_with_results(repo_name, pr_number, test_results)

            return {
                "status": "success",
                "pr_number": pr_number,
                "test_results": test_results,
            }

        except Exception as e:
            print(f"❌ PR testing failed: {e}")
            await self._set_pr_status(
                repo_name, pr_number, "error", f"Testing failed: {e}"
            )
            return {"status": "error", "reason": str(e)}

    async def _handle_push(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle push event."""
        push_data = event_data.get("push", {})

        if not push_data:
            return {"status": "error", "reason": "No push data found"}

        repo_name = push_data.get("repository", {}).get("full_name")
        branch = push_data.get("ref", "").replace("refs/heads/", "")
        commits = push_data.get("commits", [])

        print(f"📥 Push to {repo_name}/{branch}: {len(commits)} commits")

        try:
            # Get changed files from latest commit
            if commits:
                latest_commit = commits[-1]
                changed_files = await self._get_commit_changed_files(
                    repo_name, latest_commit.get("id")
                )

                # Run testing on changed files
                test_results = await self._run_github_testing(changed_files, push_data)

                # Create check status for commit
                await self._set_commit_status(
                    repo_name, latest_commit.get("id"), test_results
                )

                return {
                    "status": "success",
                    "branch": branch,
                    "commit_count": len(commits),
                    "test_results": test_results,
                }

            return {"status": "ignored", "reason": "No commits to test"}

        except Exception as e:
            print(f"❌ Push testing failed: {e}")
            return {"status": "error", "reason": str(e)}

    async def _get_pr_changed_files(self, repo_name: str, pr_number: int) -> List[str]:
        """Get list of changed files in PR."""
        if not self.github_token:
            print("⚠️  No GitHub token, using mock data")
            return ["frontend_architect_agent.py", "autonomous_qa_system.py"]

        if AIOHTTP_AVAILABLE:
            # GitHub API call with aiohttp
            url = f"https://api.github.com/repos/{repo_name}/pulls/{pr_number}/files"
            headers = {
                "Authorization": f"token {self.github_token}",
                "Accept": "application/vnd.github.v3+json",
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        files_data = await response.json()
                        return [file.get("filename") for file in files_data]
                    else:
                        print(f"⚠️  GitHub API error: {response.status}")
                        return []
        else:
            # Fallback to urllib
            url = f"https://api.github.com/repos/{repo_name}/pulls/{pr_number}/files"
            request = urllib.request.Request(url)
            request.add_header("Authorization", f"token {self.github_token}")
            request.add_header("Accept", "application/vnd.github.v3+json")

            try:
                with urllib.request.urlopen(request) as response:
                    if response.status == 200:
                        files_data = json.loads(response.read().decode())
                        return [file.get("filename") for file in files_data]
                    else:
                        print(f"⚠️  GitHub API error: {response.status}")
                        return []
            except Exception as e:
                print(f"⚠️  GitHub API request failed: {e}")
                return []

    async def _get_commit_changed_files(
        self, repo_name: str, commit_sha: str
    ) -> List[str]:
        """Get list of changed files in commit."""
        if not self.github_token:
            print("⚠️  No GitHub token, using mock data")
            return ["runtime/windsurf_core.py", "examples/qa_windsurf_integration.py"]

        if AIOHTTP_AVAILABLE:
            # GitHub API call with aiohttp
            url = f"https://api.github.com/repos/{repo_name}/commits/{commit_sha}"
            headers = {
                "Authorization": f"token {self.github_token}",
                "Accept": "application/vnd.github.v3+json",
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        commit_data = await response.json()
                        files = commit_data.get("files", [])
                        return [file.get("filename") for file in files]
                    else:
                        print(f"⚠️  GitHub API error: {response.status}")
                        return []
        else:
            # Fallback to urllib
            url = f"https://api.github.com/repos/{repo_name}/commits/{commit_sha}"
            request = urllib.request.Request(url)
            request.add_header("Authorization", f"token {self.github_token}")
            request.add_header("Accept", "application/vnd.github.v3+json")

            try:
                with urllib.request.urlopen(request) as response:
                    if response.status == 200:
                        commit_data = json.loads(response.read().decode())
                        files = commit_data.get("files", [])
                        return [file.get("filename") for file in files]
                    else:
                        print(f"⚠️  GitHub API error: {response.status}")
                        return []
            except Exception as e:
                print(f"⚠️  GitHub API request failed: {e}")
                return []

    async def _run_github_testing(
        self, changed_files: List[str], event_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run comprehensive testing on changed files."""
        print(f"🧪 Running autonomous QA on {len(changed_files)} changed files")

        # Filter files based on configuration
        test_files = self._filter_files_for_testing(changed_files)

        if not test_files:
            return {
                "status": "skipped",
                "reason": "No files match testing patterns",
                "files_tested": 0,
            }

        # Run QA system on filtered files
        qa_results = []
        ux_results = []

        for file_path in test_files:
            full_path = self.project_path / file_path
            if full_path.exists() and full_path.suffix == ".py":
                # Run QA analysis
                qa_result = await self._analyze_file_with_qa(full_path)
                qa_results.append(qa_result)

                # Run psychology simulation
                ux_result = await self._analyze_file_with_psychology(full_path)
                ux_results.append(ux_result)

        # Generate comprehensive report
        return {
            "status": "completed",
            "files_tested": len(test_files),
            "qa_results": qa_results,
            "ux_results": ux_results,
            "summary": self._generate_test_summary(qa_results, ux_results),
            "recommendations": self._generate_recommendations(qa_results, ux_results),
        }

    def _filter_files_for_testing(self, files: List[str]) -> List[str]:
        """Filter files based on configuration patterns."""
        import fnmatch

        test_files = []

        for file_path in files:
            # Check include patterns
            included = any(
                fnmatch.fnmatch(file_path, pattern)
                for pattern in self.config["test_patterns"]["include_files"]
            )

            # Check exclude patterns
            excluded = any(
                fnmatch.fnmatch(file_path, pattern)
                for pattern in self.config["test_patterns"]["exclude_files"]
            )

            # Check exclude paths
            path_excluded = any(
                fnmatch.fnmatch(file_path, pattern)
                for pattern in self.config["test_patterns"]["exclude_paths"]
            )

            if included and not excluded and not path_excluded:
                test_files.append(file_path)

        return test_files

    async def _analyze_file_with_qa(self, file_path: Path) -> Dict[str, Any]:
        """Analyze file with autonomous QA system."""
        try:
            # Use Windsurf Core for governed analysis
            context = {
                "file_path": str(file_path),
                "analysis_type": "qa",
                "governance": True,
            }

            actions = await self.windsurf_core.execute_goal(
                f"Analyze {file_path.name} for QA issues", context
            )

            return {"file": str(file_path), "qa_actions": len(actions), "success": True}

        except Exception as e:
            return {
                "file": str(file_path),
                "qa_actions": 0,
                "success": False,
                "error": str(e),
            }

    async def _analyze_file_with_psychology(self, file_path: Path) -> Dict[str, Any]:
        """Analyze file with user psychology simulator."""
        try:
            # Run psychology simulation
            results = await self.psychology_simulator.simulate_user_interactions(
                file_path
            )

            return {
                "file": str(file_path),
                "ux_issues": len(results.get("all_issues", [])),
                "user_types_tested": len(results.get("issues_by_user_type", {})),
                "success": True,
            }

        except Exception as e:
            return {
                "file": str(file_path),
                "ux_issues": 0,
                "user_types_tested": 0,
                "success": False,
                "error": str(e),
            }

    def _generate_test_summary(
        self, qa_results: List[Dict], ux_results: List[Dict]
    ) -> Dict[str, Any]:
        """Generate comprehensive test summary."""
        total_qa_actions = sum(r.get("qa_actions", 0) for r in qa_results)
        total_ux_issues = sum(r.get("ux_issues", 0) for r in ux_results)
        total_user_types = sum(r.get("user_types_tested", 0) for r in ux_results)

        # Count issue types
        qa_success_count = sum(1 for r in qa_results if r.get("success"))
        ux_success_count = sum(1 for r in ux_results if r.get("success"))

        return {
            "total_files_tested": len(qa_results) + len(ux_results),
            "qa_analyses": len(qa_results),
            "ux_analyses": len(ux_results),
            "total_qa_actions": total_qa_actions,
            "total_ux_issues": total_ux_issues,
            "total_user_types_tested": total_user_types,
            "qa_success_rate": qa_success_count / len(qa_results) if qa_results else 0,
            "ux_success_rate": ux_success_count / len(ux_results) if ux_results else 0,
            "critical_issues": self._count_critical_issues(qa_results, ux_results),
        }

    def _count_critical_issues(
        self, qa_results: List[Dict], ux_results: List[Dict]
    ) -> int:
        """Count critical issues across all results."""
        critical_count = 0

        # Critical QA issues
        for result in qa_results:
            if not result.get("success"):
                critical_count += 1

        # Critical UX issues (high frustration)
        for result in ux_results:
            if result.get("ux_issues", 0) > 5:  # Threshold for critical
                critical_count += 1

        return critical_count

    def _generate_recommendations(
        self, qa_results: List[Dict], ux_results: List[Dict]
    ) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []

        # QA recommendations
        failed_qa = [r for r in qa_results if not r.get("success")]
        if failed_qa:
            recommendations.append("🔧 Fix QA analysis failures before merge")

        # UX recommendations
        high_ux_files = [r for r in ux_results if r.get("ux_issues", 0) > 3]
        if high_ux_files:
            recommendations.append(
                "🧠 Address user experience issues in high-priority files"
            )

        # Psychology recommendations
        total_ux_issues = sum(r.get("ux_issues", 0) for r in ux_results)
        if total_ux_issues > 10:
            recommendations.append("📋 Consider user testing for complex workflows")

        # Governance recommendations
        if len(failed_qa) > 0 or len(high_ux_files) > 0:
            recommendations.append(
                "🛡️  Review and update .agent_rules for better governance"
            )

        return recommendations

    async def _set_pr_status(
        self, repo_name: str, pr_number: int, status: str, description: str
    ):
        """Set PR status on GitHub."""
        if not self.github_token:
            print(f"⚠️  Mock PR #{pr_number} status: {status} - {description}")
            return

        if AIOHTTP_AVAILABLE:
            url = f"https://api.github.com/repos/{repo_name}/statuses"
            data = {
                "state": status,
                "target_url": f"https://github.com/{repo_name}/pull/{pr_number}",
                "description": description,
                "context": "autonomous-qa",
            }

            headers = {
                "Authorization": f"token {self.github_token}",
                "Accept": "application/vnd.github.v3+json",
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data, headers=headers) as response:
                    if response.status == 201:
                        print(f"✅ PR #{pr_number} status set to {status}")
                    else:
                        print(f"⚠️  Failed to set PR status: {response.status}")
        else:
            print(f"⚠️  Mock PR #{pr_number} status: {status} - {description}")

    async def _set_commit_status(
        self, repo_name: str, commit_sha: str, test_results: Dict[str, Any]
    ):
        """Set commit status on GitHub."""
        if not self.github_token:
            print(
                f"⚠️  Mock commit {commit_sha[:8]} status: {test_results['summary']['status']}"
            )
            return

        summary = test_results.get("summary", {})
        status = "success" if summary.get("critical_issues", 0) == 0 else "failure"

        if AIOHTTP_AVAILABLE:
            url = f"https://api.github.com/repos/{repo_name}/statuses/{commit_sha}"
            data = {
                "state": status,
                "target_url": f"https://github.com/{repo_name}/commits/{commit_sha}",
                "description": f"Autonomous QA: {summary.get('total_files_tested', 0)} files tested",
                "context": "autonomous-qa",
            }

            headers = {
                "Authorization": f"token {self.github_token}",
                "Accept": "application/vnd.github.v3+json",
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data, headers=headers) as response:
                    if response.status == 201:
                        print(f"✅ Commit {commit_sha[:8]} status set to {status}")
                    else:
                        print(f"⚠️  Failed to set commit status: {response.status}")
        else:
            print(f"⚠️  Mock commit {commit_sha[:8]} status: {status}")

    async def _update_pr_with_results(
        self, repo_name: str, pr_number: int, test_results: Dict[str, Any]
    ):
        """Update PR with test results."""
        if not self.config["auto_comment"]:
            return

        summary = test_results.get("summary", {})
        recommendations = test_results.get("recommendations", [])

        # Create comment body
        comment_body = f"""## 🤖 Autonomous QA Test Results

**Summary:**
- 📁 Files Tested: {summary.get('total_files_tested', 0)}
- 🧪 QA Analyses: {summary.get('qa_analyses', 0)}
- 🧠 UX Analyses: {summary.get('ux_analyses', 0)}
- ⚠️  Critical Issues: {summary.get('critical_issues', 0)}

**Results:**
- ✅ QA Success Rate: {summary.get('qa_success_rate', 0):.1%}
- ✅ UX Success Rate: {summary.get('ux_success_rate', 0):.1%}

**Recommendations:**
{chr(10).join(f"- {rec}" for rec in recommendations)}

---
🤖 *Powered by Windsurf Core + Autonomous QA Psychology*
"""

        await self._create_pr_comment(repo_name, pr_number, comment_body)

    async def _create_pr_comment(self, repo_name: str, pr_number: int, body: str):
        """Create comment on PR."""
        if not self.github_token:
            print(f"⚠️  Mock PR #{pr_number} comment created")
            return

        if AIOHTTP_AVAILABLE:
            url = (
                f"https://api.github.com/repos/{repo_name}/issues/{pr_number}/comments"
            )
            data = {"body": body}

            headers = {
                "Authorization": f"token {self.github_token}",
                "Accept": "application/vnd.github.v3+json",
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data, headers=headers) as response:
                    if response.status == 201:
                        print(f"💬 PR #{pr_number} comment created")
                    else:
                        print(f"⚠️  Failed to create PR comment: {response.status}")
        else:
            print(f"⚠️  Mock PR #{pr_number} comment created")

    def get_webhook_server_config(self) -> Dict[str, Any]:
        """Get webhook server configuration."""
        return {
            "host": "0.0.0.0",
            "port": 8080,
            "path": "/webhook/github",
            "secret": self.webhook_secret,
            "ssl_context": None,  # For development; use proper SSL in production
        }


# Usage example
if __name__ == "__main__":
    import asyncio

    async def demo():
        # Initialize GitHub integration
        github_integration = GitHubIntegration(
            "/Users/johannesschreiber/PycharmProjects/PythonProject10"
        )

        print("🚀 GitHub Integration Demo")
        print("=" * 40)

        # Show configuration
        config = github_integration.config
        print(f"📋 Configuration:")
        print(f"   Enabled: {config['enabled']}")
        print(f"   Test on PR: {config['test_on_pr']}")
        print(f"   Test on Push: {config['test_on_push']}")
        print(f"   Auto Comment: {config['auto_comment']}")
        print(f"   Block Merge on Critical: {config['block_merge_on_critical']}")

        # Mock webhook event
        mock_pr_event = {
            "pull_request": {
                "number": 123,
                "title": "Add new feature",
                "head": {"repo": {"full_name": "user/repo"}},
            },
            "action": "opened",
        }

        # Handle mock event
        result = await github_integration.handle_webhook(mock_pr_event)
        print(f"📊 Result: {result}")

    asyncio.run(demo())
