# Docker Guide for Food Ordering Project

This guide explains how to use Docker with the Food Ordering Flask application.

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) installed
- [Docker Compose](https://docs.docker.com/compose/install/) installed (included with Docker Desktop)

## Project Structure

```
monolithic architecture/
├── Dockerfile              # Production Docker image definition
├── docker-compose.yml      # Multi-container orchestration
├── .dockerignore           # Files to exclude from Docker context
├── .env                    # Environment variables (development)
├── .env.example            # Environment variables template
├── requirements.txt        # Python dependencies
├── mono-app.py             # Main Flask application
├── food_ordering.db        # SQLite database (auto-initialized)
├── templates/              # HTML templates
└── static/                 # Static assets
```

## Quick Start

### Development Mode (with hot reload)

```bash
# Start development server with live reload
docker-compose up app

# Or run in background
docker-compose up -d app

# View logs
docker-compose logs -f app

# Stop
docker-compose down
```

Access the app at: **http://localhost:5000**

### Production Mode

```bash
# Build production image
docker build -t food-ordering-app .

# Run production container
docker run -d -p 5000:5000 --name food-ordering \
  --env-file .env \
  food-ordering-app

# Or with docker-compose
docker-compose up -d app-prod
```

Access the app at: **http://localhost:5000**

## Dockerfile Explained

```dockerfile
# Use Python 3.11 slim image (smaller than full image)
FROM python:3.11-slim

# Environment variables for Python optimization
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_ENV=production

# Set working directory
WORKDIR /app

# Install system dependencies (gcc for building wheels, curl for health checks)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (better caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install gunicorn (production WSGI server)
RUN pip install --no-cache-dir gunicorn

# Copy application code
COPY . .

# Initialize database (creates tables and seed data)
RUN python -c "import importlib.util; spec = importlib.util.spec_from_file_location('mono_app', 'mono-app.py'); module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module); module.init_db()"

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash app && \
    chown -R app:app /app
USER app

# Expose port
EXPOSE 5000

# Health check for container orchestration
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/ || exit 1

# Run with gunicorn (4 worker processes)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "mono-app:app"]
```

### Key Dockerfile Features

| Feature | Purpose |
|---------|---------|
| `python:3.11-slim` | Small base image (~120MB vs ~900MB full) |
| Multi-stage caching | `requirements.txt` copied before code for faster rebuilds |
| Non-root user | Security best practice |
| Health check | Enables container orchestration monitoring |
| Gunicorn | Production WSGI server with 4 workers |
| Database init at build | Pre-seeds database during image build |

## docker-compose.yml Explained

```yaml
services:
  # Development service with hot reload
  app:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=development
      - FLASK_DEBUG=1
      - SECRET_KEY=dev-secret-key-change-in-production
      - DATABASE=food_ordering.db
    volumes:
      - .:/app              # Live code reload
      - /app/__pycache__    # Exclude Python cache
    command: python mono-app.py  # Flask dev server

  # Production service
  app-prod:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - SECRET_KEY=${SECRET_KEY}  # From .env file
      - DATABASE=food_ordering.db
    volumes:
      - ./food_ordering.db:/app/food_ordering.db  # Persist database
    command: gunicorn --bind 0.0.0.0:5000 --workers 4 mono-app:app
```

### Services

| Service | Use Case | Features |
|---------|----------|----------|
| `app` | Development | Hot reload, debug mode, Flask dev server |
| `app-prod` | Production | Gunicorn, 4 workers, persisted database |

## Environment Variables

### Development (.env)
```env
SECRET_KEY=dev-secret-key-change-in-production
FLASK_ENV=development
FLASK_DEBUG=1
DATABASE=food_ordering.db
```

### Production
Create a `.env.prod` file:
```env
SECRET_KEY=your-super-secure-random-key-here
FLASK_ENV=production
FLASK_DEBUG=0
DATABASE=food_ordering.db
```

Run with:
```bash
docker run -d -p 5000:5000 --env-file .env.prod food-ordering-app
```

## Common Commands

### Building
```bash
# Build image
docker build -t food-ordering-app .

# Build with no cache
docker build --no-cache -t food-ordering-app .

# Build specific service
docker-compose build app
```

### Running
```bash
# Development (foreground)
docker-compose up app

# Development (background)
docker-compose up -d app

# Production
docker-compose up -d app-prod

# Run one-off command
docker-compose run --rm app python -m pytest tests/
```

### Managing Containers
```bash
# List containers
docker-compose ps

# View logs
docker-compose logs -f app

# Stop containers
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Restart
docker-compose restart app
```

### Debugging
```bash
# Shell into running container
docker-compose exec app bash

# Shell into new container (for debugging)
docker run -it --rm --entrypoint bash food-ordering-app

# View container resource usage
docker stats food-ordering-app

# Inspect container
docker inspect food-ordering-app
```

### Database Management
```bash
# Backup database
docker cp food-ordering-app:/app/food_ordering.db ./backup.db

# Restore database
docker cp ./backup.db food-ordering-app:/app/food_ordering.db

# Reset database (development)
docker-compose down -v && docker-compose up -d app
```

## Production Deployment Tips

### 1. Use a Reverse Proxy (Nginx)
```yaml
# Add to docker-compose.yml
nginx:
  image: nginx:alpine
  ports:
    - "80:80"
    - "443:443"
  volumes:
    - ./nginx.conf:/etc/nginx/nginx.conf:ro
  depends_on:
    - app-prod
```

### 2. Use Docker Secrets for Sensitive Data
```yaml
secrets:
  secret_key:
    file: ./secrets/secret_key.txt

services:
  app-prod:
    secrets:
      - secret_key
    environment:
      - SECRET_KEY_FILE=/run/secrets/secret_key
```

### 3. Health Checks for Orchestration
The Dockerfile includes a health check. For Kubernetes/Docker Swarm:
```yaml
deploy:
  resources:
    limits:
      memory: 512M
    reservations:
      memory: 256M
  restart_policy:
    condition: on-failure
    delay: 5s
    max_attempts: 3
```

### 4. Multi-stage Build (Smaller Image)
```dockerfile
# Build stage
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user -r requirements.txt

# Runtime stage
FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY . .
ENV PATH=/root/.local/bin:$PATH
```

## CI/CD Integration

### GitHub Actions Example
```yaml
# .github/workflows/docker.yml
name: Docker Build and Push

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Build Docker image
        run: docker build -t food-ordering-app .
      
      - name: Run tests
        run: docker run --rm food-ordering-app python -m pytest tests/
      
      - name: Push to registry
        if: github.event_name == 'push'
        run: |
          echo "${{ secrets.DOCKER_PASSWORD }}" | docker login -u "${{ secrets.DOCKER_USERNAME }}" --password-stdin
          docker tag food-ordering-app ${{ secrets.DOCKER_USERNAME }}/food-ordering-app:${{ github.sha }}
          docker push ${{ secrets.DOCKER_USERNAME }}/food-ordering-app:${{ github.sha }}
```

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 5000
lsof -i :5000
# Kill it
kill -9 <PID>
```

### Database Not Initialized
```bash
# Rebuild with database init
docker build --no-cache -t food-ordering-app .
```

### Permission Denied (Database)
```bash
# Fix permissions
docker-compose exec app chown -R app:app /app/food_ordering.db
```

### Module Not Found Errors
```bash
# Rebuild to sync code changes
docker-compose build app
docker-compose up -d app
```

### Container Exits Immediately
```bash
# Check logs
docker-compose logs app
# Common cause: missing environment variables or import errors
```

## Useful Docker Aliases

Add to your `~/.bashrc` or `~/.zshrc`:
```bash
alias dcu='docker-compose up -d'
alias dcd='docker-compose down'
alias dcl='docker-compose logs -f'
alias dcb='docker-compose build'
alias dce='docker-compose exec'
alias dcps='docker-compose ps'
alias dprune='docker system prune -af --volumes'
```

## Summary

| Command | Description |
|---------|-------------|
| `docker-compose up app` | Start dev server with hot reload |
| `docker-compose up -d app-prod` | Start production server |
| `docker build -t food-ordering-app .` | Build production image |
| `docker-compose logs -f app` | View live logs |
| `docker-compose down` | Stop and remove containers |
| `docker-compose exec app bash` | Shell into container |

For more details, see the [Docker documentation](https://docs.docker.com/) and [Docker Compose documentation](https://docs.docker.com/compose/).