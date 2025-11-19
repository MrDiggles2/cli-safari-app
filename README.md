# Counter Service

A simple Flask REST API service that tracks counts per user, backed by PostgreSQL and deployed on AWS using CDK.

## Project Structure

```
.
├── app/                    # Flask application
│   ├── app.py             # Main application file
│   ├── requirements.txt   # Python dependencies
│   └── Dockerfile         # Docker image configuration
└── cdk/                   # AWS CDK infrastructure
    ├── app.py             # CDK app entry point
    ├── requirements.txt   # CDK dependencies
    └── stacks/
        └── counter_stack.py  # Infrastructure stack definition
```

## API Endpoints

### GET /count
Returns the current count for a user.

**Headers:**
- `X-User-Id` (required): User identifier

**Response:**
```json
{
  "user_id": "user123",
  "count": 5
}
```

### POST /count
Increments and returns the count for a user.

**Headers:**
- `X-User-Id` (required): User identifier

**Response:**
```json
{
  "user_id": "user123",
  "count": 6
}
```

### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```

## Local Development

### Prerequisites
- Python 3.11+
- PostgreSQL
- Docker (optional)

### Setup

1. Install dependencies:
```bash
cd app
pip install -r requirements.txt
```

2. Set up PostgreSQL database:
```bash
createdb counter_db
```

3. Configure environment variables:
```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=counter_db
export DB_USER=postgres
export DB_PASSWORD=your_password
```

4. Run the application:
```bash
python app.py
```

### Testing Locally

```bash
# Get count for user
curl -H "X-User-Id: user123" http://localhost:5000/count

# Increment count for user
curl -X POST -H "X-User-Id: user123" http://localhost:5000/count

# Health check
curl http://localhost:5000/health
```

## AWS Deployment

### Prerequisites
- AWS CLI configured
- AWS CDK CLI installed: `npm install -g aws-cdk`
- Docker running (for building container images)

### Deploy to AWS

1. Install CDK dependencies:
```bash
cd cdk
pip install -r requirements.txt
```

2. Bootstrap CDK (first time only):
```bash
cdk bootstrap
```

3. Deploy the stack:
```bash
cdk deploy
```

4. The deployment will output the Load Balancer DNS name. Use this to access your service:
```bash
# Get count
curl -H "X-User-Id: user123" http://<load-balancer-dns>/count

# Increment count
curl -X POST -H "X-User-Id: user123" http://<load-balancer-dns>/count
```

### Infrastructure Components

- **VPC**: Multi-AZ VPC with public and private subnets
- **RDS PostgreSQL**: Database instance in private subnet
- **ECS Fargate**: Container service running Flask app
- **Application Load Balancer**: Public-facing load balancer
- **Secrets Manager**: Secure storage for database credentials

## Cleanup

To remove all AWS resources:
```bash
cd cdk
cdk destroy
```

## Security Notes

- Database is in private subnet, not publicly accessible
- Database credentials are stored in AWS Secrets Manager
- For production use, consider:
  - Enabling Multi-AZ for RDS
  - Setting deletion protection
  - Implementing authentication for API endpoints
  - Using HTTPS with ACM certificates
  - Implementing rate limiting
