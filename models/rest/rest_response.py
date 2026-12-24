from models.rest.rest_status import RestStatus
from models.rest.rest_meta import RestMeta

class RestResponse :

    def __init__(self, status:RestStatus, meta:RestMeta, data:any):
        self.status = status
        self.meta = meta
        self.data = data


    def __json__(self):
        return {
            "status": self.status,
            "meta": self.meta,
            "data": self.data
        }


    @staticmethod
    def Ok(meta:RestMeta, data:any):
        return RestResponse(RestStatus(True, 200, "OK"), meta, data)