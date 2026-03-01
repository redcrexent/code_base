# Gunicorn configuration for ML applications
import os
import multiprocessing

# Server socket
bind = f"0.0.0.0:{os.getenv('PORT', '5000')}"
backlog = 2048

# CRITICAL: Use only 1 worker for ML applications to avoid memory issues
workers = 1  # Single worker to avoid memory duplication
worker_class = "sync"  # Simpler worker class for better stability
threads = 1  # Reduce thread count to minimize resource contention
timeout = 900  # Increased to 15 minutes for heavy ML operations
keepalive = 5

# Memory management
max_requests = 500  # Restart worker more frequently to manage memory
max_requests_jitter = 10

# Graceful timeout - give workers time to finish processing
graceful_timeout = 300
# Connection limits
worker_connections = 500
# Logging
loglevel = 'debug'  # More detailed logging for troubleshooting
accesslog = '-'
errorlog = '-'

# Process naming
proc_name = 'bimanic'

# Server mechanics
daemon = False
preload_app = False  # Don't preload to avoid memory issues
