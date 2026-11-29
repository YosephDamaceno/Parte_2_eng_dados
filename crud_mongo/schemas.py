#validação ($jsonSchema) de cada coleção
#o schema cuida de: campo obrigatório, tipo, enum e limites (min/max)
#o que ele NÃO faz: conferir chave estrangeira, isso fica no código do crud

#valores dos enums do script sql
JORNADAS = ["20h", "40h", "DE"]
FORMACOES = ["Graduação", "Especialização", "Mestrado", "Doutorado"]
GRAUS = ["Bacharelado", "Licenciatura Plena"]
NIVEIS = ["Graduação", "Mestrado", "Doutorado", "Lato"]
TURNOS = ["Matutino", "Vespertino", "Noturno", "Turno Indefinido"]
STATUS_VINCULO = ["Ativo", "Cancelada", "Formando", "Graduado"]

#data sempre como tipo date, nunca texto
DATA = ["date", "null"]
NUM = ["double", "int", "long", "number", "null"]


def get_schemas():
    return {
        "usuarios": {"$jsonSchema": {
            "bsonType": "object",
            "required": ["cpf", "nome"],
            "properties": {
                "cpf": {"bsonType": ["number", "long", "int"]},
                "nome": {"bsonType": "string", "maxLength": 100},
                "data_nascimento": {"bsonType": DATA},
                "email": {"bsonType": ["array", "null"], "items": {"bsonType": "string"}},
                "telefone": {"bsonType": ["array", "null"], "items": {"bsonType": "string"}},
                "login": {"bsonType": ["string", "null"], "maxLength": 45},
                "senha": {"bsonType": ["string", "null"], "maxLength": 32},
            },
        }},

        "professores": {"$jsonSchema": {
            "bsonType": "object",
            "required": ["mat_professor"],
            "properties": {
                "mat_professor": {"bsonType": "string", "maxLength": 7},
                "cpf": {"bsonType": ["number", "long", "int", "null"]},
                "departamento": {"bsonType": ["string", "null"], "maxLength": 5},
                "formacao": {"enum": FORMACOES + [None]},
                "data_admissao": {"bsonType": DATA},
                "tipo_jornada_trabalho": {"enum": JORNADAS + [None]},
                "salario": {"bsonType": NUM, "minimum": 0},
            },
        }},

        "departamentos": {"$jsonSchema": {
            "bsonType": "object",
            "required": ["cod_depto", "nome"],
            "properties": {
                "cod_depto": {"bsonType": "string", "maxLength": 5},
                "nome": {"bsonType": "string", "maxLength": 50},
                "chefe": {"bsonType": ["string", "null"], "maxLength": 7},
                "orcamento": {"bsonType": NUM, "minimum": 0.01},
                "comissal": {"bsonType": NUM},
            },
        }},

        "cursos": {"$jsonSchema": {
            "bsonType": "object",
            "required": ["idCurso", "nome", "turno"],
            "properties": {
                "idCurso": {"bsonType": ["int", "number", "long"]},
                "nome": {"bsonType": "string", "maxLength": 100},
                "grau": {"enum": GRAUS + [None]},
                "turno": {"enum": TURNOS},
                "campus": {"bsonType": ["string", "null"], "maxLength": 100},
                "nivel": {"enum": NIVEIS + [None]},
            },
        }},

        "estudantes": {"$jsonSchema": {
            "bsonType": "object",
            "required": ["mat_estudante"],
            "properties": {
                "mat_estudante": {"bsonType": "string", "maxLength": 7},
                "cpf": {"bsonType": ["number", "long", "int", "null"]},
                "MC": {"bsonType": NUM, "minimum": 0, "maximum": 10},
                "ano_ingresso": {"bsonType": ["int", "number", "null"]},
                #os vínculos ficam dentro do estudante
                "vinculos": {
                    "bsonType": ["array", "null"],
                    "items": {
                        "bsonType": "object",
                        "required": ["idVinculo", "curso"],
                        "properties": {
                            "idVinculo": {"bsonType": ["int", "long"]},
                            "curso": {"bsonType": ["int", "long"]},
                            "data_entrada": {"bsonType": DATA},
                            "status": {"enum": STATUS_VINCULO + [None]},
                            "data_saida": {"bsonType": DATA},
                        },
                    },
                },
            },
        }},

        "disciplinas": {"$jsonSchema": {
            "bsonType": "object",
            "required": ["cod_disc", "nome"],
            "properties": {
                "cod_disc": {"bsonType": "string", "maxLength": 8},
                "nome": {"bsonType": "string", "maxLength": 40},
                "pre_req": {"bsonType": ["string", "null"], "maxLength": 8},
                "creditos": {"bsonType": ["int", "number", "null"], "minimum": 1, "maximum": 11},
                "depto_responsavel": {"bsonType": ["string", "null"], "maxLength": 5},
            },
        }},

        #turma junta as tabelas leciona, alocacao e cursa
        "turmas": {"$jsonSchema": {
            "bsonType": "object",
            "required": ["id_turma", "cod_disc"],
            "properties": {
                "id_turma": {"bsonType": ["int", "number", "long"]},
                "cod_disc": {"bsonType": "string", "maxLength": 8},
                "numero": {"bsonType": ["int", "number", "null"]},
                "ano": {"bsonType": ["int", "number", "null"]},
                "semestre": {"bsonType": ["int", "number", "null"]},
                #leciona
                "professores": {"bsonType": ["array", "null"], "items": {"bsonType": "string"}},
                #alocacao
                "alocacoes": {
                    "bsonType": ["array", "null"],
                    "items": {
                        "bsonType": "object",
                        "properties": {
                            "id_horario": {"bsonType": ["int", "long"]},
                            "id_sala": {"bsonType": ["int", "long"]},
                        },
                    },
                },
                #cursa
                "estudantes_matriculados": {
                    "bsonType": ["array", "null"],
                    "items": {
                        "bsonType": "object",
                        "required": ["mat_estudante"],
                        "properties": {
                            "mat_estudante": {"bsonType": "string"},
                            "nota": {"bsonType": NUM},
                        },
                    },
                },
            },
        }},

        "semestres": {"$jsonSchema": {
            "bsonType": "object",
            "required": ["ano", "semestre"],
            "properties": {
                "ano": {"bsonType": ["int", "number"]},
                "semestre": {"bsonType": ["int", "number"]},
                "data_inicio": {"bsonType": DATA},
                "data_fim": {"bsonType": DATA},
            },
        }},

        "projetos": {"$jsonSchema": {
            "bsonType": "object",
            "required": ["id_projeto"],
            "properties": {
                "id_projeto": {"bsonType": ["int", "number"]},
                "descricao": {"bsonType": ["string", "null"]},
                #tabela plano
                "planos": {
                    "bsonType": ["array", "null"],
                    "items": {
                        "bsonType": "object",
                        "properties": {
                            "mat_professor": {"bsonType": "string"},
                            "mat_estudante": {"bsonType": "string"},
                            "ano": {"bsonType": ["int", "long"]},
                        },
                    },
                },
            },
        }},

        "salas": {"$jsonSchema": {
            "bsonType": "object",
            "required": ["id_sala"],
            "properties": {
                "id_sala": {"bsonType": ["int", "number"]},
                "descricao": {"bsonType": ["string", "null"]},
            },
        }},

        "horarios": {"$jsonSchema": {
            "bsonType": "object",
            "required": ["id_horario", "dia", "slot"],
            "properties": {
                "id_horario": {"bsonType": ["int", "number"]},
                "dia": {"bsonType": "string"},
                "slot": {"bsonType": ["int", "number"]},
            },
        }},
    }