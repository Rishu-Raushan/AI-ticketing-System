# MongoDB User model (used for documentation/reference)
class User:
    def __init__(self, username, email, hashed_password, is_active=True, is_admin=False, is_moderator=False, skills=None):
        self.username = username
        self.email = email
        self.hashed_password = hashed_password
        self.is_active = is_active
        self.is_admin = is_admin
        self.is_moderator = is_moderator
        self.skills = skills or []  # List of skills for moderators
        self.created_at = None  # Will be set at insertion time
        self.updated_at = None  # Will be set at insertion/update time

# MongoDB will use dictionaries, not ORM classes, for storage.
