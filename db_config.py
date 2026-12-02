import mysql.connector
from pymongo import MongoClient

MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "senacrs",  # coloque a senha do seu MySQL
    "database": "loja_informatica",
}

MONGO_URI = "mongodb://localhost:27017/"
MONGO_DB = "loja_informatica_nosql"


def get_mysql_connection():
    return mysql.connector.connect(**MYSQL_CONFIG)


def get_mongo_collection():
    client = MongoClient(MONGO_URI)
    return client[MONGO_DB]["avaliacoes_produtos"]