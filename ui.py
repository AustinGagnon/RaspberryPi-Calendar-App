import tkinter as tk
import calendar
import datetime
from config import *

from users import UserManager

class MonthView(tk.Frame):
    def __init__(self, parent, event_manager, user_manager):
        super().__init__(parent, bg=BACKGROUND_COLOR)
        self.event_manager = event_manager
        self.user_manager = user_manager
        self.current_date = datetime.date.today()
        self.cal = calendar.TextCalendar(firstweekday=WEEK_START)
        self._create_widgets()

    def _create_widgets(self):
        # Header (Month Year)
        header_text = self.current_date.strftime("%B %Y")
        self.header_label = tk.Label(
            self, 
            text=header_text, 
            bg=BACKGROUND_COLOR, 
            fg=HEADER_COLOR,
            font=(FONT_FAMILY, HEADER_FONT_SIZE, "bold")
        )
        self.header_label.pack(pady=20)

        # Calendar Grid Frame
        self.grid_frame = tk.Frame(self, bg=BACKGROUND_COLOR)
        self.grid_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Configure grid weights
        for i in range(7):
            self.grid_frame.columnconfigure(i, weight=1)
        for i in range(6): # Max 6 weeks in a month view
            self.grid_frame.rowconfigure(i+1, weight=1)

        # Weekday Headers
        days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
        if WEEK_START == 0:
            days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            
        for i, day in enumerate(days):
            lbl = tk.Label(
                self.grid_frame, 
                text=day, 
                bg=BACKGROUND_COLOR, 
                fg=TEXT_COLOR,
                font=(FONT_FAMILY, DAY_FONT_SIZE, "bold")
            )
            lbl.grid(row=0, column=i, sticky="nsew")

        self.refresh()

    def refresh(self):
        # Update header
        self.current_date = datetime.date.today()
        self.header_label.config(text=self.current_date.strftime("%B %Y"))

        # Clear previous grid cells (skip headers)
        for widget in self.grid_frame.winfo_children():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()

        year = self.current_date.year
        month = self.current_date.month
        
        # Get month's days matrix
        month_days = self.cal.monthdayscalendar(year, month)
        
        today = datetime.date.today()
        users = self.user_manager.get_users()

        for row_idx, week in enumerate(month_days):
            for col_idx, day in enumerate(week):
                if day == 0:
                    continue # Empty day from previous/next month

                # Cell Frame
                cell_bg = BACKGROUND_COLOR
                if day == today.day and month == today.month and year == today.year:
                    cell_bg = "#1E1E1E" # Slightly lighter for today

                cell_frame = tk.Frame(
                    self.grid_frame, 
                    bg=cell_bg, 
                    highlightbackground=GRID_COLOR, 
                    highlightthickness=1
                )
                cell_frame.grid(row=row_idx+1, column=col_idx, sticky="nsew", padx=1, pady=1)

                # Day Number
                day_color = TEXT_COLOR
                if day == today.day and month == today.month and year == today.year:
                    day_color = TODAY_HIGHLIGHT

                lbl_day = tk.Label(
                    cell_frame, 
                    text=str(day), 
                    bg=cell_bg, 
                    fg=day_color,
                    font=(FONT_FAMILY, DAY_FONT_SIZE, "bold"),
                    anchor="nw"
                )
                lbl_day.pack(anchor="nw", padx=5, pady=5)

                # Events
                events = self.event_manager.get_events_for_day(year, month, day)
                for event in events:
                    event_frame = tk.Frame(cell_frame, bg=cell_bg)
                    event_frame.pack(fill=tk.X, padx=5, pady=1)
                    
                    title = event
                    user_ids = []
                    # Calculate duration string
                    time_str = ""
                    if isinstance(event, dict):
                        title = event.get("title", "")
                        user_ids = event.get("user_ids", [])
                        
                        if not event.get("is_all_day", True):
                            start = event.get("start_time", "")
                            end = event.get("end_time", "")
                            if start and end:
                                try:
                                    start_dt = datetime.datetime.strptime(start, "%H:%M")
                                    end_dt = datetime.datetime.strptime(end, "%H:%M")
                                    duration = (end_dt - start_dt).total_seconds() / 60
                                    
                                    if duration < 0:
                                        duration += 1440 # Add 24 hours if end time is next day

                                    if duration % 60 == 0:
                                        dur_str = f"{int(duration/60)}h"
                                        if duration == 1440: # 24h
                                            dur_str = "24h"
                                    elif duration % 30 == 0:
                                        dur_str = f"{duration/60:.1f}h".replace(".0", "")
                                    else:
                                        dur_str = f"{int(duration)}m"
                                        
                                    if duration < 60:
                                         dur_str = f"{int(duration)}m"
                                         
                                    time_str = f"({dur_str}) "
                                except ValueError:
                                    pass

                    # Draw colored indicators
                    text_color = EVENT_COLOR
                    if user_ids:
                        for uid in user_ids:
                            if uid in users:
                                color = users[uid].get("color", EVENT_COLOR)
                                indicator = tk.Frame(event_frame, bg=color, width=8, height=8)
                                indicator.pack(side=tk.LEFT, padx=(0, 2))
                    else:
                         # Gray indicator for unassigned events
                        text_color = NO_USER_COLOR
                        indicator = tk.Frame(event_frame, bg=NO_USER_COLOR, width=8, height=8)
                        indicator.pack(side=tk.LEFT, padx=(0, 2))

                    display_text = f"{time_str}{title}"
                    lbl_event = tk.Label(
                        event_frame,
                        text=display_text,
                        bg=cell_bg,
                        fg=text_color,
                        font=(FONT_FAMILY, EVENT_FONT_SIZE),
                        anchor="w"
                    )
                    lbl_event.pack(side=tk.LEFT, fill=tk.X)

