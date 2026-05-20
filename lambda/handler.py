import json
import os
import boto3
from datetime import datetime, timezone
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource('dynamodb', region_name=os.environ.get('AWS_REGION', 'us-east-1'))
TABLE_NAME = os.environ.get('DYNAMODB_TABLE_NAME', 'parcial3')
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    print("Event received:", json.dumps(event))

    # Obtener el shortCode del path
    path_params = event.get('pathParameters') or {}
    short_code = path_params.get('shortCode')

    if not short_code:
        return build_response(400, {'error': 'shortCode no proporcionado'})

    try:
        # Buscar en DynamoDB
        response = table.get_item(Key={'shortCode': short_code})
        item = response.get('Item')

        if not item:
            return build_response(404, {'error': f'URL no encontrada para el código: {short_code}'})

        original_url = item.get('originalUrl')
        if not original_url:
            return build_response(500, {'error': 'URL original no encontrada en el registro'})

        # Registrar la visita: incrementar contador y guardar fecha
        visit_date = datetime.now(timezone.utc).isoformat()

        table.update_item(
            Key={'shortCode': short_code},
            UpdateExpression='SET visits = if_not_exists(visits, :zero) + :one, visitDates = list_append(if_not_exists(visitDates, :empty_list), :new_date)',
            ExpressionAttributeValues={
                ':zero': 0,
                ':one': 1,
                ':new_date': [visit_date],
                ':empty_list': []
            }
        )

        print(f"Redirigiendo {short_code} → {original_url}")

        # Retornar HTTP 302 redirect
        return {
            'statusCode': 302,
            'headers': {
                'Location': original_url,
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'GET,OPTIONS'
            },
            'body': json.dumps({'message': f'Redirigiendo a {original_url}'})
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        return build_response(500, {'error': f'Error interno del servidor: {str(e)}'})


def build_response(status_code, body):
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Allow-Methods': 'GET,OPTIONS'
        },
        'body': json.dumps(body)
    }
