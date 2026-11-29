from contextlib import contextmanager

import pymongo

import config as config


@contextmanager
def conectar():
    client = pymongo.MongoClient(config.mongo_uri(), serverSelectionTimeoutMS=5000)
    try:
        #testa se o servidor está respondendo
        client.admin.command("ping")
        yield client[config.NOME_BANCO]
    finally:
        client.close()