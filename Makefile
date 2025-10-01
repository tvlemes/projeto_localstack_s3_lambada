# Makefile para LocalStack + Terraform

# Subir o docker-compose.yml
up:
	docker compose up -d

# Parar o docker-compose.yml
stop:
	docker compose down

#Logs do docker-compose.yml
logs:
	docker compose logs -f localstack

# Inicializa as configurações do Terraform
init:
	cd terraform && terraform init -reconfigure

# Informa o detalhamento do que será criado na AWS 
plan:
	cd terraform && terraform plan

# Valida o código
validate:
	cd terraform && terraform validate

# Aplica a criação do bucket
apply:
	cd terraform && terraform apply -auto-approve

# Verifica a saída do S3
output:
	cd terraform && terraform output

# Apaga o bucket do S3
destroy:
	cd terraform && terraform destroy -auto-approve