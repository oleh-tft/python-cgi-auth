class User :
    def __init__(self, row:dict|None=None,
             id:str|None=None, name:str|None=None, email:str|None=None,
             created_at:str|None=None, deleted_at:str|None=None
    ):
        self.id = _t if (_t := row.get("user_id", row.get("id", None))) is not None else id
        self.name = _t if (_t := row.get("user_name", row.get("name", None))) is not None else name
        if self.name is None :
            raise ValueError("User instantiation error: Missing required argument 'name'")
        self.email = _t if (_t := row.get("user_email", row.get("email", None))) is not None else email
        self.created_at = _t if (_t := row.get("user_created_at", row.get("created_at", None))) is not None else created_at
        self.deleted_at = _t if (_t := row.get("user_deleted_at", row.get("deleted_at", None))) is not None else deleted_at


    def __json__(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "created_at": str(self.created_at) if self.created_at is not None else None,
            "deleted_at": str(self.deleted_at) if self.deleted_at is not None else None,
        }