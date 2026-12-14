# rh-copilot

API em **FastAPI** de um assistente de RH com IA (demo de hackathon). Um agente LangChain com Gemini responde perguntas em linguagem natural sobre um funcionário (horas extras, banco de horas, faltas, férias, afastamentos) e gera relatórios em PDF.

> ⚠️ **Projeto de demonstração.** Os dados são fictícios e a autenticação é simplificada. Não use em produção sem corrigir os pontos da seção "Limitações conhecidas".

## Como rodar

```bash
cp .env.example .env   # preencha GOOGLE_API_KEY e os TOKEN_*
uv sync
uv run uvicorn main:app --reload
```

Documentação interativa em http://localhost:8000/docs. Testes: `uv run pytest -q`.

## Endpoints

| Método | Rota | Quem acessa |
|---|---|---|
| POST | `/assistente-funcionario` | Funcionário (próprios dados); gestor/RH informam `nome` |
| POST | `/assistente-gestor` | Gestor, apenas para a própria equipe |
| POST | `/assistente-rh` | Somente RH, qualquer funcionário |
| GET | `/relatorio-funcionario?nome=...` | Mesmas regras de acesso; retorna PDF |

Autenticação via `Authorization: Bearer <token>`. Os tokens de demonstração (`TOKEN_FUNCIONARIO`, `TOKEN_GESTOR`, `TOKEN_RH`) são definidos no `.env`.

Exemplo:

```bash
curl -X POST localhost:8000/assistente-funcionario \
  -H "Authorization: Bearer $TOKEN_FUNCIONARIO" \
  -H "Content-Type: application/json" \
  -d '{"pergunta": "Tenho férias vencidas?"}'
```

## Limitações conhecidas

- Autenticação simplificada por tokens estáticos no `.env`; em produção, use JWT/OAuth.
- Dados fictícios em memória (`db.py`), sem banco real.
- Dados de RH são enviados a um LLM externo: avaliar LGPD, consentimento e auditoria.

## Licença

MIT
