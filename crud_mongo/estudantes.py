from base import atualizar_um, sem_nulos
from entrada import Campo
from erros import ErroCRUD, exigir, traduz_erros

NOME = "Estudante"
CHAVE = Campo("mat_estudante", obrigatorio=True)
CAMPOS = [
    Campo("mat_estudante", obrigatorio=True, editavel=False),
    Campo("cpf", "int"),
    Campo("MC", "float"),
    Campo("ano_ingresso", "int"),
]


def confere_usuario(db, cpf):
    #o mongo não confere chave estrangeira, então é aqui
    if db.usuarios.find_one({"cpf": cpf}) is None:
        raise ErroCRUD("Não existe usuário com o CPF %s. Cadastre o usuário antes." % cpf)


@traduz_erros
def criar(db, dados):
    exigir(dados, "mat_estudante")
    if dados.get("cpf") is not None:
        confere_usuario(db, dados["cpf"])
    db.estudantes.insert_one(sem_nulos(dados))
    return "Estudante %s cadastrado." % dados["mat_estudante"]


@traduz_erros
def listar(db, mat=None):
    filtro = {} if mat is None else {"mat_estudante": mat}
    return list(db.estudantes.find(filtro, {"_id": 0}).sort("mat_estudante", 1))


@traduz_erros
def atualizar(db, mat, alteracoes):
    if alteracoes.get("cpf") is not None:
        confere_usuario(db, alteracoes["cpf"])
    atualizar_um(db.estudantes, {"mat_estudante": mat}, alteracoes)
    return "Estudante atualizado."


@traduz_erros
def deletar(db, mat):
    doc = db.estudantes.find_one_and_delete({"mat_estudante": mat})
    if doc is None:
        raise ErroCRUD("Estudante não encontrado.")

    #igual ao on delete cascade do sql: tira o aluno das turmas e dos planos
    #os vínculos já foram embora junto com o documento
    db.turmas.update_many({"estudantes_matriculados.mat_estudante": mat},
                          {"$pull": {"estudantes_matriculados": {"mat_estudante": mat}}})
    db.projetos.update_many({"planos.mat_estudante": mat},
                            {"$pull": {"planos": {"mat_estudante": mat}}})

    qtd = len(doc.get("vinculos") or [])
    return "Estudante deletado (%d vínculo(s) removido(s) junto)." % qtd