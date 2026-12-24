from controllers.base.controller_base import ControllerBase
from models.cgi_error import CgiError
from models.rest.rest_response import RestResponse
from models.rest.rest_meta import RestMeta
from models.rest.rest_status import RestStatus
import json, os, time, sys
from datetime import datetime

class ControllerApi(ControllerBase):

    def service(self):
        controller_action = "do_" + self.request.method.lower()
        controller_method = getattr(self, controller_action, None)
        if controller_method is None:
            self.send_rest(RestResponse(
                RestStatus(False, 405, "Method Not Allowed"),
                self.meta if hasattr(self, 'meta') else RestMeta('API base'),
                f"{self.__class__.__name__} has no handler for '{self.request.method}' method"
            ))
        else:
            try:
                controller_method()
            except Exception as err:
                self.log_error(str(err))
                self.send_rest(RestResponse(
                    RestStatus(False, 500, "Internal Server Error"),
                    self.meta if hasattr(self, 'meta') else RestMeta('API base'),
                    f"Internal error while request processing. Details in {self.__class__.__name__}.log"
                ))


    def log_error_old(self, err: Exception, method_name: str):
        os.makedirs("logs", exist_ok=True)
        ts = time.time()
        dt = datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")
        req = self.request
        line = (
            f"[{dt} | {ts:.3f}] "
            f"{self.__class__.__name__}.{method_name} | "
            f"{req.method} {req.path} query={req.query_params} | "
            f"{type(err).__name__}: {err}\n"
        )
        with open(f"logs/{self.__class__.__name__}.log", "at", encoding="utf-8") as file:
            file.write(line)


    def send_rest(self, resp: any, headers:dict|None=None):
        if not isinstance(resp, RestResponse):
            resp = RestResponse.Ok(
                self.meta if hasattr(self, 'meta') else RestMeta('API base'),
                resp
            )

        j = json.dumps(
            resp,
            default=lambda obj: (
                obj.__json__() if hasattr(obj, '__json__')
                else obj.isoformat() if isinstance(obj, datetime)
                else str(obj)
            )
        )
        if headers is not None:
            print(*(f"{k}: {v}" for k,v in headers.items() if k != 'Content-Type'), sep='\n')

        print('Content-Type: application/json; charset=utf-8\n')
        print(j)
        sys.stdout.flush()
        os._exit(0)


    def send400(self, dev_message:str|None = None) :
        self.send_rest(
            RestResponse(
                RestStatus(False, 400, "Bad Request"),
                self.meta if hasattr(self, 'meta') else RestMeta("API base"),
                dev_message)
        )


    def send401(self, dev_message:str|None = None) :
            self.send_rest(
                RestResponse(
                    RestStatus(False, 401, "Unauthorized"),
                    self.meta if hasattr(self, 'meta') else RestMeta("API base"),
                    dev_message),
                {'WWW-Authenticate': 'Basic realm="personal"'}
            )