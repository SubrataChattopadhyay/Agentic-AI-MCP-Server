# Docker Deployment Guide

This guide covers building, testing, and deploying the IBM Content Services MCP Server using Docker.

## Prerequisites

- Docker 20.10 or later
- Docker Compose 2.0 or later
- Access to FileNet Content Platform Engine with GraphQL API
- Network access to your FileNet server from the deployment environment

## Quick Start - Local Testing

### 1. Configure Environment Variables

```bash
cd ibm-content-services-mcp-server-main
cp .env.example .env
# Edit .env with your FileNet connection details
```

### 2. Build Docker Image

```bash
# Build the image
docker build -t cs-mcp-server:latest .

# Verify the build
docker images | grep cs-mcp-server
```

### 3. Test Single Server Locally

```bash
# Test Core MCP Server
docker run --rm \
  --env-file .env \
  cs-mcp-server:latest \
  core-cs-mcp-server

# Test AI Document Insight Server
docker run --rm \
  --env-file .env \
  cs-mcp-server:latest \
  ai-document-insight-cs-mcp-server

# Test Legal Hold Server
docker run --rm \
  --env-file .env \
  cs-mcp-server:latest \
  legal-hold-cs-mcp-server

# Test Property Extraction Server
docker run --rm \
  --env-file .env \
  cs-mcp-server:latest \
  property-extraction-and-classification-cs-mcp-server

# Test Vector Search Server
docker run --rm \
  --env-file .env \
  cs-mcp-server:latest \
  vector-search-cs-mcp-server
```

### 4. Run All Servers with Docker Compose

```bash
# Start all servers
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop all servers
docker-compose down
```

## Production Deployment

### Option 1: Deploy to OpenShift

#### 1. Build and Push Image to Registry

```bash
# Tag for your registry
docker tag cs-mcp-server:latest your-registry.com/cs-mcp-server:1.0.4

# Push to registry
docker push your-registry.com/cs-mcp-server:1.0.4
```

#### 2. Create OpenShift Resources

Create `openshift-deployment.yaml`:

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: mcp-servers
---
apiVersion: v1
kind: Secret
metadata:
  name: filenet-credentials
  namespace: mcp-servers
type: Opaque
stringData:
  SERVER_URL: "https://your-graphql-server/content-services-graphql/graphql"
  USERNAME: "your_username"
  PASSWORD: "your_password"
  OBJECT_STORE: "your_object_store"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: core-mcp-server
  namespace: mcp-servers
spec:
  replicas: 2
  selector:
    matchLabels:
      app: core-mcp-server
  template:
    metadata:
      labels:
        app: core-mcp-server
    spec:
      containers:
      - name: core-mcp-server
        image: your-registry.com/cs-mcp-server:1.0.4
        command: ["core-cs-mcp-server"]
        envFrom:
        - secretRef:
            name: filenet-credentials
        env:
        - name: LOG_LEVEL
          value: "INFO"
        - name: SSL_ENABLED
          value: "true"
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          exec:
            command:
            - python
            - -c
            - "import sys; sys.exit(0)"
          initialDelaySeconds: 30
          periodSeconds: 30
        readinessProbe:
          exec:
            command:
            - python
            - -c
            - "import sys; sys.exit(0)"
          initialDelaySeconds: 10
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: core-mcp-server
  namespace: mcp-servers
spec:
  selector:
    app: core-mcp-server
  ports:
  - port: 8080
    targetPort: 8080
  type: ClusterIP
```

#### 3. Deploy to OpenShift

```bash
# Login to OpenShift
oc login --token=<your-token> --server=<your-server>

# Apply configuration
oc apply -f openshift-deployment.yaml

# Check deployment status
oc get pods -n mcp-servers
oc logs -f deployment/core-mcp-server -n mcp-servers
```

### Option 2: Deploy to IBM Cloud (Cirrus)

#### 1. Build and Push to IBM Cloud Container Registry

```bash
# Login to IBM Cloud
ibmcloud login --sso

# Target your region and resource group
ibmcloud target -r us-south -g your-resource-group

# Login to container registry
ibmcloud cr login

# Create namespace (if not exists)
ibmcloud cr namespace-add mcp-servers

# Tag and push image
docker tag cs-mcp-server:latest us.icr.io/mcp-servers/cs-mcp-server:1.0.4
docker push us.icr.io/mcp-servers/cs-mcp-server:1.0.4
```

#### 2. Deploy to IBM Cloud Kubernetes Service

```bash
# Get cluster config
ibmcloud ks cluster config --cluster your-cluster-name

# Create secret for credentials
kubectl create secret generic filenet-credentials \
  --from-literal=SERVER_URL='https://your-graphql-server/content-services-graphql/graphql' \
  --from-literal=USERNAME='your_username' \
  --from-literal=PASSWORD='your_password' \
  --from-literal=OBJECT_STORE='your_object_store' \
  -n mcp-servers

