from base import atualizar_um, sem_nulos
from entrada import Campo
from erros import ErroCRUD, exigir, traduz_erros
from schemas import GRAUS, NIVEIS, TURNOS
from sequencias import proximo_id

NOME = "Curso"
CHAVE = Campo("idCurso", "int", obrigatorio=True)
CAMPOS = [
    Campo("idCurso", "int", editavel=False, automatico=True),
    Campo("nome", obrigatorio=True),
    Campo("grau", "enum", opcoes=tuple(GRAUS)),
    Campo("turno", "enum", obrigatorio=True, opcoes=tuple(TURNOS)),
    Campo("campus"),
    Campo("nivel", "enum", opcoes=tuple(NIVEIS)),
]


def maior_id(db):
    ultimo = db.cursos.find_one(sort=[("idCurso", -1)])
    return ultimo["idCurso"] if ultimo else 0


@traduz_erros
def criar(db, dados):
    exigir(dados, "nome", "turno")
    doc = sem_nulos(dados)
    #o id é gerado aqui (no postgres era serial)
    doc["idCurso"] = proximo_id(db, "idCurso", maior_id(db))
    db.cursos.insert_one(doc)
    return "Curso cadastrado com idCurso = %d." % doc["idCurso"]


@traduz_erros
def listar(db, id_curso=None):
    filtro = {} if id_curso is None else {"idCurso": id_curso}
    return list(db.cursos.find(filtro, {"_id": 0}).sort("idCurso", 1))


@traduz_erros
def atualizar(db, id_curso, alteracoes):
    atualizar_um(db.cursos, {"idCurso": id_curso}, alteracoes)
    return "Curso atualizado."


@traduz_erros
def deletar(db, id_curso):
    #não deixa apagar se algum vínculo ainda usa o curso
    usando = db.estudantes.count_documents({"vinculos.curso": id_curso})
    if usando > 0:
        raise ErroCRUD("Não dá para deletar: %d estudante(s) têm vínculo com esse curso. "
                       "Remova os vínculos antes." % usando)

    resultado = db.cursos.delete_one({"idCurso": id_curso})
    if resultado.deleted_count == 0:
        raise ErroCRUD("Curso não encontrado.")
    return "Curso deletado."