from models.cgi_request import CgiRequest
from models.cgi_error import CgiError
import mysql.connector, json

class ControllerBase:
    __db_connection = None

    def __init__(self, request:CgiRequest):
        self.request = request


    def service(self):
        pass


    def get_db_connection(self) :
        if ControllerBase.__db_connection is None :
            with open("../db.json", "r") as file :
                db_ini = json.load(file)
            ControllerBase.__db_connection = mysql.connector.connect(**db_ini)
        return ControllerBase.__db_connection



    def log(self, data:str, level:str="Info"):
        with open(f"logs/{self.__class__.__name__}.log", "at", encoding="utf-8") as file:
            file.write(f"{level} {data}\n")


    def log_error(self, data) : self.log(data, "Error")
    def log_warning(self, data) : self.log(data, "Warning")
    def log_info(self, data) : self.log(data)


    def send400(self, dev_message:str|None=None):
        raise CgiError("Bag Request", 400, dev_message)


    def send401(self, dev_message:str|None=None):
            raise CgiError("Not Authorized", 401, dev_message)


    def send404(self, dev_message:str|None=None):
        raise CgiError("Not Found", 404, dev_message)


    def send415(self, dev_message:str|None=None):
        raise CgiError("Unsupported Media Type", 415, dev_message)


    def send500(self, dev_message:str|None=None):
        raise CgiError('Internal Error', 500, dev_message)