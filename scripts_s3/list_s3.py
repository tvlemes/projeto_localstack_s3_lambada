import boto3
from botocore.exceptions import NoCredentialsError, ClientError

# Configuração do cliente para LocalStack
def get_s3_client():
    return boto3.client(
        "s3",
        endpoint_url="http://localhost:4566",  # LocalStack
        aws_access_key_id="test",
        aws_secret_access_key="test",
        region_name="us-east-1"
    )

# Listar arquivos do bucket
def list_files(bucket):
    s3 = get_s3_client()
    try:
        response = s3.list_objects_v2(Bucket=bucket)
        print("\n📂 Arquivos no bucket:")
        if "Contents" in response:
            for obj in response["Contents"]:
                print(f" - {obj['Key']}")
        else:
            print("⚠️ Nenhum arquivo encontrado no bucket.")
    except ClientError as e:
        print(f"❌ Erro ao listar arquivos: {e}")

# =====================
# Exemplo de uso
# =====================
if __name__ == "__main__":
    bucket_name = "bucket_netflix"
    local_file_path = "../datasets/clientes.csv"
    s3_file_name = "clientes.csv"

