#o mongo não tem serial como o postgres, então os ids (idCurso, idVinculo)
#são gerados aqui com uma coleção "contadores"

from pymongo import ReturnDocument


def proximo_id(db, nome, maior_existente):
    #o contador nunca fica abaixo do maior id que já existe
    db.contadores.update_one({"_id": nome}, {"$max": {"seq": maior_existente}}, upsert=True)
    doc = db.contadores.find_one_and_update(
        {"_id": nome}, {"$inc": {"seq": 1}}, return_document=ReturnDocument.AFTER
    )
    return doc["seq"]