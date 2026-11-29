import json
from datetime import datetime

from pymongo.errors import PyMongoError

import cursos
import entrada
import estudantes
import usuarios
import vinculos
from db import conectar
from erros import ErroCRUD

ENTIDADES = [usuarios, cursos, estudantes, vinculos]


def formatar(valor):
    if isinstance(valor, datetime):
        return valor.strftime("%Y-%m-%d")
    return str(valor)


def mostrar(docs):
    if not docs:
        print("Nenhum registro encontrado.")
        return
    for doc in docs:
        print(json.dumps(doc, ensure_ascii=False, indent=2, default=formatar))
    print("(%d registro(s))" % len(docs))


def inserir(db, mod):
    dados = entrada.ler_campos(mod.CAMPOS, "criar")
    print(mod.criar(db, dados))


def listar_todos(db, mod):
    mostrar(mod.listar(db))


def buscar(db, mod):
    chave = entrada.ler_chave(mod.CHAVE)
    mostrar(mod.listar(db, chave))


def atualizar(db, mod):
    print("Qual registro alterar?")
    chave = entrada.ler_chave(mod.CHAVE)
    dados = entrada.ler_campos(mod.CAMPOS, "atualizar")
    print(mod.atualizar(db, chave, dados))


def deletar(db, mod):
    print("Qual registro deletar?")
    chave = entrada.ler_chave(mod.CHAVE)
    if input("Confirma? (s/N): ").strip().lower() != "s":
        print("Cancelado.")
        return
    print(mod.deletar(db, chave))


OPERACOES = [
    ("Inserir", inserir),
    ("Listar todos", listar_todos),
    ("Buscar pela chave", buscar),
    ("Atualizar", atualizar),
    ("Deletar", deletar),
]


def menu_entidade(db, mod):
    while True:
        print("\n--- %s ---" % mod.NOME)
        for i, (nome, _) in enumerate(OPERACOES, 1):
            print("  %d - %s" % (i, nome))
        print("  0 - Voltar")

        opcao = input("> ").strip()
        if opcao == "0":
            return
        if not opcao.isdigit() or not 1 <= int(opcao) <= len(OPERACOES):
            print("Opção inválida.")
            continue

        try:
            OPERACOES[int(opcao) - 1][1](db, mod)
        except ErroCRUD as e:
            print("[ERRO]", e)
        except KeyboardInterrupt:
            print("\nOperação interrompida.")


def menu(db):
    while True:
        print("\n=== CRUD MongoDB ===")
        for i, mod in enumerate(ENTIDADES, 1):
            print("  %d - %s" % (i, mod.NOME))
        print("  0 - Sair")

        opcao = input("> ").strip()
        if opcao == "0":
            return
        if opcao.isdigit() and 1 <= int(opcao) <= len(ENTIDADES):
            menu_entidade(db, ENTIDADES[int(opcao) - 1])
        else:
            print("Opção inválida.")


def main():
    try:
        with conectar() as db:
            print("Conectado ao banco", db.name)
            menu(db)
    except RuntimeError as e:
        print("[CONFIGURAÇÃO]", e)
    except PyMongoError as e:
        print("[ERRO] Não foi possível conectar ao MongoDB:", e)
    except KeyboardInterrupt:
        print("\nEncerrado.")


if __name__ == "__main__":
    main()