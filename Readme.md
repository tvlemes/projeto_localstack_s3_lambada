<p align="center">
  <img src="./docs/aws.jpg" alt="LocalStack" height="80"/>
  &nbsp;&nbsp;&nbsp;
  <img src="./docs/s3.png" alt="AWS" height="80"/>
  &nbsp;&nbsp;&nbsp;
  <img src="./docs/lambda.png" alt="Terraform" height="80"/>
</p>

# 🌀 Projeto LocalStack - Integração S3 + Lambda

![AWS Lambda](https://img.shields.io/badge/AWS-Lambda-orange?logo=awslambda)
![S3](https://img.shields.io/badge/AWS-S3-blue?logo=amazons3)
![LocalStack](https://img.shields.io/badge/LocalStack-Running-green?logo=docker)
![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/tvlemes/etl-databricks-connect/blob/main/LICENSE)
[![Status](https://img.shields.io/badge/status-Desenvolvimento-red.svg)]()

## 📖 Sobre o Projeto
Este projeto demonstra como integrar **Amazon S3** e **AWS Lambda** utilizando o **LocalStack** no **Docker**, permitindo simular localmente a movimentação de arquivos em buckets S3 e o processamento desses arquivos por funções Lambda.  

👉 O fluxo é simples:
1. Arquivos são enviados para o **bucket de entrada**.
2. O **Lambda** é disparado (manual ou automaticamente via evento do S3).
3. O arquivo é processado e salvo no **bucket de saída**.
---

## 🏗️ Arquitetura
[S3 Bucket - meu-input]  →  [Lambda Function (Processamento)]  →  [S3 Bucket - meu-output]
---

## 🔧 Pré-requisitos
- [Docker](https://www.docker.com/) e **docker-compose**
- [AWS CLI](https://aws.amazon.com/cli/)
- [LocalStack](https://github.com/localstack/localstack)
- [Python](https://www.python.org/downloads/) 
---

## ⚙️ Subindo o LocalStack
`docker-compose.yml`:

```yaml
services:
  localstack:
    container_name: localstack
    image: localstack/localstack:latest
    ports:
      - "4566:4566"
      - "4510-4559:4510-4559"
    environment:
      - SERVICES=s3,lambda
      - DEBUG=1
      - DATA_DIR=/tmp/localstack/data
      - LAMBDA_EXECUTOR=docker
      - AWS_ACCESS_KEY_ID=test
      - AWS_SECRET_ACCESS_KEY=test
      - AWS_DEFAULT_REGION=us-east-1
    volumes:
      - "./localstack:/var/lib/localstack"
      - "/var/run/docker.sock:/var/run/docker.sock"
```
Subir o container:
```bash
docker-compose up -d
```
---

## 📦 Preparando os Pacotes
🛠️ Criar a Função Lambda:
```bash
awslocal lambda create-function \
  --function-name processa-arquivo-netflix \
  --runtime python3.10 \
  --role arn:aws:iam::000000000000:role/lambda-role \
  --handler lambda_function_netflix.lambda_handler \
  --zip-file fileb://function_netflix.zip
```
▶️ Invocando a Função Lambda:
```bash
aws lambda invoke \
  --function-name function-netflix \
  --payload '{"bucket_input":"meu-input","key_input":"netflix.parquet","bucket_output":"meu-output","key_output":"netflix-processado.parquet"}' \
  response.json \
  --endpoint-url=http://localhost:4566 \
  --profile localstack
```
🔍 Verificar saída:
```bash
awslocal s3 ls s3://meu-output/
```
---

## 📂 Buckets Utilizados

* Bucket de Entrada: meu-input
* Arquivo Original: netflix.parquet
* Bucket de Saída: meu-output
* Arquivo Processado: netflix-processado.parquet
---

## 👨‍💻 Sobre

👤 Autor: Thiago Vilarinho Lemes <br>
🏠 Home: https://thiagolemes.netlify.app/ \
🔗 LinkedIn: <a href="https://www.linkedin.com/in/thiago-v-lemes-b1232727" target="_blank">Thiago Lemes</a><br>
✉️ e-mail:contatothiagolemes@gmail.com | lemes_vilarinho@yahoo.com.br

