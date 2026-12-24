# Python CGI

Легковаговий вебсервер і REST API на чистому Python (CGI) без використання сторонніх вебфреймворків. Проєкт реалізує власну маршрутизацію запитів, роздачу статики, MVC- та REST-контролери, а також систему реєстрації, автентифікації й авторизації користувачів на основі токенів із базою даних MySQL.

## API Endpoints (`/user`)

| Метод | Призначення | Авторизація |
| :--- | :--- | :--- |
| `POST /user` | Реєстрація нового користувача (JSON) | — |
| `GET /user` | Автентифікація та отримання токена | `Basic <base64(login:password)>` |
| `PUT /user` | Авторизація та отримання даних користувача з роллю | `Bearer <token>` |

## Структура проєкту

- `access_manager.py` — маршрутизатор запитів і обробник статики.
- `controllers/` — базові класи (`ControllerBase`, `ControllerMvc`, `ControllerApi`) та контролери (`HomeController`, `UserController`).
- `data/` — шар роботи з БД: сутності (`User`, `UserAccess`, `UserRole`), моделі валідації (`UserFormModel`) та аксесор (`UserAccessor`).
- `models/` — обгортки CGI-запитів, помилок (`CgiRequest`, `CgiError`) та структури REST-відповідей (`RestResponse`, `RestMeta`, `RestStatus`).
- `static/` та `views/` — статичні ресурси (CSS/JS) і HTML-шаблони.