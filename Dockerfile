# SoluTech Fast TTS Docker Image
# Base image: Python 3.11 slim for smaller size
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
# Note: .exe file is Windows-only, but we include it as requested
# The container will use Python source code for execution
COPY Solu_TTS.exe ./solu_tts.exe
COPY Solu_TTS.spec ./solu_tts.spec
COPY user_dict.json .
COPY config.json .
COPY sherpa_server.py .

# Copy models directory (required for TTS functionality)
COPY models/ ./models/

# Expose the default port
EXPOSE 8000

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run the server using Python (not .exe, as .exe is Windows-only)
CMD ["python", "sherpa_server.py"]

