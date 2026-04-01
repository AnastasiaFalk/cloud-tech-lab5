# Terraform AWS Lab 5

## Опис

Serverless-застосунок на AWS (Lambda, API Gateway, S3, Translate).
Отримує погодні дані, зберігає їх у S3 та повертає перекладений дайджест через API.

## Передумови

* Налаштований AWS CLI
* Terraform
* Python 3

## Використання

### Розгортання

```
cd envs/dev
terraform init
terraform apply -auto-approve
```

### Отримання API URL

```
terraform output -raw api_url
```

### Запит

```
curl "$API_URL/digest/latest?lang=uk"
```
