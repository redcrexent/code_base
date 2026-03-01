FROM python:3.9-slim-buster

WORKDIR /app

# Upgrade pip
RUN python3 -m pip install --upgrade pip

# Copy requirements first (for better caching)
COPY requirements.txt requirements.txt

# Install dependencies
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy application code (now filtered by .dockerignore)
COPY . .

# Set TensorFlow environment variables to limit memory usage
ENV TF_CPP_MIN_LOG_LEVEL=2
ENV CUDA_VISIBLE_DEVICES=-1
ENV TF_FORCE_GPU_ALLOW_GROWTH=true
ENV TF_MEMORY_ALLOCATION=0.7

# Expose port
EXPOSE 5000

# Run the application with Gunicorn for production
CMD ["gunicorn", "--config", "gunicorn_config.py", "app:app"]
