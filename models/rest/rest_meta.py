import time

class RestMeta :

    def __init__(self, service:str, cache:int=0, links:dict|None=None):
        self.service = service
        self.time = time.time()
        self.cache = cache
        if links is not None: self.links = links


    def __json__(self):
        d = {
            "service": self.service,
            "time": self.time,
            "cache": self.cache
        }
        if hasattr(self, 'links') : d["links"] = self.links
        return d