import functools

from pymongo.errors import DuplicateKeyError, PyMongoError, WriteError


class ErroCRUD(Exception):
    pass


def exigir(dados, *campos):
    faltando = [c for c in campos if dados.get(c) is None]
    if faltando:
        raise ErroCRUD("Campo obrigatório sem valor: " + ", ".join(faltando))


def motivos_validacao(detalhes):
    #tenta descobrir no erro do mongo qual campo deu problema
    motivos = []
    try:
        regras = detalhes["errInfo"]["details"]["schemaRulesNotSatisfied"]
        for regra in regras:
            if regra.get("operatorName") == "required":
                motivos.append("faltando: " + ", ".join(regra.get("missingProperties", [])))
            elif regra.get("operatorName") == "properties":
                for prop in regra.get("propertiesNotSatisfied", []):
                    for d in prop.get("details", []):
                        motivos.append("campo '%s' inválido (%s)" % (
                            prop.get("propertyName"), d.get("reason", d.get("operatorName"))))
    except (KeyError, TypeError, AttributeError):
        pass
    return motivos


def traduzir(erro):
    if isinstance(erro, DuplicateKeyError):
        chave = (erro.details or {}).get("keyValue")
        if chave:
            return ErroCRUD("Já existe um registro com essa chave: %s" % chave)
        return ErroCRUD("Já existe um registro com essa chave (valor repetido).")

    #121 = documento não passou no $jsonSchema
    if isinstance(erro, WriteError) and erro.code == 121:
        msg = "O documento não passou na validação do schema."
        motivos = motivos_validacao(erro.details or {})
        if motivos:
            msg += "\n   " + "\n   ".join(motivos)
        return ErroCRUD(msg)

    return ErroCRUD("Erro no banco de dados: %s" % erro)


def traduz_erros(funcao):
    #decorator: troca o erro do pymongo por um ErroCRUD com mensagem mais clara
    @functools.wraps(funcao)
    def nova(*args, **kwargs):
        try:
            return funcao(*args, **kwargs)
        except PyMongoError as e:
            raise traduzir(e) from e
    return nova