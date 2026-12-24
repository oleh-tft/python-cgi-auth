class RestStatus:
    def __init__(self, isOk:bool, code:int, phrase:str):
        self.isOk = isOk
        self.code = code
        self.phrase = phrase


    def __json__(self):
        return {
            "isOk": self.isOk,
            "code": self.code,
            "phrase": self.phrase
        }