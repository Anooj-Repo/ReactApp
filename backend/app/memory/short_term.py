from typing import Dict, Any, List, Optional
import json

class ShortTermMemoryManager:
    """Short-term conversational and step-by-step agent checkpoint memory."""
    def __init__(self):
        # Session ID -> List of conversation turns / state dicts
        self.sessions: Dict[str, List[Dict[str, Any]]] = {}

    def add_turn(self, session_id: str, role: str, message: str, metadata: Optional[Dict[str, Any]] = None):
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        self.sessions[session_id].append({
            "role": role,
            "message": message,
            "metadata": metadata or {}
        })

    def get_history(self, session_id: str) -> List[Dict[str, Any]]:
        return self.sessions.get(session_id, [])

    def clear_session(self, session_id: str):
        if session_id in self.sessions:
            del self.sessions[session_id]

# Singleton short-term memory manager
short_term_memory = ShortTermMemoryManager()
