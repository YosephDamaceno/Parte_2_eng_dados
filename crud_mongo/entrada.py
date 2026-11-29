from dataclasses import dataclass
from datetime import datetime

from erros import ErroCRUD


@dataclass
class Campo:
    nome: str
    tipo: str = "str"          #str, int, float, data, lista ou enum
    obrigatorio: bool = False
    opcoes: tuple = ()         #valores aceitos (só para enum)
    editavel: bool = True      #False = não pode mudar no update (chaves)
    automatico: bool = False   #True = o sistema gera, não pergunta


def converter(campo, texto):
    texto = texto.strip()
    if texto == "":
        return None

    try:
        if campo.tipo == "int":
            return int(texto)
        if campo.tipo == "float":
            return float(texto.replace(",", "."))
        if campo.tipo == "data":
            return datetime.strptime(texto, "%Y-%m-%d")
    except ValueError:
        dicas = {"int": "um número inteiro", "float": "um número", "data": "uma data AAAA-MM-DD"}
        raise ErroCRUD("'%s' precisa ser %s." % (campo.nome, dicas[campo.tipo]))

    if campo.tipo == "lista":
        return [item.strip() for item in texto.split(",") if item.strip()]

    if campo.tipo == "enum":
        for op in campo.opcoes:
            if op.lower() == texto.lower():
                return op
        raise ErroCRUD("'%s' precisa ser um destes: %s" % (campo.nome, ", ".join(campo.opcoes)))

    return texto


def dica(campo):
    partes = []
    if campo.tipo == "int":
        partes.append("inteiro")
    elif campo.tipo == "float":
        partes.append("número")
    elif campo.tipo == "data":
        partes.append("AAAA-MM-DD")
    elif campo.tipo == "lista":
        partes.append("separe por vírgula")
    elif campo.tipo == "enum":
        partes.append(" / ".join(campo.opcoes))
    if campo.obrigatorio:
        partes.append("obrigatório")
    return " (" + ", ".join(partes) + ")" if partes else ""


def ler_campos(campos, modo):
    #modo: "criar" ou "atualizar"
    #no atualizar: enter = deixa como está, "-" = apaga o campo
    dados = {}
    if modo == "atualizar":
        print("(enter mantém o valor atual, '-' apaga o campo)")

    for campo in campos:
        if campo.automatico:
            continue
        if modo == "atualizar" and not campo.editavel:
            continue

        while True:
            texto = input("  %s%s: " % (campo.nome, dica(campo)))

            if modo == "atualizar" and texto.strip() == "-":
                dados[campo.nome] = None
                break

            try:
                valor = converter(campo, texto)
            except ErroCRUD as e:
                print("  ->", e)
                continue

            if valor is None and modo == "criar" and campo.obrigatorio:
                print("  -> esse campo é obrigatório")
                continue

            if valor is not None:
                dados[campo.nome] = valor
            break

    return dados


def ler_chave(campo):
    while True:
        texto = input("  %s%s: " % (campo.nome, dica(campo)))
        try:
            valor = converter(campo, texto)
        except ErroCRUD as e:
            print("  ->", e)
            continue
        if valor is None:
            print("  -> informe um valor")
            continue
        return valor