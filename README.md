# Módulo 2 — Servicio de Redirección

Sistema acortador de URLs — Parcial 3

## Descripción

Recibe un `shortCode` en la URL, busca la URL original en DynamoDB, incrementa el contador de visitas, registra la fecha, y redirige al usuario con HTTP 302.

## Arquitectura

```
GET /{shortCode}
     │
     ▼
API Gateway (HTTP API)
     │
     ▼
Lambda (Python 3.12)
     │
     ├─► DynamoDB: GetItem (buscar shortCode)
     ├─► DynamoDB: UpdateItem (incrementar visits + agregar fecha)
     │
     └─► HTTP 302 → Location: https://url-original.com
```

## Endpoint

```
GET https://<api-id>.execute-api.us-east-1.amazonaws.com/{shortCode}
```

### Respuestas

| Caso | HTTP | Descripción |
|------|------|-------------|
| Encontrado | 302 | Redirige a la URL original |
| No existe | 404 | `{ "error": "URL no encontrada..." }` |
| Sin código | 400 | `{ "error": "shortCode no proporcionado" }` |
| Error interno | 500 | `{ "error": "Error interno..." }` |

## Variables de entorno (Lambda)

| Variable | Valor |
|----------|-------|
| `DYNAMODB_TABLE_NAME` | `parcial3` |
| `AWS_ACCOUNT_ID` | `884404876032` |

## Despliegue

### Pre-requisitos

- AWS CLI configurado (`aws configure`)
- Terraform >= 1.3.0
- La tabla DynamoDB `parcial3` debe existir (creada por Módulo 1)

### Pasos

```bash
# 1. Clonar el repositorio
git clone <tu-repo-modulo2>
cd modulo2-redireccion

# 2. Inicializar Terraform
terraform init

# 3. Revisar el plan
terraform plan

# 4. Desplegar
terraform apply
```

### Output esperado

```
api_endpoint         = "https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com"
redirect_url_example = "https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com/{shortCode}"
lambda_function_name = "modulo2-redireccion"
dynamodb_table_used  = "parcial3"
```

## Prueba

```bash
# Primero acorta una URL con el Módulo 1:
curl -X POST https://0rwxznbvqe.execute-api.us-east-1.amazonaws.com/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://google.com"}'
# Obtienes: { "shortUrl": "https://...../abc123" }

# Luego prueba la redirección (usa -L para seguir el redirect):
curl -L https://<tu-api-m2>.execute-api.us-east-1.amazonaws.com/abc123

# Sin seguir el redirect (ver el 302):
curl -I https://<tu-api-m2>.execute-api.us-east-1.amazonaws.com/abc123
```

## Permisos IAM

Este módulo **solo** requiere permisos sobre la tabla `parcial3`:
- `dynamodb:GetItem` — buscar el shortCode
- `dynamodb:UpdateItem` — incrementar visitas y agregar fecha

**NO** tiene permisos para crear, eliminar ni modificar la estructura de la tabla.

## Coordinación con el grupo

| Dato | Valor |
|------|-------|
| Tabla DynamoDB | `parcial3` |
| Región | `us-east-1` |
| Account ID | `884404876032` |
| ARN tabla (M1) | `arn:aws:dynamodb:us-east-1:884404876032:table/parcial3` |
| Endpoint M1 | `https://0rwxznbvqe.execute-api.us-east-1.amazonaws.com/shorten` |
