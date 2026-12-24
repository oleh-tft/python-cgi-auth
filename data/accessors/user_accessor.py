import mysql.connector
import json
import string, random, hashlib
import uuid, sys
from data.entities.user_access import UserAccess
from data.model.user_form_model import UserFormModel

class TokenExpiredError(Exception):
    pass

class UserAccessor :
    def __init__(self, db_connection:mysql.connector.connection):
        self.db_connection = db_connection


    def register(self, form_model:UserFormModel):
        if not isinstance(form_model, UserFormModel):
            raise ValueError(f"UserAccessor::register type mismatch {form_model.__class__.__name__}")
        sql = "SELECT COUNT(*) FROM user_accesses ua WHERE ua.user_access_login = %s"
        with self.db_connection.cursor() as cursor:
            cursor.execute(sql, (form_model.login,))
            cnt = next(cursor)[0]
        if cnt > 0 :
            raise ValueError(f"Login '{form_model.login}' already in use")
        sql = "SELECT UUID()"
        with self.db_connection.cursor() as cursor:
            cursor.execute(sql)
            user_id = next(cursor)[0]
        salt = self.generate_salt()
        dk = self.kdf(form_model.password, salt)
        try :
            sql_1 = '''INSERT INTO `users`(`user_id`,`user_name`,`user_email`)
        VALUES(%s, %s, %s)'''
            sql_2 = """INSERT INTO user_accesses(user_access_id, user_id,
        user_access_login, user_access_salt, user_access_dk, user_role_id)
        VALUES( UUID(), %s, %s, %s, %s, 'guest' )"""
            with self.db_connection.cursor() as cursor:
                cursor.execute(sql_1, (user_id, form_model.name, form_model.email))
                cursor.execute(sql_2, (user_id, form_model.login, salt, dk))
        except Exception as err :
            self.db_connection.rollback()
            raise err
        else :
            self.db_connection.commit()
        return user_id


    def authorize(self, token: str) -> UserAccess | None:
        sql = """
            SELECT *,
       (ut.user_token_exp IS NOT NULL AND ut.user_token_exp <= CURRENT_TIMESTAMP) AS is_expired
FROM users u
JOIN user_accesses ua ON u.user_id = ua.user_id
JOIN user_tokens ut ON ua.user_access_id = ut.user_access_id
JOIN user_roles ur ON ua.user_role_id = ur.user_role_id
WHERE ut.user_token_id = %s
        """
        with self.db_connection.cursor(dictionary=True) as cursor:
            cursor.execute(sql, (token,))
            row = cursor.fetchone()
            if row is None:
                return None
            if row["is_expired"]:
                raise TokenExpiredError("Token Expired")
            return UserAccess(row)


    def authenticate(self, login: str, password: str):
        sql = "SELECT * FROM user_accesses ua WHERE ua.user_access_login = %s"
        with self.db_connection.cursor(dictionary=True) as cursor:
            cursor.execute(sql, (login,))
            try:
                row = next(cursor)
            except StopIteration:
                self.kdf("time", "waiter")
                return None

        dk = self.kdf(password, row['user_access_salt'])
        if dk != row['user_access_dk']:
            return None

        user_access_id = row['user_access_id']
        token = str(uuid.uuid4())

        with self.db_connection.cursor() as cursor:
            expire_sql = """
                UPDATE `user_tokens`
                SET `user_token_exp` = CURRENT_TIMESTAMP
                WHERE `user_access_id` = %s
                  AND (`user_token_exp` IS NULL OR `user_token_exp` > CURRENT_TIMESTAMP)
            """
            cursor.execute(expire_sql, (user_access_id,))

            insert_sql = """
                INSERT INTO `user_tokens`
                (`user_token_id`, `user_access_id`, `user_token_exp`)
                VALUES (%s, %s, DATE_ADD(CURRENT_TIMESTAMP, INTERVAL 1 HOUR))
            """
            cursor.execute(insert_sql, (token, user_access_id))

        self.db_connection.commit()
        return token


    def _install_user_roles(self) :
        sql = """CREATE TABLE IF NOT EXISTS user_roles(
    user_role_id         VARCHAR(32)  PRIMARY KEY,
    user_role_description VARCHAR(256) NOT NULL,
    user_role_privileges  CHAR(2)      NOT NULL DEFAULT '00'
    ) ENGINE = InnoDB,
        DEFAULT CHARSET = utf8mb4,
        COLLATE utf8mb4_unicode_ci """
        with self.db_connection.cursor() as cursor:
            cursor.execute(sql)
        print("Install ")


    def _install_users(self) :
        sql = """CREATE TABLE IF NOT EXISTS users(
    user_id         CHAR(36)     PRIMARY KEY,
    user_name       VARCHAR(128) NOT NULL,
    user_email      VARCHAR(256) NOT NULL,
    user_created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    user_deleted_at DATETIME     NULL
    ) ENGINE = InnoDB,
        DEFAULT CHARSET = utf8mb4,
        COLLATE utf8mb4_unicode_ci """
        with self.db_connection.cursor() as cursor:
            cursor.execute(sql)
        print("Install users OK")


    def _install_user_accesses(self) :
        sql = """CREATE TABLE IF NOT EXISTS user_accesses(
        user_access_id         CHAR(36)     PRIMARY KEY,
        user_id         CHAR(36)     NOT NULL,
        user_access_login       VARCHAR(64) NOT NULL UNIQUE,
        user_access_salt       CHAR(32) NOT NULL,
        user_access_dk       CHAR(32) NOT NULL,
        user_role_id       VARCHAR(32) NOT NULL DEFAULT 'guest'
        ) ENGINE = InnoDB,
            DEFAULT CHARSET = utf8mb4,
            COLLATE utf8mb4_unicode_ci """
        with self.db_connection.cursor() as cursor:
            cursor.execute(sql)
        print("Install user accesses OK")


    def _install_user_tokens(self) :
        sql = """CREATE TABLE IF NOT EXISTS user_tokens(
        user_token_id               CHAR(36)     PRIMARY KEY,
        user_access_id              CHAR(36)     NOT NULL,
        user_token_iat DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
        user_token_exp DATETIME     NULL DEFAULT NULL
        ) ENGINE = InnoDB,
        DEFAULT CHARSET = utf8mb4,
        COLLATE utf8mb4_unicode_ci """
        with self.db_connection.cursor() as cursor:
            cursor.execute(sql)
        print("Install user tokens OK")


    def _install_user_data(self):
        sql = """CREATE TABLE IF NOT EXISTS user_data(
            user_data_id         CHAR(36)     PRIMARY KEY,
            user_id              CHAR(36)     NOT NULL,
            user_data_phone      VARCHAR(32)  NULL,
            user_data_work_email VARCHAR(256) NULL,
            user_data_telegram   VARCHAR(64)  NULL
        ) ENGINE = InnoDB,
            DEFAULT CHARSET = utf8mb4,
            COLLATE utf8mb4_unicode_ci"""
        with self.db_connection.cursor() as cursor:
            cursor.execute(sql)
        print("Install user_data OK")


    def _seed_user_roles(self):
        sql = """INSERT INTO user_roles(user_role_id,
            user_role_description, user_role_privileges)
        VALUES (?,?,?)
        ON DUPLICATE KEY UPDATE
            user_role_description = VALUES(user_role_description),
            user_role_privileges  = VALUES(user_role_privileges)"""
        with self.db_connection.cursor(prepared=True) as cursor:
            cursor.executemany(sql, [
                ('admin', 'Системний адміністратор', '99'),
                ('guest', 'Самостійно зареєстрований', '00')
            ])
        print("Seed user_roles OK")


    def _seed_users(self):
        sql = """INSERT INTO users(user_id, user_name, user_email)
        VALUES (?,?,?)
    ON DUPLICATE KEY UPDATE
        user_name = VALUES(user_name),
        user_email  = VALUES(user_email)"""
        with self.db_connection.cursor(prepared=True) as cursor:
            cursor.execute(sql, (
                '4a837f18-ed64-11f1-832a-62517600596c',
                'Кореневий адміністратор',
                'change.me@default.mail'
            ))
        self.db_connection.commit()
        print("Seed users OK")


    def _seed_user_accesses(self):
        sql = """INSERT INTO user_accesses(user_access_id, user_id, user_access_login, user_access_salt, user_access_dk, user_role_id)
        VALUES (?,?,?,?,?,?)
    ON DUPLICATE KEY UPDATE
        user_id = VALUES(user_id),
        user_access_login = VALUES(user_access_login),
        user_access_salt = VALUES(user_access_salt),
        user_access_dk = VALUES(user_access_dk),
        user_role_id = VALUES(user_role_id)"""
        salt = self.generate_salt()
        dk = self.kdf('root', salt)
        with self.db_connection.cursor(prepared=True) as cursor:
            cursor.execute(sql, (
                '6d9cf867-fa5e-4740-a3ce-caa61b210a39',
                '4a837f18-ed64-11f1-832a-62517600596c',
                'root',
                salt,
                dk,
                'admin'
            ))
        self.db_connection.commit()
        print("Seed user accesses OK")


    def generate_salt(self, length:int=32):
        symbols = string.ascii_letters + string.digits
        return "".join( random.choice(symbols) for _ in range(length) )


    def kdf(self, password:str, salt:str, byte_length:int=16):
        return hashlib.pbkdf2_hmac("SHA256", password.encode(), salt.encode(), iterations=1000000, dklen=byte_length).hex()