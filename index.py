#!C:\Users\Адмін\AppData\Local\Programs\Python\Python312\python.exe
import sys, codecs
sys.stdout = codecs.getwriter('utf8')(sys.stdout.detach())
sys.stdin = codecs.getreader('utf8')(sys.stdin.detach())

print("Content-Type: text/html; charset=utf-8")
print()  # порожній рядок відділяє заголовки від тіла
print("""<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CGI</title>
</head>
<body>
    <h1>CGI + Python</h1>
    <p>
        Якщо ви бачите цю сторінку, то значить сервер знайшов файл index.py
    </p>
</body>
</html>""")