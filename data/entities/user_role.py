class UserRole:
    def __init__(self, row:dict):
        self.id = row.get("user_role_id", row.get("id", None))
        self.description = row.get("user_role_description", row.get("description", None))
        self.privileges = row.get("user_role_privileges", row.get("privileges", None))


    def __json__(self):
        return {
            "id": self.id,
            "description": self.description,
            "privileges": self.privileges,
        }