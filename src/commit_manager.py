#!/usr/bin/env python3
"""
CommitManager - Manages commits for DailyPush
"""

import logging
from datetime import datetime, timezone

from file_manager import FileManager

logger = logging.getLogger(__name__)

class CommitManager:
    def __init__(self, git_manager):
        """
        Initialize CommitManager
        
        Args:
            git_manager: GitManager instance
        """
        self.git_manager = git_manager
        self.file_manager = FileManager(git_manager.repo_path)
        
    def get_random_activity_message(self) -> str:
        """Return a random message for the commit"""
        activities = [
            "Updating documentation",
            "Code improvements",
            "New features",
            "Bug fixes",
            "Daily updates",
            "Performance optimizations",
            "Interface improvements",
            "Data updates",
            "Code refactoring",
            "Architecture improvements",
            "Fine adjustments",
            "Preventive maintenance",
            "General optimizations",
            "Deploy preparation",
            "Security updates"
        ]
        import random
        return random.choice(activities)
    
    def make_commit(self, when: datetime, seq: int) -> bool:
        """Create one commit dated on `when` (UTC). seq keeps the file unique."""
        try:
            is_first_commit = self.git_manager.is_first_commit()
            path = self.file_manager.create_daily_file(when, seq)
            rel = path.relative_to(self.git_manager.repo_path).as_posix()
            self.git_manager.repo.git.add("--force", "--", rel)

            if is_first_commit:
                message = "First commit - DailyPush setup"
                logger.info("Creating first commit...")
            else:
                message = self.get_random_activity_message()

            moment = when.astimezone(timezone.utc)
            date_str = moment.strftime("%Y-%m-%d %H:%M:%S +0000")
            with self.git_manager.repo.git.custom_environment(
                GIT_AUTHOR_DATE=date_str,
                GIT_COMMITTER_DATE=date_str,
            ):
                self.git_manager.repo.git.commit("-m", message)
            commit = self.git_manager.repo.head.commit
            logger.info(f"Commit completed: {commit.hexsha[:8]} - {message}")
            return True

        except Exception as e:
            logger.error(f"Error making commit: {e}")
            return False
    
    def should_push_to_github(self) -> tuple[bool, int, int]:
        """
        Check if should push to GitHub
        
        Returns:
            (should_push, total_commits, remaining_commits)
        """
        total_commits = self.git_manager.get_total_commits()
        
        # Define random limit between 25 and 30 commits
        if not hasattr(self, '_push_threshold'):
            import random
            self._push_threshold = random.randint(25, 30)
            logger.info(f"🎯 Commit limit set: {self._push_threshold}")
        
        # Push when limit is reached
        if total_commits >= self._push_threshold:
            return True, total_commits, 0
        
        # Calculate how many commits still needed
        commits_needed = self._push_threshold - total_commits
        return False, total_commits, commits_needed