# Apply deployment (use same YAML as OpenShift, update image path)
kubectl apply -f openshift-deployment.yaml
```

## Testing Deployed Servers

### 1. Test Connection

```bash
# For OpenShift
oc exec -it deployment/core-mcp-server -n mcp-servers -- python -c "
from cs_mcp_server.client import GraphQLClient
import os
client = GraphQLClient(
    url=os.environ['SERVER_URL'],
    username=os.environ['USERNAME'],
    password=os.environ['PASSWORD'],
    object_store=os.environ['OBJECT_STORE']
)
print('Connection successful!')
"

# For Kubernetes
kubectl exec -it deployment/core-mcp-server -n mcp-servers -- python -c "
from cs_mcp_server.client import GraphQLClient
import os
client = GraphQLClient(
    url=os.environ['SERVER_URL'],
    username=os.environ['USERNAME'],
    password=os.environ['PASSWORD'],
    object_store=os.environ['OBJECT_STORE']
)
print('Connection successful!')
"
```

### 2. Monitor Logs

```bash
# OpenShift
oc logs -f deployment/core-mcp-server -n mcp-servers

# Kubernetes
kubectl logs -f deployment/core-mcp-server -n mcp-servers
```

### 3. Check Health

```bash
# OpenShift
oc get pods -n mcp-servers
oc describe pod <pod-name> -n mcp-servers

# Kubernetes
kubectl get pods -n mcp-servers
kubectl describe pod <pod-name> -n mcp-servers
```

## Scaling

### Scale Replicas

```bash
# OpenShift
oc scale deployment/core-mcp-server --replicas=3 -n mcp-servers

# Kubernetes
kubectl scale deployment/core-mcp-server --replicas=3 -n mcp-servers
```

## Troubleshooting

### Common Issues

1. **Connection Timeout**
   - Check network connectivity to FileNet server
   - Verify SSL_ENABLED setting matches your server configuration
   - Check firewall rules

2. **Authentication Failed**
   - Verify credentials in secret
   - Check if OAuth/Zen/IAM configuration is needed
   - Verify OBJECT_STORE name is correct

3. **Out of Memory**
   - Increase memory limits in deployment
   - Check POOL_CONNECTIONS and POOL_MAXSIZE settings

### Debug Mode

```bash
# Run with debug logging
docker run --rm \
  --env-file .env \
  -e LOG_LEVEL=DEBUG \
  cs-mcp-server:latest \
  core-cs-mcp-server
```

## Security Best Practices

1. **Use Secrets Management**
   - Never commit .env files
   - Use Kubernetes/OpenShift secrets
   - Consider using external secret managers (Vault, etc.)

2. **Enable SSL**
   - Always use SSL_ENABLED=true in production
   - Provide proper certificate paths if needed

3. **Network Policies**
   - Restrict network access to FileNet servers
   - Use network policies in Kubernetes/OpenShift

4. **Resource Limits**
   - Set appropriate CPU and memory limits
   - Monitor resource usage

## Monitoring

### Prometheus Metrics (Future Enhancement)

The servers currently log to stdout. For production monitoring:

1. Collect logs using Fluentd/Logstash
2. Send to centralized logging (ELK, Splunk)
3. Set up alerts for errors

### Health Checks

Current health checks are basic Python execution tests. Consider implementing:
- GraphQL connection health endpoint
- Token refresh status
- Cache status

## Backup and Recovery

### Configuration Backup

```bash
# Backup secrets
oc get secret filenet-credentials -n mcp-servers -o yaml > filenet-credentials-backup.yaml

# Backup deployments
oc get deployment -n mcp-servers -o yaml > deployments-backup.yaml
```

### Disaster Recovery

1. Store Docker images in multiple registries
2. Keep deployment configurations in version control
3. Document environment-specific configurations
4. Test recovery procedures regularly

## Updates and Rollbacks

### Update to New Version

```bash
# Build new version
docker build -t cs-mcp-server:1.0.5 .
docker tag cs-mcp-server:1.0.5 your-registry.com/cs-mcp-server:1.0.5
docker push your-registry.com/cs-mcp-server:1.0.5

# Update deployment
oc set image deployment/core-mcp-server \
  core-mcp-server=your-registry.com/cs-mcp-server:1.0.5 \
  -n mcp-servers

# Monitor rollout
oc rollout status deployment/core-mcp-server -n mcp-servers
```

### Rollback

```bash
# Rollback to previous version
oc rollout undo deployment/core-mcp-server -n mcp-servers

# Check rollout history
oc rollout history deployment/core-mcp-server -n mcp-servers
```

## Support

For issues and questions:
- Check logs first: `docker-compose logs` or `oc logs`
- Review README.md for configuration details
- Check GitHub issues: https://github.com/ibm-ecm/ibm-content-services-mcp-server