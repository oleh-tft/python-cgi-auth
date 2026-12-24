from controllers.base.controller_api import ControllerApi
import json, base64, binascii, sys, urllib.parse
from models.rest.rest_response import RestResponse
from models.rest.rest_status import RestStatus
from models.rest.rest_meta import RestMeta
import mysql.connector
from data.accessors.user_accessor import UserAccessor, TokenExpiredError
from data.model.user_form_model import UserFormModel

class UserController(ControllerApi) :


    def service(self):
        self.meta = RestMeta(
        "Users API",
        links={
            "self": "",
            "auth": "GET /user",
            "register": "POST /user",
            "update": "PUT /user"
        }
        )
        super().service()

    def do_get(self):
        auth_header = self.request.headers.get('Authorization', None)
        if auth_header is None:
            self.send400("Missing required header 'Authorization'")
        auth_scheme = 'Basic '
        if not auth_header.startswith(auth_scheme):
            self.send401("Invalid Authorization scheme: required " + auth_scheme)

        auth_data = auth_header[len(auth_scheme):]
        try:
            auth_cred = base64.b64decode(auth_data, validate=True).decode()
        except binascii.Error as err:
            self.send401(f"Credentials decode error: {err}")

        if not ':' in auth_cred:
            self.send401("Credentials malformed: semicolon ':' missed")

        login, password = auth_cred.split(':', 1)
        try :
            user_accessor = UserAccessor(self.get_db_connection())
        except mysql.connector.Error as err :
            del login
            del password
            raise err
        data = user_accessor.authenticate(login, password)
        if data is None :
            self.send401("Credentials rejected")
        else :
            self.send_rest(data)

    def do_post(self):
        content_type = self.request.headers.get("Content-Type", None)
        if content_type is not None:
            content_type = content_type.split(';')[0]
        match content_type:
            case 'application/json':
                self.reg_json()
            case 'application/x-www-form-urlencoded':
                self.reg_form()
            case 'multipart/form-data':
                self.reg_multipart()
            case _:
                self.send415(f"Supported 'application/json', 'application/x-www-form-urlencoded', 'multipart/form-data' but got '{content_type}'")

    def reg_json(self) :
        body = json.load(sys.stdin)

        try:
            user_form_model = UserFormModel(body)
        except ValueError as err:
            self.send400(str(err))
        if ':' in user_form_model.login:
            self.send400("'login' could not contain ':'")

        user_accessor = UserAccessor(self.get_db_connection())
        try:
            res = user_accessor.register(user_form_model)
        except ValueError as err:
            self.send400(str(err))
        else:
            self.send_rest(res)

    def reg_form(self):
        body = sys.stdin.read()
        try:
            data = {
                urllib.parse.unquote(k): urllib.parse.unquote(v)
                for k,v in (part.split('=', 1) for part in body.split('&'))
             }
        except Exception as err:
            self.send400("application/x-www-form-urlencoded decode error")
        print('Content-Type: text/plain; charset=utf-8\n')
        print(body)
        print(json.dumps(data))

    def reg_multipart(self):
        body = sys.stdin.buffer.read().decode('utf-8', errors='replace')
        print('Content-Type: text/plain; charset=utf-8\n')
        print(body)

    def do_put(self):
        self.meta.service += ": Update user's data"
        auth_header = self.request.headers.get("Authorization", None)
        if auth_header is None:
            self.send401("Missing required header 'Authorization'")

        auth_scheme = 'Bearer '
        if not auth_header.startswith(auth_scheme):
            self.send401(f"Invalid Authorization scheme: required {auth_scheme}")

        token = auth_header[len(auth_scheme):]
        user_accessor = UserAccessor(self.get_db_connection())
        try:
            user_access = user_accessor.authorize(token)
        except TokenExpiredError:
            self.send401("Token Expired")

        if user_access is None:
            self.send401("Token rejected")
        del user_access.salt
        del user_access.dk
        self.send_rest(user_access)

    def do_patch(self):
        raise ValueError("Тестові помилки: ValueError")