"""
Message Manager - Loads and serves random report messages from .txt files.
Each message file contains a different phishing report description
to make automated submissions appear more natural.
"""

import os
import random


class MessageManager:
    """Manages phishing report messages from text files."""

    def __init__(self, messages_dir: str = ""):
        """
        Initialize with path to messages directory.

        Args:
            messages_dir: Absolute path to directory containing .txt message files.
                         If empty, uses default 'data/messages' relative to project root.
        """
        if not messages_dir:
            # Default: data/messages relative to project root
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            messages_dir = os.path.join(project_root, "data", "messages")

        self.messages_dir = messages_dir
        self.messages: list[str] = []
        self._load_messages()

    def _load_messages(self):
        """Load all .txt files from the messages directory."""
        self.messages = []

        if not os.path.exists(self.messages_dir):
            return

        if not os.path.isdir(self.messages_dir):
            return

        for filename in sorted(os.listdir(self.messages_dir)):
            if filename.lower().endswith(".txt"):
                filepath = os.path.join(self.messages_dir, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        content = f.read().strip()
                        if content:
                            self.messages.append(content)
                except (IOError, OSError, UnicodeDecodeError):
                    continue

    def get_random_message(self) -> str:
        """
        Return a random message from the loaded messages.

        Returns:
            A random message string, or empty string if no messages loaded.
        """
        if not self.messages:
            return ""
        return random.choice(self.messages)

    def get_message_count(self) -> int:
        """Return the number of loaded messages."""
        return len(self.messages)

    def reload(self):
        """Reload messages from disk (useful if files were added during runtime)."""
        self._load_messages()

    def get_all_messages(self) -> list[str]:
        """Return all loaded messages."""
        return list(self.messages)

    def has_messages(self) -> bool:
        """Check if any messages are loaded."""
        return len(self.messages) > 0
