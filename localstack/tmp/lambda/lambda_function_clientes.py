import json
import boto3
from botocore.exceptions import ClientError
import pandas as pd
from io import StringIO

def lambda_handler(event, context):

    s3 = boto3.client("s3", endpoint_url="http://localstack:4566")

    bucket_input = event["bucket_input"]
    key_input = event["key_input"]
    bucket_output = event["bucket_output"]
    key_output = event["key_output"]

    try:

        # Carregando os dados do S3
        obj = s3.get_object(Bucket=bucket_input, Key=key_input)
        data = obj["Body"].read().decode("utf-8")

        df = pd.read_csv(StringIO(data), sep=',')

        # Escreve no bucket de saída
        s3.put_object(Bucket=bucket_output, Key=key_output, Body=df.to_csv(index=False))

        return {
            "statusCode": 200,
            "body": json.dumps(f"Arquivo processado com sucesso: {key_output}")
        }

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