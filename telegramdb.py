import sqlite3 as sq
from contextlib import closing


class Database:

    def __init__(self, db_name='mailtelegramdb.db'):
        self.db_name = db_name
        self._create_tables()

    def _create_tables(self):
        """Create tables if they are not present in the database"""
        with closing(self._get_connection()) as conn:
            curs = conn.cursor()
            try:
                curs.execute(
                    '''CREATE TABLE users (
                        id INTEGER PRIMARY KEY UNIQUE NOT NULL,
                        user_id INTEGER UNIQUE NOT NULL,
                        check_user BOOLEAN NOT NULL
                    )'''
                )
            except sq.OperationalError:
                print('Ошибка. Возможно, таблица уже существует')
            try:
                curs.execute(
                    '''CREATE TABLE mails (
                    id INTEGER PRIMARY KEY UNIQUE NOT NULL,
                    id_mail INTEGER UNIQUE NOT NULL,
                    from_mail TEXT(512),
                    subject_mail TEXT(1024),
                    date_mail TEXT(128)
                    )'''
                )
            except sq.OperationalError:
                print('Ошибка. Возможно, таблица уже существует')
            conn.commit()

    def _get_connection(self):
        """Establishing a connection to the database"""
        return sq.connect(self.db_name)

    def add_user(self, user, check_user=False):
        """Adding a user to the database
        
        :param user: user id in Telegram
        :type user: :obj:`int`

        :param check_user: a boolean value that determines whether the user has access to mail or not. 
        Set to True if the user has entered a password
        :type check_user: :obj:`boolean`
        """
        with closing(self._get_connection()) as conn:
            curs = conn.cursor()
            try:
                curs.execute(
                    '''INSERT INTO users (user_id, check_user)
                    VALUES (?, ?)''',
                    (user.id, check_user)
                )
            except sq.IntegrityError:
                print('Пользователь пытается заново добавиться')
            conn.commit()

    def update_check_user(self, user):
        with closing(self._get_connection()) as conn:
            curs = conn.cursor()
            curs.execute(
                '''UPDATE users SET check_user=1 WHERE user_id=?''', (user.id,)
            )
            conn.commit()
    
    def get_check_users(self):
        with closing(self._get_connection()) as conn:
            curs = conn.cursor()
            curs.execute(
                '''SELECT user_id FROM users WHERE check_user=1'''
            )
            rows = curs.fetchall()
        return rows
    
    def get_all_users(self):
        with closing(self._get_connection()) as conn:
            curs = conn.cursor()
            curs.execute(
                '''SELECT user_id, check_user FROM users'''
            )
            rows = curs.fetchall()
        return rows

    def check_users(self, user):
        with closing(self._get_connection()) as conn:
            curs = conn.cursor()
            curs.execute(
                '''SELECT user_id FROM users WHERE user_id=?''', (user.id,)
            )
            rows = curs.fetchall()
        return rows
    
    def get_mails(self, limit=10):
        with closing(self._get_connection()) as conn:
            curs = conn.cursor()
            curs.execute(
                '''SELECT id_mail FROM mails LIMIT ?''', (limit,)
            )
            rows = curs.fetchall()
        return rows
    
    def set_mails(self, mails):
        with closing(self._get_connection()) as conn:
            curs = conn.cursor()
            return_mail = []
            for i in mails:
                curs.execute(
                    '''SELECT id_mail FROM mails WHERE id_mail=?''', (int(i['id']), )
                )
                if not curs.fetchall():
                    curs.execute(
                        '''INSERT INTO mails (id_mail, from_mail, subject_mail, date_mail)
                        VALUES (?, ?, ?, ?)''', (i['id'], i['from'], i['subject'], i['date'])
                    )
                    return_mail.append(i)
                conn.commit()
        return return_mail
