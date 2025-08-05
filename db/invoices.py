import sqlite3
import logging
import datetime

logging.basicConfig(level=logging.INFO)
# Устанавливаем соединение с базой данных
connection = sqlite3.connect('my_database.db')
cur = connection.cursor()

logger = logging.getLogger(__name__)


def init_db():
    cur.execute('''CREATE TABLE IF NOT EXISTS transactions (
        user_id INTEGER NOT NULL,
        rocket_id   INTEGER      NOT NULL,
        value   INTEGER      NOT NULL,
        currency TEXT      NOT NULL,
        status TEXT      NOT NULL,
        product TEXT
    )''')
    connection.commit()
    connection.close()



def create_transaction(user_id, rocket_id, value, currency, status, product):
    cur.execute("INSERT INTO transactions (user_id, rocket_id, value, currency, status, product) VALUES (?, ?, ?, ?, ?, ?)", (user_id, rocket_id, value,currency, status, product))
    connection.commit()

def update_status(id, status):
    cur.execute(f"UPDATE transactions SET status = '{status}' WHERE rocket_id = '{id}'")
    connection.commit()


if __name__ == '__main__':

    init_db()