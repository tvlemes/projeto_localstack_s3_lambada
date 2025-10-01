# =====================
# Variáveis
# =====================
FUNCTION_NAME=processa-arquivo-netflix
LAYER_NAME=pandas-layer
ZIP_FILE=function_netflix.zip
PY_FILE=lambda_function_netflix.py
ROLE=arn:aws:iam::000000000000:role/lambda-role
RUNTIME=python3.11
LAYER_ZIP=pandas_layer.zip
LAYER_ARN=arn:aws:lambda:us-east-1:000000000000:layer:$(LAYER_NAME):1

# =====================
# Funções básicas
# =====================
up:
	docker-compose up -d

down:
	docker-compose down

# =====================
# Lambda Function
# =====================
zip:
	zip -r $(ZIP_FILE) $(PY_FILE)

create-lambda: zip
	awslocal lambda create-function \
	  --function-name $(FUNCTION_NAME) \
	  --runtime $(RUNTIME) \
	  --handler $(PY_FILE:.py=.lambda_handler) \
	  --role $(ROLE) \
	  --zip-file fileb://$(ZIP_FILE) || true

update-lambda: zip
	awslocal lambda update-function-code \
	  --function-name $(FUNCTION_NAME) \
	  --zip-file fileb://$(ZIP_FILE)

delete-lambda:
	awslocal lambda delete-function \
	  --function-name $(FUNCTION_NAME) || true

# =====================
# Lambda Layer (pandas + pyarrow)
# =====================
build-layer:
	rm -rf python
	mkdir -p python
	pip install pandas fastparquet -t python/
	zip -r $(LAYER_ZIP) python

publish-layer: build-layer
	awslocal lambda publish-layer-version \
	  --layer-name $(LAYER_NAME) \
	  --zip-file fileb://$(LAYER_ZIP) \
	  --compatible-runtimes $(RUNTIME)

attach-layer:
	awslocal lambda update-function-configuration \
	  --function-name $(FUNCTION_NAME) \
	  --layers $(LAYER_ARN)

# =====================
# Fluxo completo
# =====================
deploy: create-lambda publish-layer attach-layer

