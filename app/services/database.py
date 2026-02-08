from supabase import create_client, Client
from app.core.config import settings
from typing import Any, Dict
import traceback

class DatabaseService:
    def __init__(self):
        """
        Why initialization?
        We create a 'Client' that knows our Supabase URL and Key.
        This client is the bridge between our Python code and the Cloud Database.
        """
        try:
            self.supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
            self.enabled = True
        except Exception as e:
            print(f"Warning: Failed to initialize Supabase client: {e}")
            self.enabled = False

    async def create_session(self, user_id: str, session_id: str):
        """
        Potential Doubt: 'Do I need to check if the session exists?'
        Answer: In a real app, yes. Here, we use upsert (Update or Insert) 
        to ensure we don't crash if the user refreshes the page.
        """
        if not self.enabled:
            print(f"DB Disabled: Would create session for {user_id}")
            return None
            
        try:
            data = {
                "id": session_id,
                "user_id": user_id,
            }
            return self.supabase.table("sessions").upsert(data).execute()
        except Exception as e:
            print(f"Database Error (create_session): {e}")
            return None

    async def log_event(self, session_id: str, event_type: str, content: Dict[str, Any]):
        """
        Why use JSONB for content?
        Answer: It's flexible. A 'user_message' might just be text,
        but a 'tool_call' might have function names and arguments.
        JSONB handles both without changing the table structure.
        """
        if not self.enabled:
            print(f"DB Disabled: Log Event [{event_type}] for {session_id}")
            return None

        try:
            data = {
                "session_id": session_id,
                "event_type": event_type,
                "content": content
            }
            return self.supabase.table("event_logs").insert(data).execute()
        except Exception as e:
            print(f"Database Error (log_event): {e}")
            return None

    async def update_session_end(self, session_id: str, summary: str):
        """
        This is called by the background task.
        It updates the end_time and saves the generated summary.
        """
        if not self.enabled:
            print(f"DB Disabled: Update Session End for {session_id}")
            return None

        try:
            import datetime
            data = {
                "end_time": datetime.datetime.now().isoformat(),
                "summary": summary
            }
            return self.supabase.table("sessions").update(data).eq("id", session_id).execute()
        except Exception as e:
            print(f"Database Error (update_session_end): {e}")
            return None

    async def get_session_logs(self, session_id: str):
        """
        Why fetch logs?
        To generate a summary, the AI needs to read the transcript of the 
        entire session from the database.
        """
        if not self.enabled:
            print(f"DB Disabled: Fetching logs for {session_id} - returning empty list")
            return []

        try:
            return self.supabase.table("event_logs").select("*").eq("session_id", session_id).order("created_at").execute()
        except Exception as e:
            print(f"Database Error (get_session_logs): {e}")
            return []

# Singleton instance
db_service = DatabaseService()

