# 📘 Tutorial Completo de AWS Lambda (com LocalStack no Docker)

## 🔹 1. O que é o AWS Lambda?

O AWS Lambda é um serviço serverless que executa código sem necessidade de gerenciar servidores. Você só fornece o código (ZIP ou imagem Docker), define a runtime (Python, Node.js, etc.) e a AWS gerencia a execução.
---

## 🔹 2. Pré-requisitos

* Docker e docker-compose instalados.
* AWS CLI configurado.
* LocalStack (para rodar localmente simulando a AWS).
* Python (para testes rápidos).
---

## 🔹 3. Subindo o LocalStack com suporte a Lambda

```yaml
version: '3.9'

    services:

    localstack:
    container_name: localstack
    image: localstack/localstack:latest
    ports:
      - "127.0.0.1:4566:4566"            # LocalStack Gateway
      - "127.0.0.1:4510-4559:4510-4559"  # external services port range
    environment:
      - SERVICES=s3,lambda,apigateway
      - DEBUG=${DEBUG:-0}
      - DATA_DIR=/tmp/localstack/data
      - LAMBDA_EXECUTOR=docker
      - LOCALSTACK_HOST=localstack
      - DOCKER_HOST=unix:///var/run/docker.sock
      - AWS_ACCESS_KEY_ID=test 
      - AWS_SECRET_ACCESS_KEY=test
      - AWS_DEFAULT_REGION=us-east-1
    volumes:
      - "${LOCALSTACK_VOLUME_DIR:-./localstack}:/var/lib/localstack"
      - "/var/run/docker.sock:/var/run/docker.sock"
    networks:
      - intranet_bridge
```
---

## 🔹 4. Configuração da AWS CLI para LocalStack

Crie um perfil localstack no AWS CLI:
```bash
aws configure --profile localstack
```

* AWS Access Key ID: test
* AWS Secret Access Key: test
* Default region name: us-east-1
* Default output format: json

Use sempre:
```bash
--endpoint-url=http://localhost:4566 --profile localstack
```
---

## 🔹 5. Criando uma Função Lambda
5.1 Código da Função (lambda_function.py)
```python
def lambda_handler(event, context):
    return {
        "statusCode": 200,
        "body": "Hello from LocalStack Lambda!"
    }
```
5.2 Criar pacote ZIP
```bash
zip -r lambda_function.zip lambda_function.py
```
5.3 Criar a Função (AWS CLI)
```bash
aws lambda create-function \
  --function-name function-netflix \
  --runtime python3.8 \
  --role arn:aws:iam::000000000000:role/lambda-role \
  --handler lambda_function_netflix.lambda_handler \
  --zip-file fileb://lambda_function.zip \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```
---

## 🔹 6. Executando a Função
```bash
aws lambda invoke \
  --function-name function-netflix \
  --payload '{"bucket_input":"meu-input","key_input":"netflix.parquet","bucket_output":"meu-output","key_output":"netflix_processado.parquet"}' \
  response.json \
  --endpoint-url=http://localhost:4566 \
  --profile localstack

cat response.json
```
--- 

## 🔹 7. Listar Funções

```bash
aws lambda list-functions \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```
---

### 🔹 8. Atualizar Função
Se alterar o código:
```bash 
zip lambda_function.zip lambda_function.py

aws lambda update-function-code \
  --function-name function-netflix \
  --zip-file fileb://lambda_function.zip \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```
---

## 🔹 9. Deletar Funções
Somente uma:
```bash
aws lambda delete-function \
  --function-name function-netflix \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```
Todas (bash loop):
```bash
for fn in $(aws lambda list-functions \
  --query 'Functions[*].FunctionName' \
  --output text \
  --endpoint-url=http://localhost:4566 --profile localstack); do
    aws lambda delete-function --function-name $fn \
    --endpoint-url=http://localhost:4566 --profile localstack
done
```
---

## 🔹 10. Trabalhando com Layers
10.1 Criando um Layer

Exemplo com pandas:
```bash
mkdir python
pip install pandas -t python/
zip -r pandas_layer.zip python
```
Criar:
```bash
aws lambda publish-layer-version \
  --layer-name pandas-layer \
  --zip-file fileb://pandas_layer.zip \
  --compatible-runtimes python3.8 \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```
10.2 Listar Layers:
```bash
aws lambda list-layers \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```
10.3 Deletar Layer
```bash
aws lambda delete-layer-version \
  --layer-name pandas-layer \
  --version-number 1 \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```
---

## 🔹 11. Gerenciar Associações (Função ↔ Layer)
Associar Layer a Função:
```bash
aws lambda update-function-configuration \
  --function-name function-netflix \
  --layers arn:aws:lambda:us-east-1:000000000000:layer:pandas-layer:1 \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```
Listar Layers de uma Função:
```bash
aws lambda get-function-configuration \
  --function-name function-netflix \
  --query 'Layers[*].Arn' \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```
Remover Layer (desassociar)
```bash
aws lambda update-function-configuration \
  --function-name hello-localstack \
  --layers "" \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```
---

## 🔹 12. Fluxos Automáticos (CI/CD / IaC)
Exemplo com Terraform (lambda.tf)
```bash
provider "aws" {
  access_key                  = "test"
  secret_key                  = "test"
  region                      = "us-east-1"
  s3_force_path_style         = true
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  endpoints {
    lambda = "http://localhost:4566"
    iam    = "http://localhost:4566"
  }
}

resource "aws_lambda_function" "hello" {
  function_name = "hello-tf"
  role          = "arn:aws:iam::000000000000:role/lambda-role"
  runtime       = "python3.11"
  handler       = "lambda_function.lambda_handler"
  filename      = "lambda_function.zip"
}
```
Rodar:
```bash
terraform init
terraform apply
```
---

## 🔹 13. Versão com arquivos CSV
Dentro do prompt do Docker siga os passos:
```bash
# Cria um diretório temporário
mkdir package

# Instala dependências no diretório
pip install pandas -t package/
pip install numpy -t package/

# Copia o handler
cp lambda_function_clientes.py package/

# Compacta
cd package
zip -r ../function_clientes.zip .
cd ..
```
Agora rode o comando abaixo no prompt para criar a função Lambda:
```bash
#### 4️⃣ Criando a função Lambda:
aws lambda create-function \
  --function-name function-clientes \
  --runtime python3.13 \
  --role arn:aws:iam::000000000000:role/lambda-role \
  --handler lambda_function_clientes.lambda_handler \
  --zip-file fileb://function_clientes.zip \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```
Em seguida para rodar a função rode o comando abaixo:
```bash
#### 4️⃣ Invocar Lambda manualmente:
aws lambda invoke \
  --function-name function-clientes \
  --payload '{"bucket_input":"meu-input","key_input":"clientes.csv","bucket_output":"meu-output","key_output":"clientes-processado.csv"}' \
  response.json \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```