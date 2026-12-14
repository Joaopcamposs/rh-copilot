.PHONY: help install run test format build up down restart logs ps shell clean

help:  ## Lista os comandos
	@grep -E '^[a-z-]+:.*##' Makefile | awk -F':.*## ' '{printf "  make %-10s %s\n", $$1, $$2}'

install:  ## Instala as dependências (local)
	uv sync

run:  ## Roda a API localmente com reload
	uv run uvicorn main:app --reload

test:  ## Roda os testes
	uv run pytest -x --tb=short -q

format:  ## Formata o código
	uv run ruff format .

build:  ## Builda a imagem Docker
	docker compose build

up:  ## Sobe a API no Docker (http://localhost:8000/docs)
	docker compose up -d --build

down:  ## Para e remove os containers (mantém o banco)
	docker compose down

restart:  ## Reinicia a API no Docker
	docker compose restart

logs:  ## Acompanha os logs
	docker compose logs -f

ps:  ## Status dos containers
	docker compose ps

shell:  ## Abre um shell no container
	docker compose exec api sh

clean:  ## Para tudo e apaga o banco (volume)
	docker compose down -v
