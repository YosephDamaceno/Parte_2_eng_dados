#o vínculo fica dentro do estudante, na lista "vinculos"

from base import montar_update, sem_nulos
from entrada import Campo
from erros import ErroCRUD, exigir, traduz_erros
from schemas import STATUS_VINCULO
from sequencias import proximo_id

NOME = "Vínculo"
CHAVE = Campo("idVinculo", "int", obrigatorio=True)
CAMPOS = [
    Campo("mat_estudante", obrigatorio=True, editavel=False),
    Campo("idVinculo", "int", editavel=False, automatico=True),
    Campo("curso", "int", obrigatorio=True),
    Campo("data_entrada", "data"),
    Campo("status", "enum", opcoes=tuple(STATUS_VINCULO)),
    Campo("data_saida", "data"),
]


def maior_id(db):
    resultado = list(db.estudantes.aggregate([
        {"$unwind": "$vinculos"},
        {"$group": {"_id": None, "maior": {"$max": "$vinculos.idVinculo"}}},
    ]))
    if resultado and resultado[0]["maior"] is not None:
        return resultado[0]["maior"]
    return 0


def confere_curso(db, id_curso):
    if db.cursos.find_one({"idCurso": id_curso}) is None:
        raise ErroCRUD("Não existe curso com idCurso = %s." % id_curso)


@traduz_erros
def criar(db, dados):
    exigir(dados, "mat_estudante", "curso")
    mat = dados["mat_estudante"]

    if db.estudantes.find_one({"mat_estudante": mat}) is None:
        raise ErroCRUD("Não existe estudante com a matrícula %s." % mat)
    confere_curso(db, dados["curso"])

    vinculo = sem_nulos({k: v for k, v in dados.items() if k != "mat_estudante"})
    vinculo["idVinculo"] = proximo_id(db, "idVinculo", maior_id(db))

    #se o estudante ainda não tem a lista (ou ela é null) cria vazia antes do push
    db.estudantes.update_one({"mat_estudante": mat, "vinculos": None},
                             {"$set": {"vinculos": []}})
    db.estudantes.update_one({"mat_estudante": mat}, {"$push": {"vinculos": vinculo}})
    return "Vínculo cadastrado com idVinculo = %d." % vinculo["idVinculo"]


@traduz_erros
def listar(db, id_vinculo=None):
    #o unwind separa cada vínculo da lista em uma linha
    pipeline = [{"$unwind": "$vinculos"}]
    if id_vinculo is not None:
        pipeline.append({"$match": {"vinculos.idVinculo": id_vinculo}})
    pipeline.append({"$project": {"_id": 0, "mat_estudante": 1, "vinculo": "$vinculos"}})
    pipeline.append({"$sort": {"vinculo.idVinculo": 1}})
    return list(db.estudantes.aggregate(pipeline))


@traduz_erros
def atualizar(db, id_vinculo, alteracoes):
    if not alteracoes:
        raise ErroCRUD("Nenhuma alteração informada.")
    if "curso" in alteracoes:
        if alteracoes["curso"] is None:
            raise ErroCRUD("O curso é obrigatório no vínculo.")
        confere_curso(db, alteracoes["curso"])

    #o "$" pega só o vínculo da lista que bateu com o filtro
    resultado = db.estudantes.update_one(
        {"vinculos.idVinculo": id_vinculo},
        montar_update(alteracoes, "vinculos.$."),
    )
    if resultado.matched_count == 0:
        raise ErroCRUD("Vínculo não encontrado.")
    return "Vínculo atualizado."


@traduz_erros
def deletar(db, id_vinculo):
    resultado = db.estudantes.update_one(
        {"vinculos.idVinculo": id_vinculo},
        {"$pull": {"vinculos": {"idVinculo": id_vinculo}}},
    )
    if resultado.matched_count == 0:
        raise ErroCRUD("Vínculo não encontrado.")
    return "Vínculo deletado."