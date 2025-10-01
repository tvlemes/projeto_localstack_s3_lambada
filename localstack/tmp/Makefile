up:
	docker-compose up -d

down:
	docker-compose down

create-buckets:
	awslocal s3 mb s3://meu-input
	awslocal s3 mb s3://meu-output

deploy:
	zip -r function.zip lambda_function.py
	awslocal lambda create-function \
	  --function-name processa-arquivo \
	  --runtime python3.9 \
	  --handler lambda_function.lambda_handler \
	  --role arn:aws:iam::000000000000:role/lambda-role \
	  --zip-file fileb://function.zip || true

invoke:
	awslocal lambda invoke \
	  --function-name processa-arquivo \
	  --payload '{"bucket_input":"meu-input","key_input":"teste.txt","bucket_output":"meu-output","key_output":"teste-processado.txt"}' \
	  response.json
