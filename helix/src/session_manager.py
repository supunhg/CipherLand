"""
Session Manager
Handles session lifecycle, storage, and state management.
"""

import time
import secrets
from typing import Dict, Optional, Any
from dataclasses import dataclass, field
from threading import Lock


@dataclass
class SessionData:
    """Data structure for a session."""
    
    session_id: str
    created_at: float
    expires_at: float
    
    # Handshake data
    client_public: Optional[bytes] = None
    server_private: Optional[Any] = None  # ec.EllipticCurvePrivateKey
    server_public: Optional[bytes] = None
    client_nonce: Optional[bytes] = None
    server_nonce: Optional[bytes] = None
    
    # Derived keys
    ecdh_secret: Optional[bytes] = None
    temp_key: Optional[bytes] = None
    session_key: Optional[bytes] = None
    
    # DNA certificates
    server_dna_cert: Optional[str] = None
    client_dna_cert: Optional[str] = None
    
    # State tracking
    handshake_complete: bool = False
    message_counter: int = 0
    last_activity: float = field(default_factory=time.time)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


class SessionManager:
    """Manages active sessions."""
    
    def __init__(self, default_timeout: int = 3600):
        """
        Initialize session manager.
        
        Args:
            default_timeout: Default session timeout in seconds
        """
        self.sessions: Dict[str, SessionData] = {}
        self.default_timeout = default_timeout
        self._lock = Lock()
    
    def create_session(self, timeout: Optional[int] = None) -> SessionData:
        """
        Create a new session.
        
        Args:
            timeout: Session timeout in seconds (uses default if None)
            
        Returns:
            New SessionData object
        """
        session_id = secrets.token_hex(32)
        current_time = time.time()
        timeout = timeout or self.default_timeout
        
        session = SessionData(
            session_id=session_id,
            created_at=current_time,
            expires_at=current_time + timeout
        )
        
        with self._lock:
            self.sessions[session_id] = session
        
        return session
    
    def get_session(self, session_id: str) -> Optional[SessionData]:
        """
        Retrieve a session by ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            SessionData or None if not found/expired
        """
        with self._lock:
            session = self.sessions.get(session_id)
            
            if session is None:
                return None
            
            # Check expiration
            if time.time() > session.expires_at:
                del self.sessions[session_id]
                return None
            
            # Update last activity
            session.last_activity = time.time()
            
            return session
    
    def update_session(self, session_id: str, **kwargs) -> bool:
        """
        Update session data.
        
        Args:
            session_id: Session identifier
            **kwargs: Fields to update
            
        Returns:
            True if successful, False if session not found
        """
        session = self.get_session(session_id)
        
        if session is None:
            return False
        
        with self._lock:
            for key, value in kwargs.items():
                if hasattr(session, key):
                    setattr(session, key, value)
        
        return True
    
    def increment_counter(self, session_id: str) -> int:
        """
        Increment and return message counter for session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            New counter value
            
        Raises:
            ValueError: If session not found
        """
        session = self.get_session(session_id)
        
        if session is None:
            raise ValueError(f"Session {session_id} not found")
        
        with self._lock:
            session.message_counter += 1
            return session.message_counter
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if deleted, False if not found
        """
        with self._lock:
            if session_id in self.sessions:
                # Clear sensitive data
                session = self.sessions[session_id]
                session.ecdh_secret = None
                session.temp_key = None
                session.session_key = None
                session.server_private = None
                
                del self.sessions[session_id]
                return True
            
            return False
    
    def cleanup_expired(self) -> int:
        """
        Remove all expired sessions.
        
        Returns:
            Number of sessions cleaned up
        """
        current_time = time.time()
        expired = []
        
        with self._lock:
            for session_id, session in list(self.sessions.items()):
                if current_time > session.expires_at:
                    expired.append(session_id)
            
            for session_id in expired:
                self.delete_session(session_id)
        
        return len(expired)
    
    def get_session_count(self) -> int:
        """Get number of active sessions."""
        with self._lock:
            return len(self.sessions)
    
    def list_sessions(self) -> list:
        """
        List all active session IDs.
        
        Returns:
            List of session IDs
        """
        with self._lock:
            return list(self.sessions.keys())


# Global session manager instance
_global_session_manager = SessionManager()


def get_session_manager() -> SessionManager:
    """Get the global session manager instance."""
    return _global_session_manager
