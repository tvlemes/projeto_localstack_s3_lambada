import json
import boto3
from botocore.exceptions import ClientError
import pandas as pd
from io import BytesIO
import numpy as np

def lambda_handler(event, context):

    s3 = boto3.client("s3", endpoint_url="http://localstack:4566")

    bucket_input = event["bucket_input"]
    key_input = event["key_input"]
    bucket_output = event["bucket_output"]
    key_output = event["key_output"]

    try:

        # Carregando os dados do S3
        obj = s3.get_object(Bucket=bucket_input, Key=key_input)
        data = obj["Body"].read()

        # Transformando os dados carregados em Dataframe
        df = pd.read_parquet(BytesIO(data), engine='fastparquet') # ou pyarraw

        # Converte para datetime, tratando múltiplos formatos
        df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")

        # Formata no padrão yyyy-MM-dd
        df["date_added"] = df["date_added"].dt.strftime("%Y-%m-%d")

        # Preenchendo os valores nulos
        df['director'].fillna('noInf', inplace=True)
        df['cast'].fillna('noInf', inplace=True)
        df['country'].fillna('noInf', inplace=True)
        df['date_added'].fillna('1900-01-01', inplace=True)
        df['rating'].fillna('noInf', inplace=True)
        df['duration'].fillna('noInf', inplace=True)

        # Escreve no bucket de saída
        buffer = BytesIO()
        df.to_parquet(buffer, index=False, engine="fastparquet")  # ou fastparquet
        buffer.seek(0)
        s3.put_object(Bucket=bucket_output, Key=key_output, Body=buffer.getvalue())

    

    except ClientError as e:
        if e.response['Error']['Code'] == "NoSuchKey":
            # Lista os arquivos disponíveis no bucket de entrada
            objs = s3.list_objects_v2(Bucket=bucket_input)
            arquivos = [obj["Key"] for obj in objs.get("Contents", [])]

            return {
                "statusCode": 404,
                "error": f"Arquivo '{key_input}' não encontrado no bucket '{bucket_input}'.",
                "disponiveis": arquivos
            }
        else:
            raise