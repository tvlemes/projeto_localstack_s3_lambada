import boto3

def delete_from_s3(bucket, s3_file):
    # Cliente configurado para LocalStack
    s3 = boto3.client(
        "s3",
        endpoint_url="http://localhost:4566",  # LocalStack
        aws_access_key_id="test",
        aws_secret_access_key="test",
        region_name="us-east-1"
    )

    try:
        s3.delete_object(Bucket=bucket, Key=s3_file)
        print(f"🗑️  Arquivo {s3_file} removido do bucket {bucket} com sucesso.")
        return True

    except Exception as e:
        print(f"❌ Erro ao remover arquivo: {e}")
        return False


# Exemplo de uso:
bucket_name = 'bucket-netflix'  # nome do bucket criado no Terraform
s3_file_name = 'clientes.csv'  # nome do arquivo no S3

delete_from_s3(bucket_name, s3_file_name)
