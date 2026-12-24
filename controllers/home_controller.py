from controllers.base.controller_mvc import ControllerMvc
from models.cgi_error import CgiError
import json

class HomeController(ControllerMvc):

    def index(self):

        match self.request.query_params.get('err', None):
            case '400': self.send400('Error triggered by query param')
            case '404': self.send404('Error triggered by query param')

        print("Content-Type: text/html; charset=utf-8\n")
        print('''<a href="?err=400">400</a>
        <a href="?err=404">404</a>
        ''')


    def headers(self):
        print("Content-Type: application/json; charset=utf-8\n")
        print(json.dumps(self.request.headers, indent=2, ensure_ascii=False))