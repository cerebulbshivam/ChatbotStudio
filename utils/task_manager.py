import asyncio
import threading
from typing import Dict, Optional
from datetime import datetime

class TaskManager:
    """Manages background tasks with cancellation support"""
    
    def __init__(self):
        self.tasks: Dict[str, dict] = {}
        self.lock = threading.Lock()
    
    def create_task(self, task_id: str, task_type: str) -> dict:
        """Create a new task entry"""
        with self.lock:
            task_info = {
                'id': task_id,
                'type': task_type,
                'status': 'running',
                'created_at': datetime.utcnow(),
                'cancelled': False,
                'cancel_event': threading.Event()
            }
            self.tasks[task_id] = task_info
            return task_info
    
    def cancel_task(self, task_id: str) -> bool:
        """Cancel a task by setting its cancel event"""
        with self.lock:
            if task_id in self.tasks:
                self.tasks[task_id]['cancelled'] = True
                self.tasks[task_id]['cancel_event'].set()
                self.tasks[task_id]['status'] = 'cancelled'
                return True
            return False
    
    def is_cancelled(self, task_id: str) -> bool:
        """Check if a task is cancelled"""
        with self.lock:
            return self.tasks.get(task_id, {}).get('cancelled', False)
    
    def complete_task(self, task_id: str):
        """Mark task as completed"""
        with self.lock:
            if task_id in self.tasks:
                self.tasks[task_id]['status'] = 'completed'
    
    def remove_task(self, task_id: str):
        """Remove task from tracking"""
        with self.lock:
            self.tasks.pop(task_id, None)
    
    def get_task(self, task_id: str) -> Optional[dict]:
        """Get task info"""
        with self.lock:
            return self.tasks.get(task_id)

# Global task manager instance
task_manager = TaskManager()