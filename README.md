# Chat API

API Flask para chat, organizada em DDD, com autenticacao baseada no JWT emitido pela API em `../api`.

## Stack

- Python 3.12
- Flask
- PyJWT
- requests
- pytest
- Docker + docker compose

## Estrutura

```text
.
|-- app.py
|-- config.py
|-- docker-compose.yml
|-- Dockerfile
|-- requirements.txt
|-- src/
|   |-- agent/
|   |   |-- application/
|   |   |-- domain/
|   |   `-- routes.py
|   `-- shared/
|       |-- auth/
|       `-- http/
`-- tests/
```

## Variaveis de ambiente

Copie `.env.example` para `.env` caso precise customizar.

- `FLASK_APP=app.py`
- `FLASK_ENV=development`
- `PORT=5000`
- `JWT_SECRET_KEY=development-jwt-secret-key-with-32-bytes`
- `JWT_ALGORITHMS=HS256`
- `AUTH_API_BASE_URL=http://host.docker.internal:5000`
- `AUTH_API_REFRESH_PATH=/auth/refresh`
- `REQUEST_TIMEOUT_SECONDS=5`

## Subir a aplicacao

```bash
docker compose up --build
```

A API fica disponivel em `http://localhost:5001`.

## Endpoints

- `GET /health`
- `GET /agent/chat`

## Autenticacao

### Token valido

Envie o access token no header `Authorization`:

```bash
curl -i http://localhost:5001/agent/chat \
	-H "Authorization: Bearer <access-token>"
```

Resposta esperada:

```json
{
	"user": {
		"id": 1,
		"name": null
	}
}
```

### Access token expirado com refresh

Se o access token expirar, envie tambem o refresh token em `X-Refresh-Token`. A API vai tentar obter um novo access token na API `../api`.

```bash
curl -i http://localhost:5001/agent/chat \
	-H "Authorization: Bearer <expired-access-token>" \
	-H "X-Refresh-Token: <refresh-token>"
```

Quando o refresh funcionar, o novo access token volta no header `X-Access-Token`.

## Rodar testes

```bash
docker compose run --rm chat-api pytest -q
```
