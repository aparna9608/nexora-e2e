import psycopg
from config.settings import settings


def connect():
    return psycopg.connect(settings.database_url)
