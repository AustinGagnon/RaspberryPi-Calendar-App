import json
import os
import uuid

USERS_FILE = "users.json"

class UserManager:
    def __init__(self):
        self.users_file = USERS_FILE
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        if not os.path.exists(self.users_file):
            with open(self.users_file, 'w') as f:
                json.dump({}, f)

    def _load_users(self):
        try:
            with open(self.users_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def _save_users(self, users):
        with open(self.users_file, 'w') as f:
            json.dump(users, f, indent=4)

    def get_users(self):
        """Returns all users as a dictionary {id: {name, color}}."""
        return self._load_users()

    def add_user(self, name, color):
        """Adds a new user."""
        users = self._load_users()
        user_id = str(uuid.uuid4())
        users[user_id] = {
            "name": name,
            "color": color
        }
        self._save_users(users)
        return user_id

    def delete_user(self, user_id):
        """Deletes a user by ID."""
        users = self._load_users()
        if user_id in users:
            del users[user_id]
            self._save_users(users)
