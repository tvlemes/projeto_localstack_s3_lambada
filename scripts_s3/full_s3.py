import boto3
import sys
from botocore.exceptions import NoCredentialsError, ClientError

# =====================
# Configuração do cliente
# =====================
def get_s3_client(local=False):
    if local:
        # LocalStack
        return boto3.client(
            "s3",
            endpoint_url="http://localhost:4566",
            aws_access_key_id="test",
            aws_secret_access_key="test",
            region_name="us-east-1"
        )
    else:
        # AWS real
        return boto3.client(
            "s3",
            aws_access_key_id="xxxxx",
            aws_secret_access_key="xxxxxx",
            region_name="sa-east-1"  # ajuste para sua região
        )

# =====================
# Criar bucket
# =====================
def create_bucket(bucket, local=False):
    s3 = get_s3_client(local)
    region = s3.meta.region_name

    try:
        if local or region == "us-east-1":
            s3.create_bucket(Bucket=bucket)
        else:
            s3.create_bucket(
                Bucket=bucket,
                CreateBucketConfiguration={"LocationConstraint": region}
            )
        print(f"✅ Bucket '{bucket}' criado com sucesso na região {region}.")
    except ClientError as e:
        print(f"❌ Erro ao criar bucket: {e}")

# =====================
# Apagar bucket (com todos os arquivos)
# =====================
def delete_bucket(bucket, local=False):
    s3 = get_s3_client(local)
    try:
        response = s3.list_objects_v2(Bucket=bucket)
        if "Contents" in response:
            for obj in response["Contents"]:
                s3.delete_object(Bucket=bucket, Key=obj["Key"])
                print(f"🗑️  Arquivo {obj['Key']} removido do bucket {bucket}.")

        s3.delete_bucket(Bucket=bucket)
        print(f"🗑️  Bucket '{bucket}' removido com sucesso.")
    except ClientError as e:
        print(f"❌ Erro ao apagar bucket: {e}")

# =====================
# Upload de arquivo
# =====================
def upload_to_s3(local_file, bucket, s3_file, local=False):
    s3 = get_s3_client(local)
    try:
        s3.upload_file(local_file, bucket, s3_file)
        print(f"✅ Upload do arquivo {local_file} para o bucket {bucket} como {s3_file} concluído com sucesso.")
    except FileNotFoundError:
        print("❌ Arquivo local não encontrado.")
    except NoCredentialsError:
        print("❌ Credenciais AWS não encontradas ou inválidas.")
    except ClientError as e:
        print(f"❌ Erro ao enviar arquivo: {e}")

# =====================
# Listar todos os buckets
# =====================
def list_buckets(local=False):
    s3 = get_s3_client(local)
    try:
        response = s3.list_buckets()
        print("\n🪣  Buckets existentes:")
        if "Buckets" in response:
            for bucket in response["Buckets"]:
                print(f" - {bucket['Name']}")
        else:
            print("⚠️  Nenhum bucket encontrado.")
    except ClientError as e:
        print(f"❌ Erro ao listar buckets: {e}")

# =====================
# Listar arquivos
# =====================
def list_files(bucket, local=False):
    s3 = get_s3_client(local)
    try:
        response = s3.list_objects_v2(Bucket=bucket)
        print(f"\n📂 Arquivos no bucket {bucket}:")
        if "Contents" in response:
            for obj in response["Contents"]:
                print(f" - {obj['Key']}")
        else:
            print("⚠️  Nenhum arquivo encontrado no bucket.")
    except ClientError as e:
        print(f"❌ Erro ao listar arquivos: {e}")
        print(f'⚠️  Este bucket não existe!')
        

# =====================
# Remover arquivo
# =====================
def delete_from_s3(bucket, s3_file, local=False):
    s3 = get_s3_client(local)
    try:
        s3.delete_object(Bucket=bucket, Key=s3_file)
        print(f"🗑️  Arquivo {s3_file} removido do bucket {bucket} com sucesso.")
    except ClientError as e:
        print(f"❌ Erro ao remover arquivo: {e}")

def help_localstack():
    print(f'\n')
    print("Uso:")
    print(" CRIAR BUCKET          ---> python full_s3.py create-bucket <bucket> [--local]")
    print(" DELETA BUCKET         ---> python full_s3.py delete-bucket <bucket> [--local]")
    print(" UPLOAD ARQUIVO        ---> python full_s3.py upload <arquivo_local> <bucket> [<nome_no_s3>] [--local]")
    print(" LISTA BUCKETS         ---> python full_s3.py list-buckets [--local]")
    print(" LISTA ARQUIVOS BUCKET ---> python full_s3.py list <bucket> [--local]")
    print(" APAGA ARQUIVO BUCKET  ---> python full_s3.py drop-file <arquivo_no_s3> <bucket> [--local]")
    print(" MENU DE AJUDA         ---> python full_s3.py help --local")
    print(f'\n')

# =====================
# Main com argumentos
# =====================
if __name__ == "__main__":
    if len(sys.argv) < 3:
        
        sys.exit(1)

    action = sys.argv[1].lower()
    local_flag = "--local" in sys.argv
    args = [arg for arg in sys.argv[2:] if arg != "--local"]

    if action == "create-bucket":
        bucket = args[0]
        create_bucket(bucket, local=local_flag)

    elif action == "help":
        help_localstack()

    elif action == "delete-bucket":
        bucket = args[0]
        delete_bucket(bucket, local=local_flag)

    elif action == "upload":
        local_file = args[0]
        bucket = args[1]
        s3_file = args[2] if len(args) > 2 else local_file.split("/")[-1]
        upload_to_s3(local_file, bucket, s3_file, local=local_flag)

    elif action == "list":
        bucket = args[0]
        list_files(bucket, local=local_flag)

    elif action == "drop-file":
        s3_file = args[0]
        bucket = args[1]
        delete_from_s3(bucket, s3_file, local=local_flag)

    elif action == "list-buckets":
        list_buckets(local=local_flag)

    else:
        print(f"❌ Ação '{action}' não reconhecida. Use: create-bucket | delete-bucket | upload | list | drop")
