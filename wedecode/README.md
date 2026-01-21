#ENVS Locally#
1. Prerequisites - Install Anaconda or python==3.10.19

Create virtual environment and activate it -
conda create -p location\to\dir\name_of_env python=3.10
conda activate location\to\dir\name_of_env

now clone repo from github.
cd to file location and activate the env.
cd to root folder
download the requirements --- pip install -r requirements.txt 
                            




#DOCKER#
1. Prerequisites
Docker Desktop installed and running.
WSL 2 updated (run wsl --update in PowerShell).
Hardware Virtualization enabled in BIOS. (if not enabled)


Create a .env.example file in the root dir and add these parameters.
GEMINI_API_KEY="AIzaSyCgO1RTWVnGL3pzmzamDXnhnMDxP7igQzU"
DATABASE_URL=sqlite:///./data/startup.db (#Make changes according to your db)
API_HOST=0.0.0.0
API_PORT=8000


Make a .dockerignore file. (mention files which you want docker to ignore while imaging.)
__pycache__/
*.pyc
*.pyo
*.pyd
.env
.env.*
.venv/
venv/
startup_data.db
.git
.gitignore



Create Dockerfile at root dir and paste commands mentioned below. (These will run inside docker linux env)
# Base Python image
FROM python:3.10-slim
# Environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
# Install system dependencies (curl needed for healthcheck)
RUN apt-get update && apt-get install -y gcc curl && rm -rf /var/lib/apt/lists/*
# Create non-root user
RUN adduser --disabled-password --gecos "" appuser
# Set working directory
WORKDIR /app
# Copy requirements first (layer caching)
COPY requirements.txt .
# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt
# Copy full project
COPY . .
# Change ownership
RUN chown -R appuser:appuser /app
# Switch to non-root user
USER appuser
# Expose FastAPI port
EXPOSE 8000
# Health check
HEALTHCHECK CMD curl --fail http://localhost:8000/health || exit 1
# Start FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]







Create docker-compose file at root dir and paste this structure.
(make changes to the structure according to needs)

version: "3.9"
services:
  api:
    build: .
    container_name: startup-api
    ports:
      - "8000:8000"
    env_file:
      - .env
    volumes:
      - ./startup.db:/app/startup.db
      - ./startup_data.json:/app/startup_data.json
    networks:
      - startup-network
    restart: always
networks:
  startup-network:
    driver: bridge



COMMANDS TO RUN.
# Build the application image
docker-compose build

# Start services in the background
docker-compose up -d

# View real-time logs
docker-compose logs -f

# Stop and remove containers
docker-compose down

Once the container is running, you can access the service at:
Interactive Swagger UI: http://localhost:8000/docs
Health Status: http://localhost:8000/health


#Troubleshooting
OperationalError: unable to open database file: 
This usually happens if the container is running but the startup.db file was deleted on the host.
Solution -      Run docker-compose up --build --force-recreate to reset.





HOW TO RUN - 
Run python generate_data.py in your VS Code terminal.(This creates the startup.db file on your Windows folder.)
When you run docker-compose up -d, Docker sees that file and pick it up.