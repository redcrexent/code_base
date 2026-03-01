import os
import time
import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TempFolderCleanup:
    def __init__(self, temp_dir='./temp', flask_session_dir='./flask_session'):
        self.temp_dir = temp_dir
        self.flask_session_dir = flask_session_dir
        self.session_expiry_minutes = 60

    def cleanup_temp_files(self):
        """Remove temp JSON files older than 60 minutes"""
        try:
            if not os.path.exists(self.temp_dir):
                logger.debug(f"Temp directory {self.temp_dir} does not exist")
                return
                
            max_age_seconds = self.session_expiry_minutes * 60
            current_time = time.time()
            cleaned_count = 0
            
            for filename in os.listdir(self.temp_dir):
                file_path = os.path.join(self.temp_dir, filename)
                
                # Skip directories and non-JSON files
                if not os.path.isfile(file_path) or not filename.endswith('.json'):
                    continue
                    
                try:
                    # Check file age based on last modified time
                    file_age = current_time - os.path.getmtime(file_path)
                    
                    if file_age > max_age_seconds:
                        os.remove(file_path)
                        logger.info(f"Removed expired temp file: {filename}")
                        cleaned_count += 1
                        
                except Exception as e:
                    logger.error(f"Failed to process temp file {filename}: {e}")
            
            if cleaned_count > 0:
                logger.info(f"Temp file cleanup completed: {cleaned_count} files removed")
            else:
                logger.debug("No expired temp files to clean up")
                    
        except Exception as e:
            logger.error(f"Error during temp file cleanup: {e}")

    def cleanup_flask_session_files(self):
        """Remove expired Flask session files from filesystem"""
        try:
            if not os.path.exists(self.flask_session_dir):
                logger.debug(f"Flask session directory {self.flask_session_dir} does not exist")
                return
                
            max_age_seconds = self.session_expiry_minutes * 60
            current_time = time.time()
            cleaned_count = 0
            
            for filename in os.listdir(self.flask_session_dir):
                file_path = os.path.join(self.flask_session_dir, filename)
                
                # Skip directories
                if not os.path.isfile(file_path):
                    continue
                    
                try:
                    # Check file age based on last modified time
                    file_age = current_time - os.path.getmtime(file_path)
                    
                    if file_age > max_age_seconds:
                        os.remove(file_path)
                        logger.info(f"Removed expired Flask session file: {filename}")
                        cleaned_count += 1
                        
                except Exception as e:
                    logger.error(f"Failed to process Flask session file {filename}: {e}")
            
            if cleaned_count > 0:
                logger.info(f"Flask session cleanup completed: {cleaned_count} session files removed")
            else:
                logger.debug("No expired Flask session files to clean up")
                    
        except Exception as e:
            logger.error(f"Error during Flask session file cleanup: {e}")

def run_cleanup_job(temp_dir='./temp', flask_session_dir='./flask_session'):
    """Function to run temp and Flask session cleanup"""
    cleanup_service = TempFolderCleanup(temp_dir=temp_dir, flask_session_dir=flask_session_dir)
    cleanup_service.cleanup_temp_files()
    cleanup_service.cleanup_flask_session_files()

def start_cleanup_scheduler(app=None, temp_dir='./temp', flask_session_dir='./flask_session'):
    """Initialize and start the cleanup scheduler"""
    scheduler = BackgroundScheduler(daemon=True)
    
    def scheduled_cleanup():
        if app:
            with app.app_context():
                run_cleanup_job(temp_dir, flask_session_dir)
        else:
            run_cleanup_job(temp_dir, flask_session_dir)
    
    # Schedule cleanup job to run every 5 minutes
    scheduler.add_job(
        func=scheduled_cleanup,
        trigger='interval',
        minutes=5,
        id='cleanup_job'
    )
    
    scheduler.start()
    logger.info("Cleanup scheduler started - running every 5 minutes")
    
    return scheduler
