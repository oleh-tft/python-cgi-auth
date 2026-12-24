class CgiRequest:

    def __init__(self,
                 env: dict,
                 path: str,
                 path_parts: list,
                 query_params: dict,
                 path_action: str,
                 path_id: str
                 ):
        self.headers = {}
        for k, v in env.items():
            if k.startswith('HTTP_') or k in ('CONTENT_TYPE', 'CONTENT_LENGTH'):
                name = (k[5:] if k.startswith('HTTP_') else k).replace('_', '-').title()
                values = [item.strip() for item in v.split(',')]
                self.headers[name] = values if len(values) > 1 else values[0]

        self.path = path
        self.path_parts = path_parts
        self.query_params = query_params
        self.path_action = path_action
        self.path_id = path_id
        self.method = env['REQUEST_METHOD']