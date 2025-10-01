import boto3
from botocore.exceptions import NoCredentialsError, ClientError

def upload_to_s3(local_file, bucket, s3_file):
    # Cliente configurado para LocalStack
    s3 = boto3.client(
        "s3",
        endpoint_url="http://localhost:4566",  # LocalStack
        aws_access_key_id="test",              # fake key
        aws_secret_access_key="test",          # fake secret
        region_name="us-east-1"
    )

    try:
        s3.upload_file(local_file, bucket, s3_file)
        print(f"✅ Upload do arquivo {local_file} para o bucket {bucket} como {s3_file} concluído com sucesso.")

        # Listar arquivos no bucket após o upload
        response = s3.list_objects_v2(Bucket=bucket)
        print("\n📂 Arquivos no bucket:")
        if "Contents" in response:
            for obj in response["Contents"]:
                print(f" - {obj['Key']}")
                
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


# Exemplo de uso:
local_file_path = '../datasets/clientes.csv'  # coloque o clientes.csv na mesma pasta
bucket_name = 'bucket-netflix'  # nome do bucket criado no Terraform
s3_file_name = 'clientes.csv'  # nome do arquivo no S3

upload_to_s3(local_file_path, bucket_name, s3_file_name)
