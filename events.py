import json
import os
import datetime

EVENTS_FILE = "events.json"

class EventManager:
    def __init__(self):
        self.events_file = EVENTS_FILE
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        if not os.path.exists(self.events_file):
            with open(self.events_file, 'w') as f:
                json.dump({}, f)

    def _load_events(self):
        try:
            with open(self.events_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def _save_events(self, events):
        with open(self.events_file, 'w') as f:
            json.dump(events, f, indent=4)

    def get_events_for_day(self, year, month, day):
        """Returns a list of events for a specific day.
        Returns list of dicts: {'title': str, 'user_ids': list, 'start_time': str, 'end_time': str, 'is_all_day': bool}
        """
        events_data = self._load_events()
        date_key = f"{year}-{month:02d}-{day:02d}"
        raw_events = events_data.get(date_key, [])
        
        processed_events = []
        for evt in raw_events:
            if isinstance(evt, str):
                # Legacy format: just a string -> All Day
                processed_events.append({
                    "title": evt, 
                    "user_ids": [],
                    "start_time": "",
                    "end_time": "",
                    "is_all_day": True
                })
            elif isinstance(evt, dict):
                # Ensure all fields exist
                if "is_all_day" not in evt:
                    evt["is_all_day"] = True # Default to all day if missing
                if "start_time" not in evt:
                    evt["start_time"] = ""
                if "end_time" not in evt:
                    evt["end_time"] = ""
                processed_events.append(evt)
        
        # Sort events: All day first, then by start time
        processed_events.sort(key=lambda x: (not x["is_all_day"], x["start_time"]))
        
        return processed_events

    def get_all_events(self):
        """Returns all events as a dictionary."""
        # We might want to normalize this too, but for now raw is fine for the web list
        # The web list template will need to handle both strings and dicts
        return self._load_events()

    def add_event(self, date_str, title, user_ids=None, start_time="", end_time="", is_all_day=True):
        """Adds an event. date_str should be YYYY-MM-DD."""
        if user_ids is None:
            user_ids = []
            
        events = self._load_events()
        if date_str not in events:
            events[date_str] = []
            
        new_event = {
            "title": title,
            "user_ids": user_ids,
            "start_time": start_time,
            "end_time": end_time,
            "is_all_day": is_all_day
        }
        events[date_str].append(new_event)
        self._save_events(events)

    def delete_event(self, date_str, index):
        """Deletes an event at a specific index for a date."""
        events = self._load_events()
        if date_str in events:
            if 0 <= index < len(events[date_str]):
                events[date_str].pop(index)
                if not events[date_str]: # Cleanup empty days
                    del events[date_str]
                self._save_events(events)

