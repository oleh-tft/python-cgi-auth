#!C:\Users\Адмін\source\repos\python-server\1_Python_Fundamentals\.venv\Scripts\python.exe
import sys, codecs, io, os

def quit():
    sys.stdout.flush()
    os._exit(0)

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8")
sys.stdin  = io.TextIOWrapper(sys.stdin.buffer,  "utf-8")

request = {k: v for k,v in os.environ.items() if k in (
    'REQUEST_METHOD','REQUEST_URI','QUERY_STRING', 'CONTENT_TYPE', 'CONTENT_LENGTH'
) or k.startswith('HTTP_')}

#env = "<br>".join(f"{k} = {v}" for k,v in request.items())
uri_len = len(request['REQUEST_URI'])
if uri_len > 16000:
    print('Status: 414 URI Too Long')
    print('Content-Type: text/plain; charset=utf-8\n')
    print(f"414 URI Too Long: {uri_len} symbols got, max 16000")
    quit()

query_params = {}
for item in request.get('QUERY_STRING', '').split('&'):
    if not item:
        continue
    k, v = item.split('=', 1) if '=' in item else (item, None)
    if k in query_params:
        if isinstance(query_params[k], list):
            query_params[k].append(v)
        else:
            query_params[k] = [query_params[k], v]
    else:
        query_params[k] = v

if query_params.get('access-token', None) != '123' :
    print('Status: 403 Forbidden\n')
    quit()
else:
    del query_params['access-token']
    
qp = "<br>".join(f"{k} = {v}" for k,v in query_params.items())

path = request['REQUEST_URI'].split('?', 1)[0]
if '.' in path and not path.endswith(('/', '\\')):
    if '../' in path or '..\\' in path:
        print('Status: 400 Bad Request\n')
        quit()
    media_types = {
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.js': 'text/javascript',
        '.css': 'text/css',
        '.html': 'text/html',
    }
    ext = path[path.rindex('.'): ]
    if ext in media_types:
        try:
            with open(f"./static{path}", 'rb') as file:
                sys.stdout.buffer.write(f'Content-Type: {media_types[ext]}\r\n\r\n'.encode())
                sys.stdout.buffer.write(file.read())
        except:
            pass
        else:
            quit()


path_parts = path.split("/", 3)
controller_name   = (path_parts[1] if len(path_parts) > 1 and len(path_parts[1]) > 0 else 'home')
controller_class  = controller_name.capitalize() + "Controller"
controller_file   = "controllers." + (controller_name.lower() + "_controller")
controller_action = (path_parts[2] if len(path_parts) > 2 and len(path_parts[2]) > 0 else None)
controller_id     = (path_parts[3] if len(path_parts) > 3 and len(path_parts[3]) > 0 else None)

sys.path.append("./")
import importlib
from models.cgi_request import CgiRequest
from models.cgi_error import CgiError

try:
    controller_module = importlib.import_module(controller_file)
    controller_type = getattr(controller_module, controller_class)
    controller_object = controller_type(CgiRequest(
        env=request,
        path=path,
        path_parts=path_parts[1:],
        query_params=query_params,
        path_action=controller_action,
        path_id=controller_id
    ))
    controller_method = getattr(controller_object, "service")
except Exception as err:
    print("Content-Type: text/html; charset=utf-8\n")
    print(f'<h1>404 Not Found</h1>{err}\n')
    quit()

try :
    controller_method()
except CgiError as err:
    print(f'Status: {err.code} {err.message}')
    print('Content-Type: text/plain; charset=utf-8\n')
    print(err)
except Exception as err:
    print('Status: 500 Internal Server Error')
    print('Content-Type: text/plain; charset=utf-8\n')
    print(f"500 Internal Server Error ({str(err)})")
finally:
    quit()







# print("Content-Type: text/html; charset=utf-8\n")
# print('<br/>'.join(f"{x} - {y}" for x,y in zip(range(len(path_parts)), path_parts)))
# print('<br/>', controller_name)
# print('<br/>', controller_action)
# print('<br/>', controller_id)


# sys.stdout.buffer.write(b"Content-Type: text/html; charset=utf-8\r\n\r\n")
# with open("./views/am.html", "rb") as file :
#     sys.stdout.buffer.write(file.read())

#print(env, '<br/>', qp, '<hr/>', path)