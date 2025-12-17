import psycopg2
from psycopg2.extras import RealDictCursor
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="obuv_store",
        user="postgres",
        password="postgres",
        port="5432"
    )