class DayView(tk.Frame):
    def __init__(self, parent, event_manager, user_manager):
        super().__init__(parent, bg=BACKGROUND_COLOR)
        self.event_manager = event_manager
        self.user_manager = user_manager
        self._create_widgets()
        self.refresh()

    def _create_widgets(self):
        # Header (Full Date)
        self.header_label = tk.Label(
            self, 
            text="", 
            bg=BACKGROUND_COLOR, 
            fg=HEADER_COLOR,
            font=(FONT_FAMILY, 48, "bold") # Larger font for day view
        )
        self.header_label.pack(pady=40)

        # Events List Frame
        self.events_frame = tk.Frame(self, bg=BACKGROUND_COLOR)
        self.events_frame.pack(fill=tk.BOTH, expand=True, padx=50)

    def refresh(self):
        today = datetime.date.today()
        self.header_label.config(text=today.strftime("%A, %B %d"))

        # Clear previous events
        for widget in self.events_frame.winfo_children():
            widget.destroy()

        events = self.event_manager.get_events_for_day(today.year, today.month, today.day)
        users = self.user_manager.get_users()

        if not events:
            lbl = tk.Label(
                self.events_frame,
                text="No events today",
                bg=BACKGROUND_COLOR,
                fg="#666666",
                font=(FONT_FAMILY, 24, "italic")
            )
            lbl.pack(pady=20)
            return

        for event in events:
            event_container = tk.Frame(self.events_frame, bg=BACKGROUND_COLOR)
            event_container.pack(fill=tk.X, pady=10)

            title = event
            user_ids = []
            time_display = "All Day"
            
            if isinstance(event, dict):
                title = event.get("title", "")
                user_ids = event.get("user_ids", [])
                
                if not event.get("is_all_day", True):
                    start = event.get("start_time", "")
                    end = event.get("end_time", "")
                    if start:
                         time_display = start
                         if end:
                             time_display += f" - {end}"
                             
                             # Calculate duration for display
                             try:
                                start_dt = datetime.datetime.strptime(start, "%H:%M")
                                end_dt = datetime.datetime.strptime(end, "%H:%M")
                                duration = (end_dt - start_dt).total_seconds() / 60
                                
                                if duration < 0:
                                    duration += 1440

                                if duration % 60 == 0:
                                    dur_str = f"{int(duration/60)}h"
                                    if duration == 1440: dur_str = "24h"
                                elif duration % 30 == 0:
                                    dur_str = f"{duration/60:.1f}h".replace(".0", "")
                                else:
                                    dur_str = f"{int(duration)}m"
                                if duration < 60: dur_str = f"{int(duration)}m"
                                
                                time_display += f" ({dur_str})"
                             except:
                                 pass

            # Color Indicator Bar
            indicator_color = NO_USER_COLOR
            if user_ids:
                # Use the first user's color, or maybe a gradient/split if multiple?
                # For simplicity, just use first user's color for the main bar
                first_uid = user_ids[0]
                if first_uid in users:
                    indicator_color = users[first_uid].get("color", EVENT_COLOR)
            
            indicator = tk.Frame(event_container, bg=indicator_color, width=10)
            indicator.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))

            # Event Details
            details_frame = tk.Frame(event_container, bg=BACKGROUND_COLOR)
            details_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            lbl_time = tk.Label(
                details_frame,
                text=time_display,
                bg=BACKGROUND_COLOR,
                fg=TODAY_HIGHLIGHT,
                font=(FONT_FAMILY, 18)
            )
            lbl_time.pack(anchor="w")

            lbl_title = tk.Label(
                details_frame,
                text=title,
                bg=BACKGROUND_COLOR,
                fg=TEXT_COLOR,
                font=(FONT_FAMILY, 24, "bold")
            )
            lbl_title.pack(anchor="w")
            
            # If multiple users, show small dots for others?
            if len(user_ids) > 1:
                dots_frame = tk.Frame(details_frame, bg=BACKGROUND_COLOR)
                dots_frame.pack(anchor="w", pady=(5,0))
                for uid in user_ids:
                    if uid in users:
                        u_color = users[uid].get("color", EVENT_COLOR)
                        dot = tk.Frame(dots_frame, bg=u_color, width=10, height=10)
                        dot.pack(side=tk.LEFT, padx=(0, 5))


class CalendarUI(tk.Frame):
    def __init__(self, parent, event_manager):
        super().__init__(parent, bg=BACKGROUND_COLOR)
        self.parent = parent
        self.event_manager = event_manager
        self.user_manager = UserManager()
        
        self.pack(fill=tk.BOTH, expand=True)
        
        # Views
        self.month_view = MonthView(self, event_manager, self.user_manager)
        self.day_view = DayView(self, event_manager, self.user_manager)
        
        self.current_view = self.month_view
        self.month_view.pack(fill=tk.BOTH, expand=True)
        
        self._start_auto_refresh()
        self._start_view_switching()

    def _start_auto_refresh(self):
        """Refreshes data every 5 seconds."""
        self.month_view.refresh()
        self.day_view.refresh()
        self.after(5000, self._start_auto_refresh)

    def _start_view_switching(self):
        """Switches view every configured interval."""
        self._switch_view()
        self.after(VIEW_SWITCH_INTERVAL, self._start_view_switching)

    def _switch_view(self):
        self.current_view.pack_forget()
        
        if self.current_view == self.month_view:
            self.current_view = self.day_view
        else:
            self.current_view = self.month_view
            
        self.current_view.pack(fill=tk.BOTH, expand=True)
