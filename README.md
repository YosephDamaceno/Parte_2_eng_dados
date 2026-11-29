# Parte_2_eng_dados
CRUD de usuário, curso, estudante e vínculo no MongoDB (mapeamento do banco `universidade`).

## Como rodar

```
python -m venv .venv
.venv\Scripts\activate          (linux/mac: source .venv/bin/activate)
pip install -r requirements.txt
copie o .env.example para .env e coloque a URI do mongo
cd crud_mongo
python setup_db.py              (só na primeira vez: cria coleções, validadores e índices)
python main.py                  (menu do crud)
```

## Arquivos

| arquivo | o que faz |
|---|---|
| config.py | lê MONGO_URI e MONGO_DB do .env |
| db.py | conecta no mongo |
| schemas.py | validadores $jsonSchema de todas as coleções |
| setup_db.py | cria as coleções e os índices únicos |
| erros.py | troca os erros do pymongo por mensagens mais claras |
| base.py | funções de apoio (montar o update, tirar campos vazios) |
| sequencias.py | gera idCurso e idVinculo (o mongo não tem serial) |
| entrada.py | leitura e conversão do que o usuário digita |
| usuarios.py, cursos.py, estudantes.py, vinculos.py | o crud de cada um |
| main.py | menu |

## Como ficou o mapeamento (parte do crud)

- `usuarios`, `cursos` e `estudantes` são coleções.
- `vinculo` fica dentro do estudante, na lista `vinculos`.
- usuario -> estudante é ligado pelo `cpf`, vinculo -> curso pelo `idCurso`.

## Restrições

- Chave e unique: índices únicos (setup_db.py).
- Not null e domínio (enum, min/max): `$jsonSchema`.
- Chave estrangeira: o mongo não confere, então o código confere antes de gravar
  (estudante precisa de um usuário, vínculo precisa de estudante e curso).
- O que o sql fazia no `on delete`, o código reproduz:
  - deletar usuário: estudante e professor ficam sem cpf (set null)
  - deletar estudante: sai das turmas e dos planos (cascade), os vínculos vão junto
  - deletar curso: bloqueado se tiver vínculo usando (no sql era set null, mas o vínculo exige curso)
- A chave (cpf, idCurso, mat_estudante, idVinculo) não muda no update.

## Observações

- No atualizar, enter mantém o valor e `-` apaga o campo.
- Datas no formato AAAA-MM-DD.
- Campos vazios não são gravados (não vai `null` pro banco).
