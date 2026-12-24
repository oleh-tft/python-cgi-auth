class CgiError(Exception):
    def __init__(self, message:str, code:int=400, dev_message:str|None=None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.dev_message = dev_message

    def __str__(self):
        s = f"CgiError {self.code}: {self.message}"
        if self.dev_message != None:
            s += f" ({self.dev_message})"
        return s

    # @staticmethod
    # def send400(dev_message:str|None=None):
    #     raise CgiError("Bag Request", 400, dev_message)

    # @staticmethod
    # def send404(dev_message:str|None=None):
    #     raise CgiError("Not Found", 404, dev_message)