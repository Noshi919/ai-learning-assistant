from supabase import create_client, Client
from app.config import settings
from typing import Optional, List, Dict, Any
from datetime import datetime
import json


class SupabaseDB:
    """Supabase database client wrapper."""
    
    def __init__(self):
        if settings.demo_mode:
            print("Running in DEMO MODE: Supabase connection bypassed")
            self.client = None
            return
            
        self.client: Client = create_client(
            settings.supabase_url,
            settings.supabase_key
        )
    
    # Learner Profile Methods
    async def get_learner_profile(self, learner_id: str) -> Optional[Dict[str, Any]]:
        """Get learner profile by ID."""
        if settings.demo_mode:
            return {"id": "demo_user", "name": "Demo Learner"}
        try:
            response = self.client.table("learner_profiles").select("*").eq("id", learner_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error fetching learner profile: {e}")
            return None

    async def get_learner_profile_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get learner profile by email."""
        if settings.demo_mode:
            return None
        try:
            response = self.client.table("learner_profiles").select("*").eq("email", email).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error fetching learner profile by email: {e}")
            return None
    
    async def create_learner_profile(self, profile_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create or update a learner profile."""
        try:
            # Use upsert to handle existing email
            # We specify on_conflict='email' to ensure it uses the unique email constraint
            response = self.client.table("learner_profiles").upsert(
                profile_data, 
                on_conflict="email"
            ).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating/updating learner profile: {e}")
            return None
    
    async def update_learner_profile(self, learner_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update learner profile."""
        try:
            updates["updated_at"] = datetime.now().isoformat()
            response = self.client.table("learner_profiles").update(updates).eq("id", learner_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error updating learner profile: {e}")
            return None
    
    # Study Plan Methods
    async def create_study_plan(self, plan_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new study plan."""
        try:
            response = self.client.table("study_plans").insert(plan_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating study plan: {e}")
            return None
    
    async def get_active_study_plan(self, learner_id: str) -> Optional[Dict[str, Any]]:
        """Get active study plan for a learner."""
        if settings.demo_mode:
            return {"subject": "Computer Science", "goal": "Learn Python"}
        try:
            response = self.client.table("study_plans")\
                .select("*")\
                .eq("learner_id", learner_id)\
                .eq("status", "active")\
                .order("created_at", desc=True)\
                .limit(1)\
                .execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error fetching study plan: {e}")
            return None
    
    # Progress Logging
    async def log_progress(self, progress_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Log learner progress."""
        try:
            response = self.client.table("progress_logs").insert(progress_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error logging progress: {e}")
            return None
    
    async def get_progress_logs(self, learner_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get progress logs for a learner."""
        try:
            response = self.client.table("progress_logs")\
                .select("*")\
                .eq("learner_id", learner_id)\
                .order("logged_at", desc=True)\
                .limit(limit)\
                .execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error fetching progress logs: {e}")
            return []
    
    # Assessment Methods
    async def save_assessment_result(self, result_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Save assessment result."""
        try:
            response = self.client.table("assessment_results").insert(result_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error saving assessment result: {e}")
            return None
    
    async def get_assessment_results(self, learner_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Get assessment results for a learner."""
        try:
            response = self.client.table("assessment_results")\
                .select("*")\
                .eq("learner_id", learner_id)\
                .order("completed_at", desc=True)\
                .limit(limit)\
                .execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error fetching assessment results: {e}")
            return []
    
    # Conversation History
    async def save_conversation_message(self, message_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Save conversation message."""
        if settings.demo_mode:
            return message_data
        try:
            response = self.client.table("conversation_history").insert(message_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error saving conversation message: {e}")
            return None
    
    async def get_conversation_history(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get conversation history for a session."""
        if settings.demo_mode:
            return []
        try:
            response = self.client.table("conversation_history")\
                .select("*")\
                .eq("session_id", session_id)\
                .order("created_at", desc=False)\
                .limit(limit)\
                .execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error fetching conversation history: {e}")
            return []
    
    # Content Interaction
    async def log_content_interaction(self, interaction_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Log content interaction."""
        try:
            response = self.client.table("content_interactions").insert(interaction_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error logging content interaction: {e}")
            return None


# Global database instance
db = SupabaseDB()
