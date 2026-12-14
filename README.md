# rh-copilot

API em **FastAPI** de um assistente de RH com IA (demo de hackathon). Um agente LangChain com Gemini responde perguntas em linguagem natural sobre um funcionário (horas extras, banco de horas, faltas, férias, afastamentos) e gera relatórios em PDF.

> ⚠️ **Projeto de demonstração.** Os dados são fictícios e a autenticação é simplificada. Não use em produção sem corrigir os pontos da seção "Limitações conhecidas".

## Como rodar

Configuração (uma vez):

```bash
cp .env.example .env   # preencha GOOGLE_API_KEY, JWT_SECRET e SENHA_DEMO
```

Com Docker (recomendado):

```bash
make up      # sobe a API em http://localhost:8000/docs
make logs    # acompanha os logs
make down    # para (o banco SQLite é mantido no volume)
```

Ou localmente: `make install` e `make run`. Veja todos os comandos com `make help`. Testes: `make test`.

## Autenticação (OAuth2 + JWT)

Faça login em `POST /token` (formulário `username` e `password`) para receber um JWT, e envie-o em `Authorization: Bearer <token>`. O botão **Authorize** do `/docs` faz esse fluxo automaticamente. O token expira em 60 minutos.

Usuários de demonstração (todos com a senha definida em `SENHA_DEMO`):

| Usuário | Perfil | Nome |
|---|---|---|
| `joao` | funcionário | João Silva |
| `maria` | gestor (gestora de João) | Maria Gerente |
| `carlos` | RH | Carlos RH |

Os dados ficam em SQLite (`rh.db`, ou `/data/rh.db` no Docker), criado e populado na primeira execução.

## Endpoints

| Método | Rota | Quem acessa |
|---|---|---|
| POST | `/token` | Login, retorna o JWT |
| POST | `/assistente-funcionario` | Funcionário (próprios dados); gestor/RH informam `nome` |
| POST | `/assistente-gestor` | Gestor, apenas para a própria equipe |
| POST | `/assistente-rh` | Somente RH, qualquer funcionário |
| GET | `/relatorio-funcionario?nome=...` | Mesmas regras de acesso; retorna PDF |

Exemplo:

```bash
TOKEN=$(curl -s -X POST localhost:8000/token -d "username=joao&password=$SENHA_DEMO" | jq -r .access_token)

curl -X POST localhost:8000/assistente-funcionario \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"pergunta": "Tenho férias vencidas?"}'
```

## Limitações conhecidas

- Projeto de demonstração: SQLite, usuários e senha única de demonstração, sem cadastro de usuários nem refresh token.
- Dados de RH são enviados a um LLM externo: avaliar LGPD, consentimento e auditoria.

## Licença

MIT
