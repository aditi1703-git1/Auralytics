"""
Logging Utilities
Centralized logging for Auralytics system with forensic audit trail
"""

import logging
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import sys


class AuralyticsLogger:
    """
    Custom logger for Auralytics with forensic audit trail capabilities
    """
    
    def __init__(self, name: str, log_file: Optional[str] = None, level: str = "INFO",case_id: Optional[str] = None):
        """
        Initialize AuralyticsLogger
        
        Args:
            name: Logger name
            log_file: Path to log file (optional)
            level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        self.case_id = case_id or name or "default_case"
        logger_name = name or self.case_id
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level.upper()))
        
        # Prevent duplicate handlers
        if self.logger.handlers:
            self.logger.handlers.clear()
        
        # Format
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # File handler
        if log_file is None:
            log_file = f"logs/{self.case_id}_log.txt"
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
        
        # Audit trail storage
        self.audit_trail = []
    
    def log_event(self, event_type: str, details: Dict[str, Any], level: str = "INFO"):
        """
        Log an event with structured data (auto handles NumPy and non-JSON types)
        """
        import numpy as np
        from datetime import datetime

        # Safe conversion of non-serializable objects
        def safe_convert(obj):
            if isinstance(obj, (np.integer,)):
                return int(obj)
            elif isinstance(obj, (np.floating,)):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, set):
                return list(obj)
            elif isinstance(obj, datetime):
                return obj.isoformat()
            else:
                return obj

    # Recursively convert everything to JSON-safe
        def make_json_safe(data):
            if isinstance(data, dict):
                return {k: make_json_safe(v) for k, v in data.items()}
            elif isinstance(data, list):
                return [make_json_safe(v) for v in data]
            else:
                return safe_convert(data)

        safe_details = make_json_safe(details)

        event = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "details": safe_details
        }

        self.audit_trail.append(event)

        log_message = f"[{event_type}] {json.dumps(safe_details)}"
        log_method = getattr(self.logger, level.lower())
        log_method(log_message)

    
    def get_audit_trail(self) -> list:
        """
        Get the complete audit trail
        
        Returns:
            List of audit events
        """
        return self.audit_trail
    
    def save_audit_trail(self, output_path: str):
        """
        Save audit trail to JSON file
        
        Args:
            output_path: Path to save audit trail
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(self.audit_trail, f, indent=2)
        
        self.logger.info(f"Audit trail saved to {output_path}")
    
    def info(self, message: str):
        """Log info message"""
        self.logger.info(message)
    
    def debug(self, message: str):
        """Log debug message"""
        self.logger.debug(message)
    
    def warning(self, message: str):
        """Log warning message"""
        self.logger.warning(message)
    
    def error(self, message: str):
        """Log error message"""
        self.logger.error(message)
    
    def critical(self, message: str):
        """Log critical message"""
        self.logger.critical(message)


def setup_logger(name: str, log_file: Optional[str] = None, level: str = "INFO") -> AuralyticsLogger:
    """
    Setup and return an AuralyticsLogger instance
    
    Args:
        name: Logger name
        log_file: Path to log file (optional)
        level: Logging level
        
    Returns:
        AuralyticsLogger instance
    """
    return AuralyticsLogger(name, log_file, level)

