import re

EMAIL_REGEX = re.compile(     
    r"\A[\w.!#$%&'*+/=?^`{|}~-]+@[\w-]+(?:\.[\w-]+)+\Z",     
    re.UNICODE 
)

class UserFormModel:
    def __init__(self, data:dict) :
        self.name = data.get("name", None)
        if self.name is None :
            raise ValueError("UserFormModel: 'name' field required")
        self.login = data.get("login", None)
        if self.login is None :
            raise ValueError("UserFormModel: 'login' field required")
        self.password = data.get("password", None)
        if self.password is None :
            raise ValueError("UserFormModel: 'password' field required")
        self.email = data.get("email", None)
        if self.email is not None:
            if not EMAIL_REGEX.match(self.email):
                raise ValueError("UserFormModel: 'email' pattern mismatch")