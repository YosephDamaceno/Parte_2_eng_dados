import os
from dotenv import load_dotenv

#lê o arquivo .env (a senha fica lá, não no código)
load_dotenv()

NOME_BANCO = os.getenv("MONGO_DB", "universidade_nosql")


def mongo_uri():
    uri = os.getenv("MONGO_URI")
    if not uri:
        raise RuntimeError("MONGO_URI não encontrada, preencha o arquivo .env")
    return uri