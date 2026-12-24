from data.entities.user import User
from data.entities.user_role import UserRole

class UserAccess:
    def __init__(self, row:dict):
        self.id = row.get("user_access_id", row.get("id", None))
        self.user_id = row.get("user_id", None)
        self.login = row.get("user_access_login", row.get("login", None))
        self.salt = row.get("user_access_salt", row.get("salt", None))
        self.dk = row.get("user_access_dk", row.get("dk", None))
        self.role_id = row.get("user_role_id", row.get("role_id", None))
        self.user = User(row) if "user_name" in row else None
        self.role = UserRole(row) if "user_role_description" in row else None


    def __json__(self):
        j = {
            "id": self.id,
            "user_id": self.user_id,
            "login": self.login,
            "role_id": self.role_id,
            "user": self.user,
            "role": self.role,
        }
        if hasattr(self, "salt"): j["salt"] = self.salt
        if hasattr(self, "dk"): j["dk"] = self.dk
        return j