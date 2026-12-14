# rh-copilot

API em **FastAPI** de um assistente de RH com IA (demo de hackathon). Um agente LangChain com Gemini responde perguntas em linguagem natural sobre um funcionário (horas extras, banco de horas, faltas, férias, afastamentos) e gera relatórios em PDF.

> ⚠️ **Projeto de demonstração.** Os dados são fictícios e a autenticação é simplificada. Não use em produção sem corrigir os pontos da seção "Limitações conhecidas".

## Como rodar

```bash
cp .env.example .env   # preencha GOOGLE_API_KEY
uv sync
uv run uvicorn main:app --reload
```

Documentação interativa em http://localhost:8000/docs.

## Endpoints

| Método | Rota | Descrição |
|---|---|---|
| POST | `/assistente-funcionario` | Pergunta sobre o próprio funcionário (ou informado, no caso de gestor) |
| POST | `/assistente-gestor` | Gestor consulta outro funcionário |
| POST | `/assistente-rh` | Consulta pelo RH |
| GET | `/relatorio-funcionario?nome=...` | Relatório em PDF |

Autenticação via `Authorization: Bearer <token>`, com os tokens de demo `funcionario`, `gestor` e `rh`.

Exemplo:

```bash
curl -X POST localhost:8000/assistente-funcionario \
  -H "Authorization: Bearer funcionario" \
  -H "Content-Type: application/json" \
  -d '{"pergunta": "Tenho férias vencidas?"}'
```

## Limitações conhecidas

- Tokens fixos no código (`auth.py`); falta JWT/OAuth.
- `/assistente-rh` não verifica o perfil e `/assistente-gestor` não limita o gestor à própria equipe.
- Agente usa `initialize_agent` com `AgentType.OPENAI_FUNCTIONS` e `gemini-1.5-pro`, que precisam ser migrados (tool calling / LangGraph e modelo atual).
- Cache sem TTL, guardando o prompt em vez da resposta.
- Dados em memória (`db.py`), sem banco real, sem testes, sem Docker/CI.
- Dados de RH são enviados a um LLM externo: avaliar LGPD, consentimento e auditoria.

## Licença

MIT
