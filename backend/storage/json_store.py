import json
import os
from typing import Dict, Any, Optional
from datetime import datetime
import uuid


class JSONStorage:
    """Simple JSON-based storage for analysis sessions"""
    
    def __init__(self, data_dir: str = "./data/sessions"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    def _get_session_path(self, session_id: str) -> str:
        """Get file path for a session"""
        return os.path.join(self.data_dir, f"{session_id}.json")
    
    def create_session(self, data: Dict[str, Any]) -> str:
        """
        Create a new session and store data
        
        Args:
            data: Dictionary containing session data
        
        Returns:
            Generated session_id
        """
        session_id = str(uuid.uuid4())
        
        session_data = {
            "session_id": session_id,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            **data
        }
        
        file_path = self._get_session_path(session_id)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False)
        
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve session data by ID
        
        Args:
            session_id: Session identifier
        
        Returns:
            Session data dictionary or None if not found
        """
        file_path = self._get_session_path(session_id)
        
        if not os.path.exists(file_path):
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading session {session_id}: {e}")
            return None
    
    def update_session(self, session_id: str, data: Dict[str, Any]) -> bool:
        """
        Update existing session with new data
        
        Args:
            session_id: Session identifier
            data: New data to merge into session
        
        Returns:
            True if successful, False otherwise
        """
        existing_data = self.get_session(session_id)
        
        if existing_data is None:
            return False
        
        # Merge new data
        existing_data.update(data)
        existing_data['updated_at'] = datetime.now().isoformat()
        
        file_path = self._get_session_path(session_id)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, indent=2, ensure_ascii=False)
        
        return True
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session
        
        Args:
            session_id: Session identifier
        
        Returns:
            True if successful, False otherwise
        """
        file_path = self._get_session_path(session_id)
        
        if not os.path.exists(file_path):
            return False
        
        try:
            os.remove(file_path)
            return True
        except Exception as e:
            print(f"Error deleting session {session_id}: {e}")
            return False
    
    def list_sessions(self, limit: int = 50) -> list:
        """
        List recent sessions
        
        Args:
            limit: Maximum number of sessions to return
        
        Returns:
            List of session metadata
        """
        sessions = []
        
        for filename in os.listdir(self.data_dir):
            if filename.endswith('.json'):
                session_id = filename[:-5]  # Remove .json
                file_path = self._get_session_path(session_id)
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        sessions.append({
                            'session_id': session_id,
                            'created_at': data.get('created_at'),
                            'job_title': data.get('job_description', {}).get('title'),
                            'match_score': data.get('match_analysis', {}).get('overall_match_score')
                        })
                except Exception:
                    continue
        
        # Sort by creation date (most recent first)
        sessions.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        
        return sessions[:limit]
