import os
os.environ['AWS_ACCESS_KEY_ID'] = 'testing'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'testing'
os.environ['AWS_SECURITY_TOKEN'] = 'testing'
os.environ['AWS_SESSION_TOKEN'] = 'testing'
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'
os.environ['DYNAMODB_TABLE_NAME'] = 'parcial3-test'

import json
import pytest
import boto3
from moto import mock_aws
from lambda.handler import lambda_handler


def create_table(dynamodb):
    return dynamodb.create_table(
        TableName='parcial3-test',
        KeySchema=[{'AttributeName': 'shortCode', 'KeyType': 'HASH'}],
        AttributeDefinitions=[{'AttributeName': 'shortCode', 'AttributeType': 'S'}],
        BillingMode='PAY_PER_REQUEST'
    )


@mock_aws
def test_redireccion_exitosa():
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    table = create_table(dynamodb).Table if False else dynamodb.Table('parcial3-test')
    create_table(dynamodb)
    table.put_item(Item={
        'shortCode': 'abc123',
        'originalUrl': 'https://google.com',
        'visits': 0,
        'visitDates': []
    })
    event = {
        'pathParameters': {'shortCode': 'abc123'},
        'httpMethod': 'GET'
    }
    response = lambda_handler(event, {})
    assert response['statusCode'] == 302
    assert response['headers']['Location'] == 'https://google.com'


@mock_aws
def test_short_code_no_encontrado():
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    create_table(dynamodb)
    event = {
        'pathParameters': {'shortCode': 'noexiste'},
        'httpMethod': 'GET'
    }
    response = lambda_handler(event, {})
    assert response['statusCode'] == 404


@mock_aws
def test_sin_short_code():
    event = {
        'pathParameters': {},
        'httpMethod': 'GET'
    }
    response = lambda_handler(event, {})
    assert response['statusCode'] == 400


@mock_aws
def test_cors_headers():
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    create_table(dynamodb)
    event = {
        'pathParameters': {'shortCode': 'noexiste'},
        'httpMethod': 'GET'
    }
    response = lambda_handler(event, {})
    assert response['headers']['Access-Control-Allow-Origin'] == '*'