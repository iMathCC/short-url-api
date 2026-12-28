# Short URL API

**Português** | [English](README.en.md)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.143-009688?logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
[![CI](https://github.com/iMathCC/short-url-api/actions/workflows/ci.yml/badge.svg)](https://github.com/iMathCC/short-url-api/actions/workflows/ci.yml)

API que encurta links, redireciona para a URL original e conta os cliques. Feita com FastAPI, SQLAlchemy e SQLite.

É um projeto de estudo. As correções de dezembro de 2026 foram feitas com assistência de IA (Claude Code).

## Exemplo

Criar um link:

```bash
curl -i http://localhost:8000/shorten \
  -H 'Content-Type: application/json' \
  -d '{"url": "https://docs.python.org/3/library/sqlite3.html"}'
```

```
HTTP/1.1 201 Created
content-type: application/json

{"short_url":"http://localhost:8000/gF97D2","original_url":"https://docs.python.org/3/library/sqlite3.html","short_code":"gF97D2"}
```

O código é aleatório; troque `gF97D2` pelo que você recebeu. Abrir o link:

```bash
curl -i http://localhost:8000/gF97D2
```

```
HTTP/1.1 307 Temporary Redirect
cache-control: no-store
location: https://docs.python.org/3/library/sqlite3.html
```

Consultar os cliques, sem contar mais um:

```bash
curl http://localhost:8000/links/gF97D2
```

```json
{"short_code":"gF97D2","original_url":"https://docs.python.org/3/library/sqlite3.html","clicks":1,"created_at":"2026-12-28T13:12:49.104498Z"}
```

As respostas são reais; dos cabeçalhos, ficaram só os que importam aqui.

## Como rodar

Com Docker:

```bash
git clone https://github.com/iMathCC/short-url-api.git
cd short-url-api
docker compose up --build
```

A API fica em http://localhost:8000 e a documentação (Swagger) em http://localhost:8000/docs. Por padrão, só a própria máquina acessa a API. Os links ficam em um volume do Docker e continuam lá depois de reiniciar ou recriar o contêiner.

Sem Docker, com Python 3.12:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

## Variáveis de ambiente

| Variável | Para que serve | Padrão |
| --- | --- | --- |
| `BASE_URL` | Início do `short_url` devolvido | `http://localhost:8000` |
| `DATABASE_URL` | Endereço do banco SQLite | `sqlite:///./shortener.db` (no Docker, `/app/data/shortener.db`) |

## Testes

Com o ambiente virtual ativo:

```bash
pytest
ruff check .
```

Os testes usam um banco temporário. O CI roda os dois comandos, confere a formatação e também sobe o Docker Compose do zero, cria um link, segue o redirecionamento e confere o clique.

## Decisões técnicas

- **Contagem atômica:** o clique é somado pelo banco, em um único `UPDATE`. Ler o valor, somar em Python e gravar perdia cliques quando havia acessos simultâneos.
- **Colisão de código:** a coluna `short_code` é única. A API tenta inserir e, se o código já existir, gera outro, até 5 vezes; depois disso responde 503. Consultar antes de inserir deixaria duas requisições escolherem o mesmo código.
- **Redirecionamento 307 com `Cache-Control: no-store`:** o navegador não guarda o destino, então todo acesso passa pela API e é contado.

## Limitações

- Não tem autenticação: qualquer pessoa com acesso à API pode criar links e consultar os cliques.
- Não tem limite de requisições.
- Não verifica se o destino é seguro, só se é uma URL `http` ou `https`.
- O SQLite aceita uma escrita por vez, o que serve para uso pequeno.

Por isso, não deve ser exposta na internet do jeito que está.

## Licença

[MIT](LICENSE)
