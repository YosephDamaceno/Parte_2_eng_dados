#cria as coleções, os validadores e os índices
#rodar uma vez: python setup_db.py (rodar de novo não faz mal)

from pymongo.errors import PyMongoError

from db import conectar
from schemas import get_schemas

#no mongo o null repete no índice unique (no sql não), então
#nesses campos o índice só vale quando tem valor
def so_texto(campo):
    return {"partialFilterExpression": {campo: {"$type": "string"}}}


def so_numero(campo):
    return {"partialFilterExpression": {campo: {"$type": "number"}}}


#(coleção, campos do índice, opções)
INDICES = [
    ("usuarios", [("cpf", 1)], {"unique": True}),
    ("usuarios", [("login", 1)], {"unique": True, **so_texto("login")}),

    ("professores", [("mat_professor", 1)], {"unique": True}),
    ("professores", [("cpf", 1)], {"unique": True, **so_numero("cpf")}),

    ("departamentos", [("cod_depto", 1)], {"unique": True}),

    ("cursos", [("idCurso", 1)], {"unique": True}),
    ("cursos", [("nome", 1), ("turno", 1), ("campus", 1), ("nivel", 1)], {"unique": True}),

    ("estudantes", [("mat_estudante", 1)], {"unique": True}),
    ("estudantes", [("cpf", 1)], {"unique": True, **so_numero("cpf")}),
    #idVinculo não pode repetir nem entre estudantes diferentes
    ("estudantes", [("vinculos.idVinculo", 1)],
     {"unique": True, "partialFilterExpression": {"vinculos.idVinculo": {"$exists": True}}}),

    ("disciplinas", [("cod_disc", 1)], {"unique": True}),

    ("semestres", [("ano", 1), ("semestre", 1)], {"unique": True}),

    ("turmas", [("id_turma", 1)], {"unique": True}),
    ("turmas", [("cod_disc", 1), ("numero", 1), ("semestre", 1), ("ano", 1)], {"unique": True}),
    #esse não é unique, só ajuda a achar as turmas de um aluno
    ("turmas", [("estudantes_matriculados.mat_estudante", 1)], {}),

    ("projetos", [("id_projeto", 1)], {"unique": True}),
    ("salas", [("id_sala", 1)], {"unique": True}),
    ("horarios", [("id_horario", 1)], {"unique": True}),
]


def aplicar_validadores(db):
    existentes = set(db.list_collection_names())
    for nome, validador in get_schemas().items():
        try:
            if nome in existentes:
                #o collMod precisa do validador inteiro, com o $jsonSchema dentro
                db.command("collMod", nome, validator=validador,
                           validationLevel="strict", validationAction="error")
                print("validador atualizado:", nome)
            else:
                db.create_collection(nome, validator=validador)
                print("coleção criada:", nome)
        except PyMongoError as e:
            print("ERRO na coleção", nome, "->", e)


def aplicar_indices(db):
    for colecao, campos, opcoes in INDICES:
        try:
            db[colecao].create_index(campos, **opcoes)
            print("índice criado em", colecao, [c for c, _ in campos])
        except PyMongoError as e:
            print("ERRO no índice de", colecao, [c for c, _ in campos], "->", e)


def main():
    try:
        with conectar() as db:
            print("banco:", db.name)
            print("\n-- validadores --")
            aplicar_validadores(db)
            print("\n-- índices --")
            aplicar_indices(db)
            print("\nterminou, veja se apareceu algum ERRO acima")
    except RuntimeError as e:
        print("configuração:", e)
    except PyMongoError as e:
        print("não deu para conectar no mongo:", e)


if __name__ == "__main__":
    main()