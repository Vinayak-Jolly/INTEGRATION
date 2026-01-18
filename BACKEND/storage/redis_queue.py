"""Redis task queue for async operations."""
import json
import redis
from typing import Optional, Dict, Any
from BACKEND.plugin_api.config import config


class RedisQueue:
    """Redis-based task queue for agent operations."""
    
    def __init__(self, redis_url: Optional[str] = None):
        """Initialize Redis connection."""
        self.redis_url = redis_url or config.REDIS_URL
        self.client = redis.from_url(self.redis_url, decode_responses=True)
        self.queue_name = "outbound_machine:tasks"
    
    def enqueue(self, task_type: str, task_data: Dict[str, Any]) -> str:
        """
        Add a task to the queue.
        
        Args:
            task_type: Type of task (e.g., 'send_message', 'analyze_response')
            task_data: Task payload data
            
        Returns:
            Task ID
        """
        task = {
            "type": task_type,
            "data": task_data,
            "status": "pending"
        }
        task_json = json.dumps(task)
        
        # Push to queue and store task data
        task_id = f"task:{self.client.incr('task_id_counter')}"
        self.client.rpush(self.queue_name, task_id)
        self.client.set(task_id, task_json)
        
        return task_id
    
    def dequeue(self, timeout: int = 0) -> Optional[tuple[str, Dict[str, Any]]]:
        """
        Remove and return next task from queue.
        
        Args:
            timeout: Blocking timeout in seconds (0 = non-blocking)
            
        Returns:
            Tuple of (task_id, task_data) or None if queue is empty
        """
        if timeout > 0:
            result = self.client.blpop(self.queue_name, timeout=timeout)
        else:
            result = self.client.lpop(self.queue_name)
        
        if not result:
            return None
        
        # Handle blpop returning tuple vs lpop returning string
        task_id = result[1] if isinstance(result, tuple) else result
        
        task_json = self.client.get(task_id)
        if not task_json:
            return None
        
        task = json.loads(task_json)
        return task_id, task
    
    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task by ID."""
        task_json = self.client.get(task_id)
        if not task_json:
            return None
        return json.loads(task_json)
    
    def update_task_status(self, task_id: str, status: str, result: Optional[Any] = None):
        """Update task status."""
        task_json = self.client.get(task_id)
        if not task_json:
            return
        
        task = json.loads(task_json)
        task["status"] = status
        if result is not None:
            task["result"] = result
        
        self.client.set(task_id, json.dumps(task))
    
    def delete_task(self, task_id: str):
        """Delete a task."""
        self.client.delete(task_id)
    
    def queue_length(self) -> int:
        """Get current queue length."""
        return self.client.llen(self.queue_name)
    
    def publish_event(self, channel: str, event_data: Dict[str, Any]):
        """Publish event to Redis pub/sub channel."""
        self.client.publish(channel, json.dumps(event_data))
    
    def subscribe(self, channel: str):
        """Subscribe to a Redis pub/sub channel."""
        pubsub = self.client.pubsub()
        pubsub.subscribe(channel)
        return pubsub
    
    def set_agent_state(self, agent_id: str, state_data: Dict[str, Any], ttl: Optional[int] = None):
        """Store agent state in Redis (for quick access)."""
        key = f"agent_state:{agent_id}"
        self.client.set(key, json.dumps(state_data), ex=ttl)
    
    def get_agent_state(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get agent state from Redis."""
        key = f"agent_state:{agent_id}"
        state_json = self.client.get(key)
        if not state_json:
            return None
        return json.loads(state_json)
    
    def ping(self) -> bool:
        """Check Redis connection."""
        try:
            return self.client.ping()
        except redis.ConnectionError:
            return False


# Global Redis queue instance
redis_queue = RedisQueue()
