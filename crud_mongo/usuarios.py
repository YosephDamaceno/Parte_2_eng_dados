from base import atualizar_um, sem_nulos
from entrada import Campo
from erros import ErroCRUD, exigir, traduz_erros

NOME = "Usuário"
CHAVE = Campo("cpf", "int", obrigatorio=True)
CAMPOS = [
    Campo("cpf", "int", obrigatorio=True, editavel=False),
    Campo("nome", obrigatorio=True),
    Campo("data_nascimento", "data"),
    Campo("email", "lista"),
    Campo("telefone", "lista"),
    Campo("login"),
    Campo("senha"),
]


@traduz_erros
def criar(db, dados):
    exigir(dados, "cpf", "nome")
    doc = sem_nulos(dados)
    db.usuarios.insert_one(doc)
    return "Usuário %s cadastrado." % doc["cpf"]


@traduz_erros
def listar(db, cpf=None):
    filtro = {} if cpf is None else {"cpf": cpf}
    return list(db.usuarios.find(filtro, {"_id": 0}).sort("cpf", 1))


@traduz_erros
def atualizar(db, cpf, alteracoes):
    atualizar_um(db.usuarios, {"cpf": cpf}, alteracoes)
    return "Usuário atualizado."


@traduz_erros
def deletar(db, cpf):
    resultado = db.usuarios.delete_one({"cpf": cpf})
    if resultado.deleted_count == 0:
        raise ErroCRUD("Usuário não encontrado.")

    #igual ao on delete set null do sql: estudante e professor ficam sem cpf
    est = db.estudantes.update_many({"cpf": cpf}, {"$unset": {"cpf": ""}})
    prof = db.professores.update_many({"cpf": cpf}, {"$unset": {"cpf": ""}})
    return "Usuário deletado. (%d estudante(s) e %d professor(es) ficaram sem cpf)" % (
        est.modified_count, prof.modified_count)