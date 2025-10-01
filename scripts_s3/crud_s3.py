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

# Upload de arquivo
def upload_to_s3(local_file, bucket, s3_file):
    s3 = get_s3_client()
    try:
        s3.upload_file(local_file, bucket, s3_file)
        print(f"✅ Upload do arquivo {local_file} para o bucket {bucket} como {s3_file} concluído com sucesso.")
        return True
    except FileNotFoundError:
        print("❌ Arquivo local não encontrado.")
        return False
    except NoCredentialsError:
        print("❌ Credenciais AWS não encontradas ou inválidas.")
        return False
    except ClientError as e:
        print(f"❌ Erro ao enviar arquivo: {e}")
        return False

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

# Remover arquivo do bucket
def delete_from_s3(bucket, s3_file):
    s3 = get_s3_client()
    try:
        s3.delete_object(Bucket=bucket, Key=s3_file)
        print(f"🗑️ Arquivo {s3_file} removido do bucket {bucket} com sucesso.")
        return True
    except ClientError as e:
        print(f"❌ Erro ao remover arquivo: {e}")
        return False


# =====================
# Exemplo de uso
# =====================
if __name__ == "__main__":
    bucket_name = "bucket_netflix"
    local_file_path = "../datasets/clientes.csv"
    s3_file_name = "clientes.csv"

    # 1. Upload
    upload_to_s3(local_file_path, bucket_name, s3_file_name)

    # 2. Listar
    list_files(bucket_name)

    # 3. Remover
    delete_from_s3(bucket_name, s3_file_name)

    # 4. Listar novamente para conferir
    list_files(bucket_name)
