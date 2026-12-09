#!/usr/bin/env python3
"""
DailyPush - Main class for managing automated commits
"""

import logging
from datetime import datetime, timezone
from pathlib import Path

from git_manager import GitManager
from commit_manager import CommitManager
from file_manager import FileManager
from sens_pattern import commits_needed, target_for

logger = logging.getLogger(__name__)

class DailyPush:
    def __init__(self, repo_path: str = "."):
        """
        Initialize DailyPush
        
        Args:
            repo_path: Path to Git repository
        """
        self.repo_path = Path(repo_path).resolve()
        
        # Initialize managers
        self.git_manager = GitManager(self.repo_path)
        self.commit_manager = CommitManager(self.git_manager)
        self.file_manager = FileManager(self.repo_path)
        
        # Initialize repository
        self.initialize_repo()
        
    def initialize_repo(self):
        """Initialize Git repository or create new one if needed"""
        try:
            self.git_manager.initialize_repo()
            logger.info(f"Repository initialized: {self.repo_path}")
        except Exception as e:
            logger.error(f"Error initializing repository: {e}")
            raise
    
    def daily_routine(self):
        """Paint today's square (and any missed days) then push."""
        logger.info("Starting daily routine...")
        today = datetime.now(timezone.utc).date()
        counts = self.git_manager.count_by_author_day()
        plan = commits_needed(counts, today)

        if not plan:
            target = target_for(today)
            logger.info(
                "Targets already met through %s (today wants %s).",
                today.isoformat(),
                target,
            )
            return True

        made = 0
        for day, amount in plan:
            logger.info("Painting %s with %s commit(s)...", day.isoformat(), amount)
            already = counts.get(day, 0)
            for offset in range(amount):
                seq = already + offset + 1
                when = datetime(
                    day.year, day.month, day.day, 12, 0, min(seq, 59), tzinfo=timezone.utc
                )
                if not self.commit_manager.make_commit(when, seq):
                    logger.error("Failed while painting %s", day.isoformat())
                    self._push()
                    return False
                made += 1

        logger.info("Created %s commit(s).", made)
        self._push()
        return True

    def _push(self):
        try:
            if self.git_manager.push_to_remote():
                logger.info("Push completed.")
            else:
                logger.warning("Push failed")
        except Exception as e:
            logger.warning(f"Push failed: {e}")
