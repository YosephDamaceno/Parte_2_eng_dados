from erros import ErroCRUD


def sem_nulos(dados):
    #campo vazio não vai pro banco (não grava null)
    return {k: v for k, v in dados.items() if v is not None}


def montar_update(alteracoes, prefixo=""):
    #valor None quer dizer "apagar o campo"
    sets = {prefixo + k: v for k, v in alteracoes.items() if v is not None}
    unsets = {prefixo + k: "" for k, v in alteracoes.items() if v is None}
    update = {}
    if sets:
        update["$set"] = sets
    if unsets:
        update["$unset"] = unsets
    return update


def atualizar_um(colecao, filtro, alteracoes, prefixo=""):
    if not alteracoes:
        raise ErroCRUD("Nenhuma alteração informada.")
    resultado = colecao.update_one(filtro, montar_update(alteracoes, prefixo))
    if resultado.matched_count == 0:
        raise ErroCRUD("Registro não encontrado.")