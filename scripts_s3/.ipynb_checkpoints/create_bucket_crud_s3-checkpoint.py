import boto3
import sys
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

# Criar bucket
def create_bucket(bucket):
    s3 = get_s3_client()
    try:
        s3.create_bucket(Bucket=bucket)
        print(f"✅ Bucket '{bucket}' criado com sucesso.")
    except ClientError as e:
        print(f"❌ Erro ao criar bucket: {e}")

# Upload de arquivo
def upload_to_s3(local_file, bucket, s3_file):
    s3 = get_s3_client()
    try:
        s3.upload_file(local_file, bucket, s3_file)
        print(f"✅ Upload do arquivo {local_file} para o bucket {bucket} como {s3_file} concluído com sucesso.")
    except FileNotFoundError:
        print("❌ Arquivo local não encontrado.")
    except NoCredentialsError:
        print("❌ Credenciais AWS não encontradas ou inválidas.")
    except ClientError as e:
        print(f"❌ Erro ao enviar arquivo: {e}")

# Listar arquivos do bucket
def list_files(bucket):
    s3 = get_s3_client()
    try:
        response = s3.list_objects_v2(Bucket=bucket)
        print(f"\n📂 Arquivos no bucket {bucket}:")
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
    except ClientError as e:
        print(f"❌ Erro ao remover arquivo: {e}")


# =====================
# Main com argumentos
# =====================
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso:")
        print(" python s3_crud.py create <bucket>")
        print(" python s3_crud.py upload <arquivo_local> <bucket> [<nome_no_s3>]")
        print(" python s3_crud.py list <bucket>")
        print(" python s3_crud.py drop <arquivo_no_s3> <bucket>")
        sys.exit(1)

    action = sys.argv[1].lower()

    if action == "create":
        if len(sys.argv) < 3:
            print("❌ Uso correto: python s3_crud.py create <bucket>")
            sys.exit(1)
        bucket = sys.argv[2]
        create_bucket(bucket)

    elif action == "upload":
        if len(sys.argv) < 4:
            print("❌ Uso correto: python s3_crud.py upload <arquivo_local> <bucket> [<nome_no_s3>]")
            sys.exit(1)
        local_file = sys.argv[2]
        bucket = sys.argv[3]
        s3_file = sys.argv[4] if len(sys.argv) > 4 else local_file.split("/")[-1]
        upload_to_s3(local_file, bucket, s3_file)

    elif action == "list":
        bucket = sys.argv[2]
        list_files(bucket)

    elif action == "drop":
        if len(sys.argv) < 4:
            print("❌ Uso correto: python s3_crud.py drop <arquivo_no_s3> <bucket>")
            sys.exit(1)
        s3_file = sys.argv[2]
        bucket = sys.argv[3]
        delete_from_s3(bucket, s3_file)

    else:
        print(f"❌ Ação '{action}' não reconhecida. Use: create | upload | list | drop")
