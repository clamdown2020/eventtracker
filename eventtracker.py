from datetime import datetime
from typing import Dict, List, Optional
from collections import defaultdict
import pandas as pd


class AnalyticsTracker:
    """
    A class to track user events with flexible preprocessing capabilities.
    
    Attributes:
        config (dict): Preprocessing configuration
        events (list): List of all recorded events
        user_events (DataFrame): DataFrame storing all user events
        event_type_counts (defaultdict): Counts occurrences of each event type
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the AnalyticsTracker with optional preprocessing config.
        
        Args:
            config (dict, optional): Configuration for preprocessing.
                Example: {"filter": ["ad_click", "error"]}
        """
        self.config = config or {}
        self.events = []
        # Initialize empty DataFrame with columns
        self.user_events = pd.DataFrame(columns=['timestamp', 'event_type', 'user_id'])
        self.event_type_counts = defaultdict(int)
        
        # Extract filter list from config
        self.filtered_event_types = set(self.config.get("filter", []))
    
    def _should_record_event(self, event_type: str) -> bool:
        """
        Check if an event should be recorded based on preprocessing rules.
        
        Args:
            event_type (str): The type of event
            
        Returns:
            bool: True if event should be recorded, False otherwise
        """
        # Filter out events that are in the filter list
        return event_type not in self.filtered_event_types
    
    def record_event(self, event_type: str, user_id: str) -> bool:
        """
        Record a new event if it passes preprocessing rules.
        
        Args:
            event_type (str): Type of the event (e.g., "click", "view")
            user_id (str): Identifier for the user
            
        Returns:
            bool: True if event was recorded, False if filtered out
        """
        if not self._should_record_event(event_type):
            return False
        
        event = {
            "timestamp": datetime.now(),
            "event_type": event_type,
            "user_id": user_id
        }
        
        # Store event in multiple data structures for efficient queries
        self.events.append(event)
        # Add event to DataFrame using pd.concat (more efficient than append)
        new_row = pd.DataFrame([event])
        self.user_events = pd.concat([self.user_events, new_row], ignore_index=True)
        self.event_type_counts[event_type] += 1
        
        return True
    
    def get_user_events(self, user_id: str) -> List[Dict]:
        """
        Get all events for a specific user.
        
        Args:
            user_id (str): The user identifier
            
        Returns:
            list: List of events for the user (as dictionaries)
        """
        user_df = self.user_events[self.user_events['user_id'] == user_id]
        return user_df.to_dict('records')
    
    def get_event_count(self, event_type: str) -> int:
        """
        Get the count of how many times an event type has been recorded.
        
        Args:
            event_type (str): The type of event
            
        Returns:
            int: Number of times the event has been recorded
        """
        return self.event_type_counts[event_type]
    
    def get_most_active_user(self) -> Optional[str]:
        """
        Get the user ID with the most recorded events.
        
        Returns:
            str or None: User ID with most events, or None if no events recorded
        """
        if self.user_events.empty:
            return None
        
        # Use pandas value_counts to find most active user
        return self.user_events['user_id'].value_counts().idxmax()


# Example usage
if __name__ == "__main__":
    # Initialize tracker with filter config
    config = {
        "filter": ["ad_click", "error"]
    }
    tracker = AnalyticsTracker(config)
    
    # Record various events
    tracker.record_event("page_view", "user_123")
    tracker.record_event("click", "user_123")
    tracker.record_event("ad_click", "user_123")  # This will be filtered
    tracker.record_event("page_view", "user_456")
    tracker.record_event("click", "user_123")
    tracker.record_event("error", "user_456")  # This will be filtered
    tracker.record_event("view", "user_789")
    
    # Query the tracker
    print(f"User 123 events: {len(tracker.get_user_events('user_123'))}")
    print(f"Page view count: {tracker.get_event_count('page_view')}")
    print(f"Most active user: {tracker.get_most_active_user()}")
    
    # Show filtered events weren't recorded
    print(f"Ad click count: {tracker.get_event_count('ad_click')}")  # Should be 0
    
    # Display the DataFrame (bonus)
    print("\nAll events DataFrame:")
    print(tracker.user_events)