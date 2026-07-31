# Use a lightweight stable official Python 3.12 image as our base operating system
FROM python:3.12-slim

# Set an isolated directory inside the container for our project files
WORKDIR /app

# Prevent Python from writing .pyc files to disk and ensure logs print immediately
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies needed to handle health checks and network loops
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Copy our dependencies list over and install them inside the container environment
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all local project code into the container's /app workspace
COPY . .
