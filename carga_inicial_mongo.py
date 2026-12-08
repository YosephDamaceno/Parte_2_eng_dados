#passa os dados do postgres (schema universidade) pro mongo, do jeito do mapeamento da parte 2
#rodar depois do setup_db.py da parte 2
#o .env precisa ter o DB_* do postgres e o MONGO_URI e MONGO_DB

import os
from datetime import date, datetime, time
from decimal import Decimal

import psycopg2
import psycopg2.extras
import pymongo
from dotenv import load_dotenv

load_dotenv()

#o postgres devolve tudo minúsculo, aqui volta pro nome que o mongo usa
RENOMEAR = {
    "idcurso": "idCurso",
    "idvinculo": "idVinculo",
    "mc": "MC",
    "data_fom": "data_fim",
}


def converte(valor):
    #mongo não aceita date nem decimal
    if isinstance(valor, Decimal):
        return int(valor) if valor == valor.to_integral_value() else float(valor)
    if isinstance(valor, date) and not isinstance(valor, datetime):
        return datetime.combine(valor, time.min)
    return valor


def ler_tabela(cur, tabela):
    #campo nulo não vai pro mongo (igual no crud)
    cur.execute("SELECT * FROM universidade." + tabela)
    docs = []
    for linha in cur.fetchall():
        doc = {RENOMEAR.get(k, k): converte(v) for k, v in linha.items() if v is not None}
        docs.append(doc)
    return docs


def agrupa(docs, campo_chave, campos_filho):
    #junta as linhas da tabela de ligação pela chave
    grupos = {}
    for doc in docs:
        filho = {c: doc[c] for c in campos_filho if c in doc}
        grupos.setdefault(doc[campo_chave], []).append(filho)
    return grupos


def montar_colecoes(cur):
    cols = {}
    cols["usuarios"] = ler_tabela(cur, "usuario")
    cols["professores"] = ler_tabela(cur, "professor")
    cols["departamentos"] = ler_tabela(cur, "departamento")
    cols["cursos"] = ler_tabela(cur, "curso")
    cols["disciplinas"] = ler_tabela(cur, "disciplina")
    cols["semestres"] = ler_tabela(cur, "semestre")
    cols["salas"] = ler_tabela(cur, "sala")
    cols["horarios"] = ler_tabela(cur, "horario")

    #vinculo vai dentro do estudante
    vinculos = agrupa(ler_tabela(cur, "vinculo"), "mat_estudante",
                      ["idVinculo", "curso", "data_entrada", "status", "data_saida"])
    estudantes = ler_tabela(cur, "estudante")
    for e in estudantes:
        if e["mat_estudante"] in vinculos:
            e["vinculos"] = vinculos[e["mat_estudante"]]
    cols["estudantes"] = estudantes

    #leciona, alocacao e cursa vão dentro da turma
    leciona = ler_tabela(cur, "leciona")
    professores = {}
    for l in leciona:
        professores.setdefault(l["id_turma"], []).append(l["mat_professor"])
    alocacoes = agrupa(ler_tabela(cur, "alocacao"), "id_turma", ["id_horario", "id_sala"])
    cursa = agrupa(ler_tabela(cur, "cursa"), "id_turma", ["mat_estudante", "nota"])

    turmas = ler_tabela(cur, "turma")
    for t in turmas:
        if t["id_turma"] in professores:
            t["professores"] = professores[t["id_turma"]]
        if t["id_turma"] in alocacoes:
            t["alocacoes"] = alocacoes[t["id_turma"]]
        if t["id_turma"] in cursa:
            t["estudantes_matriculados"] = cursa[t["id_turma"]]
    cols["turmas"] = turmas

    #plano vai dentro do projeto
    planos = agrupa(ler_tabela(cur, "plano"), "id_projeto", ["mat_professor", "mat_estudante", "ano"])
    projetos = ler_tabela(cur, "projeto")
    for p in projetos:
        if p["id_projeto"] in planos:
            p["planos"] = planos[p["id_projeto"]]
    cols["projetos"] = projetos

    return cols


def main():
    print("Isso APAGA o que já existe nas coleções do mongo e carrega de novo.")
    if input("Continuar? (s/N): ").strip().lower() != "s":
        print("Cancelado.")
        return

    pg = psycopg2.connect(host=os.getenv("DB_HOST"), port=os.getenv("DB_PORT", "5432"),
                          dbname=os.getenv("DB_NAME"), user=os.getenv("DB_USER"),
                          password=os.getenv("DB_PASSWORD"))
    cur = pg.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    colecoes = montar_colecoes(cur)
    pg.close()

    client = pymongo.MongoClient(os.getenv("MONGO_URI"), serverSelectionTimeoutMS=5000)
    db = client[os.getenv("MONGO_DB", "universidade_nosql")]

    for nome, docs in colecoes.items():
        db[nome].delete_many({})
        if docs:
            db[nome].insert_many(docs)
        print("%-14s %d documento(s)" % (nome, len(docs)))

    #os contadores do crud começam depois do maior id que já tem
    maior_curso = max([c["idCurso"] for c in colecoes["cursos"]] or [0])
    maior_vinculo = max([v["idVinculo"] for e in colecoes["estudantes"]
                         for v in e.get("vinculos", [])] or [0])
    db.contadores.delete_many({})
    db.contadores.insert_many([{"_id": "idCurso", "seq": maior_curso},
                               {"_id": "idVinculo", "seq": maior_vinculo}])
    print("contadores: idCurso =", maior_curso, "| idVinculo =", maior_vinculo)
    client.close()


if __name__ == "__main__":
    main()
