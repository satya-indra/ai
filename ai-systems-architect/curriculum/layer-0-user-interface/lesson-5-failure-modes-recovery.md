# Lesson 5: Failure Modes & Recovery

> **Systems don't fail gracefully by accident**

## 🎯 Overview

The User Interface Layer has unique failure modes that directly impact user experience. Unlike backend failures that can be hidden behind retries, UI layer failures are immediately visible to users. Understanding these failure modes and designing proper recovery strategies is crucial for building robust AI systems.

---

## 🚨 Common UI Layer Failure Modes

### Failure Mode 1: Connection Loss

**Symptoms**:
- WebSocket disconnections
- Network timeouts
- API unreachable errors

**Impact**: Users see frozen interfaces, lost messages, confusing error states

```python
class ConnectionManager:
    def __init__(self):
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 5
        self.base_reconnect_delay = 1000  # 1 second
        self.connection_state = "disconnected"
    
    async def handle_connection_loss(self, websocket, user_id):
        self.connection_state = "disconnected"
        
        # Notify user of connection issue
        await self.notify_user_connection_lost(user_id)
        
        # Attempt reconnection with exponential backoff
        for attempt in range(self.max_reconnect_attempts):
            delay = self.base_reconnect_delay * (2 ** attempt)
            
            try:
                await asyncio.sleep(delay / 1000)
                
                # Attempt to reconnect
                new_websocket = await self.reconnect_websocket(user_id)
                
                if new_websocket:
                    # Restore connection
                    await self.restore_connection_state(new_websocket, user_id)
                    self.connection_state = "connected"
                    self.reconnect_attempts = 0
                    
                    await self.notify_user_reconnected(user_id)
                    return True
                    
            except Exception as e:
                self.reconnect_attempts += 1
                logger.error(f"Reconnection attempt {attempt + 1} failed: {e}")
        
        # All reconnection attempts failed
        await self.notify_user_permanent_disconnect(user_id)
        return False
    
    async def restore_connection_state(self, websocket, user_id):
        # Restore any lost messages
        lost_messages = await self.get_unsent_messages(user_id)
        
        for message in lost_messages:
            try:
                await websocket.send_text(message)
                await self.mark_message_sent(message.id)
            except Exception as e:
                logger.error(f"Failed to restore message {message.id}: {e}")
```

**Recovery Strategies**:
- **Exponential backoff reconnection**
- **Local message queuing**
- **Graceful degradation to HTTP polling**
- **User notification and manual retry options**

---

### Failure Mode 2: API Rate Limiting

**Symptoms**:
- HTTP 429 errors
- Request timeouts
- Throttled responses

**Impact**: Users experience slow responses, failed requests, confusing error messages

```python
class RateLimitHandler:
    def __init__(self):
        self.rate_limiter = RateLimiter()
        self.request_queue = asyncio.Queue()
        self.processing = False
    
    async def handle_rate_limit(self, user_id: str, request_data: dict):
        # Check current rate limit status
        limit_status = await self.rate_limiter.get_limit_status(user_id)
        
        if limit_status.remaining == 0:
            # Queue the request for later processing
            await self.request_queue.put({
                "user_id": user_id,
                "request_data": request_data,
                "timestamp": datetime.utcnow(),
                "retry_after": limit_status.reset_time
            })
            
            # Notify user of delay
            await self.notify_user_delayed(user_id, limit_status.reset_time)
            
            # Start queue processor if not running
            if not self.processing:
                asyncio.create_task(self.process_queued_requests())
            
            return {"status": "queued", "estimated_wait": limit_status.reset_time}
        
        # Process request normally
        return await self.process_request(request_data)
    
    async def process_queued_requests(self):
        self.processing = True
        
        while not self.request_queue.empty():
            try:
                # Get next request
                queued_request = await self.request_queue.get()
                
                # Check if rate limit has reset
                if datetime.utcnow() >= queued_request["retry_after"]:
                    result = await self.process_request(queued_request["request_data"])
                    await self.notify_user_completed(
                        queued_request["user_id"], 
                        result
                    )
                else:
                    # Still rate limited, put back in queue
                    await self.request_queue.put(queued_request)
                    await asyncio.sleep(1)  # Wait before retrying
                    
            except Exception as e:
                logger.error(f"Error processing queued request: {e}")
        
        self.processing = False
    
    async def adaptive_rate_limiting(self, user_id: str, request_complexity: float):
        # Adjust rate limits based on request complexity
        base_limit = await self.get_user_base_limit(user_id)
        
        if request_complexity > 0.8:  # High complexity
            adjusted_limit = int(base_limit * 0.5)  # Reduce by 50%
        elif request_complexity > 0.5:  # Medium complexity
            adjusted_limit = int(base_limit * 0.8)  # Reduce by 20%
        else:  # Low complexity
            adjusted_limit = base_limit
        
        await self.rate_limiter.set_user_limit(user_id, adjusted_limit)
```

**Recovery Strategies**:
- **Request queuing with FIFO processing**
- **Adaptive rate limiting based on request complexity**
- **User notification of delays**
- **Priority queuing for premium users**

---

### Failure Mode 3: Authentication Failures

**Symptoms**:
- 401 Unauthorized errors
- Token expiration
- Session timeouts
- Permission denied errors

**Impact**: Users get logged out, lose work, face repeated login prompts

```python
class AuthenticationManager:
    def __init__(self):
        self.token_refresh_queue = asyncio.Queue()
        self.session_store = SessionStore()
    
    async def handle_auth_failure(self, request: Request, error: AuthError):
        user_id = getattr(request.state, "user_id", None)
        
        if error.error_type == "token_expired":
            # Attempt silent token refresh
            refresh_result = await self.silent_token_refresh(user_id)
            
            if refresh_result.success:
                # Retry original request with new token
                return await self.retry_request_with_new_token(request, refresh_result.token)
            else:
                # Force user to re-authenticate
                return await self.force_reauthentication(user_id, "session_expired")
        
        elif error.error_type == "permission_denied":
            # User lacks required permissions
            await self.notify_user_permission_error(user_id, error.required_permission)
            return {"error": "insufficient_permissions", "required": error.required_permission}
        
        elif error.error_type == "account_locked":
            # Security issue - account locked
            await self.handle_security_lockout(user_id, error.reason)
            return {"error": "account_locked", "reason": error.reason}
        
        else:
            # Unknown auth error
            await self.log_security_event(user_id, "unknown_auth_error", str(error))
            return {"error": "authentication_failed"}
    
    async def silent_token_refresh(self, user_id: str) -> RefreshResult:
        try:
            # Get refresh token from secure storage
            refresh_token = await self.session_store.get_refresh_token(user_id)
            
            if not refresh_token:
                return RefreshResult(success=False, error="no_refresh_token")
            
            # Attempt token refresh
            new_tokens = await self.oauth_client.refresh_token(refresh_token)
            
            # Store new tokens
            await self.session_store.update_tokens(user_id, new_tokens)
            
            return RefreshResult(success=True, token=new_tokens.access_token)
            
        except Exception as e:
            logger.error(f"Token refresh failed for user {user_id}: {e}")
            return RefreshResult(success=False, error=str(e))
    
    async def graceful_session_migration(self, old_session_id: str, new_session_id: str):
        # Migrate user data from old session to new session
        old_data = await self.session_store.get_session_data(old_session_id)
        
        if old_data:
            # Preserve important session data
            preserved_data = {
                "conversation_history": old_data.get("conversation_history", []),
                "user_preferences": old_data.get("user_preferences", {}),
                "temporary_files": old_data.get("temporary_files", [])
            }
            
            # Store in new session
            await self.session_store.set_session_data(new_session_id, preserved_data)
            
            # Clean up old session
            await self.session_store.delete_session(old_session_id)
```

**Recovery Strategies**:
- **Silent token refresh**
- **Graceful session migration**
- **Progressive authentication (step-up auth)**
- **Security event logging and monitoring**

---

### Failure Mode 4: UI State Corruption

**Symptoms**:
- Frozen interface
- Inconsistent UI state
- Lost user input
- Broken navigation

**Impact**: Users lose work, cannot continue, frustrated experience

```python
class UIStateManager:
    def __init__(self):
        self.state_snapshots = {}
        self.max_snapshots = 10
        self.auto_save_interval = 30  # seconds
    
    async def create_state_snapshot(self, user_id: str, ui_state: dict):
        timestamp = datetime.utcnow().timestamp()
        
        snapshot = {
            "timestamp": timestamp,
            "state": ui_state,
            "user_input": ui_state.get("user_input", ""),
            "conversation_context": ui_state.get("conversation_context", {})
        }
        
        if user_id not in self.state_snapshots:
            self.state_snapshots[user_id] = []
        
        self.state_snapshots[user_id].append(snapshot)
        
        # Keep only recent snapshots
        if len(self.state_snapshots[user_id]) > self.max_snapshots:
            self.state_snapshots[user_id].pop(0)
    
    async def restore_from_snapshot(self, user_id: str, snapshot_index: int = -1):
        if user_id not in self.state_snapshots:
            return None
        
        snapshots = self.state_snapshots[user_id]
        
        if not snapshots or abs(snapshot_index) > len(snapshots):
            return None
        
        snapshot = snapshots[snapshot_index]
        return snapshot["state"]
    
    async def detect_state_corruption(self, current_state: dict) -> bool:
        # Check for common corruption indicators
        corruption_indicators = [
            not current_state.get("conversation_id"),  # Missing conversation ID
            len(current_state.get("messages", [])) > 1000,  # Too many messages
            current_state.get("user_input", "") == "",  # Empty user input
            not current_state.get("session_valid", True)  # Invalid session
        ]
        
        return any(corruption_indicators)
    
    async def auto_recover_state(self, user_id: str, corrupted_state: dict):
        # Try to recover automatically
        recovery_strategies = [
            self.restore_from_last_snapshot,
            self.rebuild_state_from_server,
            self.reset_to_safe_state
        ]
        
        for strategy in recovery_strategies:
            try:
                recovered_state = await strategy(user_id, corrupted_state)
                if recovered_state and await self.validate_state(recovered_state):
                    await self.notify_user_state_recovered(user_id)
                    return recovered_state
            except Exception as e:
                logger.error(f"Recovery strategy failed: {e}")
                continue
        
        # All recovery strategies failed
        await self.notify_user_state_recovery_failed(user_id)
        return None
    
    async def validate_state(self, state: dict) -> bool:
        required_fields = ["conversation_id", "session_valid", "messages"]
        return all(field in state for field in required_fields)
```

**Recovery Strategies**:
- **Periodic state snapshots**
- **Automatic state validation**
- **Multiple recovery strategies**
- **User notification of recovery actions**

---

### Failure Mode 5: Memory/Resource Exhaustion

**Symptoms**:
- Slow interface response
- Crashed browser tabs
- Out of memory errors
- Degraded performance

**Impact**: System becomes unusable, users lose work, poor performance

```python
class ResourceManager:
    def __init__(self):
        self.memory_threshold = 0.8  # 80% memory usage
        self.cleanup_strategies = [
            self.clear_old_conversations,
            self.compress_message_history,
            self.clear_temporary_files,
            self.reset_ui_components
        ]
    
    async def monitor_resource_usage(self, user_id: str):
        while True:
            try:
                # Check memory usage
                memory_usage = await self.get_memory_usage(user_id)
                
                if memory_usage > self.memory_threshold:
                    await self.trigger_cleanup(user_id, memory_usage)
                
                # Check other resources
                await self.check_other_resources(user_id)
                
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error(f"Resource monitoring error: {e}")
                await asyncio.sleep(60)  # Wait longer on error
    
    async def trigger_cleanup(self, user_id: str, current_usage: float):
        logger.warning(f"High memory usage for user {user_id}: {current_usage:.2%}")
        
        for strategy in self.cleanup_strategies:
            try:
                cleanup_result = await strategy(user_id)
                
                if cleanup_result.memory_freed > 0:
                    new_usage = await self.get_memory_usage(user_id)
                    logger.info(f"Cleanup reduced usage to {new_usage:.2%}")
                    
                    if new_usage < self.memory_threshold:
                        break  # Memory usage is now acceptable
                        
            except Exception as e:
                logger.error(f"Cleanup strategy failed: {e}")
        
        # Notify user if cleanup was significant
        if current_usage - await self.get_memory_usage(user_id) > 0.1:
            await self.notify_user_cleanup_performed(user_id)
    
    async def adaptive_quality_management(self, user_id: str, system_load: float):
        # Adjust UI quality based on system resources
        if system_load > 0.9:
            # High load - reduce quality
            await self.set_ui_mode(user_id, "low_quality")
            await self.disable_animations(user_id)
            await self.reduce_update_frequency(user_id)
        elif system_load > 0.7:
            # Medium load - moderate quality
            await self.set_ui_mode(user_id, "medium_quality")
            await self.reduce_update_frequency(user_id)
        else:
            # Low load - full quality
            await self.set_ui_mode(user_id, "high_quality")
            await self.enable_animations(user_id)
            await self.set_normal_update_frequency(user_id)
```

**Recovery Strategies**:
- **Proactive resource monitoring**
- **Automatic cleanup procedures**
- **Adaptive quality management**
- **Graceful degradation modes**

---

## 🔧 Comprehensive Error Handling Framework

### Error Classification System
```python
from enum import Enum
from dataclasses import dataclass

class ErrorSeverity(Enum):
    LOW = "low"          # User can continue
    MEDIUM = "medium"    # Feature affected
    HIGH = "high"        # Major functionality lost
    CRITICAL = "critical" # System unusable

class ErrorCategory(Enum):
    NETWORK = "network"
    AUTHENTICATION = "authentication"
    RATE_LIMIT = "rate_limit"
    UI_STATE = "ui_state"
    RESOURCE = "resource"
    UNKNOWN = "unknown"

@dataclass
class ErrorEvent:
    error_id: str
    category: ErrorCategory
    severity: ErrorSeverity
    message: str
    user_id: str
    timestamp: datetime
    context: dict
    recovery_attempted: bool = False
    recovery_successful: bool = False

class ErrorHandler:
    def __init__(self):
        self.error_handlers = {
            ErrorCategory.NETWORK: self.handle_network_error,
            ErrorCategory.AUTHENTICATION: self.handle_auth_error,
            ErrorCategory.RATE_LIMIT: self.handle_rate_limit_error,
            ErrorCategory.UI_STATE: self.handle_ui_state_error,
            ErrorCategory.RESOURCE: self.handle_resource_error,
            ErrorCategory.UNKNOWN: self.handle_unknown_error
        }
    
    async def handle_error(self, error: ErrorEvent) -> ErrorEvent:
        # Log the error
        await self.log_error(error)
        
        # Get appropriate handler
        handler = self.error_handlers.get(error.category, self.handle_unknown_error)
        
        try:
            # Attempt recovery
            error.recovery_attempted = True
            recovery_result = await handler(error)
            error.recovery_successful = recovery_result.success
            
            # Notify user if needed
            if recovery_result.user_notification:
                await self.notify_user(error.user_id, recovery_result.message)
            
            return error
            
        except Exception as e:
            logger.error(f"Error handler failed: {e}")
            error.recovery_successful = False
            return error
    
    async def handle_network_error(self, error: ErrorEvent) -> RecoveryResult:
        if "connection_lost" in error.context:
            # Attempt reconnection
            reconnected = await self.attempt_reconnection(error.user_id)
            return RecoveryResult(
                success=reconnected,
                message="Reconnecting..." if not reconnected else "Reconnected",
                user_notification=not reconnected
            )
        
        elif "timeout" in error.context:
            # Retry with exponential backoff
            retry_result = await self.retry_with_backoff(error.context.get("request"))
            return RecoveryResult(
                success=retry_result.success,
                message="Request timed out. Retrying..." if not retry_result.success else "Request completed",
                user_notification=retry_result.attempt_count > 2
            )
        
        return RecoveryResult(success=False, message="Network error occurred")
    
    async def handle_ui_state_error(self, error: ErrorEvent) -> RecoveryResult:
        # Try to restore from snapshot
        restored_state = await self.restore_ui_state(error.user_id)
        
        if restored_state:
            return RecoveryResult(
                success=True,
                message="Interface restored",
                user_notification=True
            )
        
        # Fallback to safe state
        await self.reset_to_safe_state(error.user_id)
        return RecoveryResult(
            success=True,
            message="Interface reset to safe state",
            user_notification=True
        )
```

---

## 🛠 Hands-On Exercise

### Project: Resilient UI System

**Task**: Build a comprehensive error handling and recovery system for an AI chat interface

**Requirements**:
1. Implement all 5 failure mode handlers
2. Create error classification and recovery framework
3. Build proactive monitoring system
4. Add user notification system
5. Implement graceful degradation

**Implementation Steps**:

1. **Error Detection System**
```python
class ErrorDetector:
    def __init__(self):
        self.error_patterns = {
            "connection_loss": [ConnectionError, TimeoutError],
            "rate_limit": [RateLimitException, TooManyRequests],
            "auth_failure": [AuthenticationError, UnauthorizedError],
            "ui_corruption": [StateError, ValidationError],
            "resource_exhaustion": [MemoryError, ResourceWarning]
        }
    
    async def detect_error(self, exception: Exception, context: dict) -> ErrorEvent:
        error_type = self.classify_error(exception)
        
        return ErrorEvent(
            error_id=str(uuid.uuid4()),
            category=error_type.category,
            severity=error_type.severity,
            message=str(exception),
            user_id=context.get("user_id"),
            timestamp=datetime.utcnow(),
            context=context
        )
```

2. **Recovery Orchestrator**
```python
class RecoveryOrchestrator:
    def __init__(self):
        self.recovery_strategies = {}
        self.error_history = {}
    
    async def orchestrate_recovery(self, error: ErrorEvent) -> RecoveryResult:
        # Log error
        await self.log_error(error)
        
        # Get recovery strategies for this error type
        strategies = self.recovery_strategies.get(error.category, [])
        
        for strategy in strategies:
            try:
                result = await strategy.recover(error)
                if result.success:
                    await self.log_recovery_success(error, strategy)
                    return result
            except Exception as e:
                await self.log_recovery_failure(error, strategy, e)
        
        # All strategies failed
        return RecoveryResult(success=False, message="Recovery failed")
```

3. **User Communication System**
```python
class UserCommunication:
    def __init__(self):
        self.notification_queue = asyncio.Queue()
        self.message_templates = {
            "connection_lost": "Connection lost. Attempting to reconnect...",
            "rate_limit": "Request limit reached. Your request has been queued.",
            "auth_expired": "Session expired. Please refresh the page.",
            "ui_restored": "Interface has been restored.",
            "resource_cleanup": "Performance optimized by cleaning up unused data."
        }
    
    async def notify_user(self, user_id: str, message_key: str, severity: str = "info"):
        message = self.message_templates.get(message_key, message_key)
        
        notification = {
            "user_id": user_id,
            "message": message,
            "severity": severity,
            "timestamp": datetime.utcnow().isoformat(),
            "actions": self.get_available_actions(message_key)
        }
        
        await self.notification_queue.put(notification)
```

**Testing Strategy**:
1. **Fault Injection Testing**: Simulate each failure mode
2. **Recovery Testing**: Verify all recovery strategies work
3. **User Experience Testing**: Ensure notifications are helpful
4. **Load Testing**: Test error handling under stress
5. **Monitoring Testing**: Verify error detection and logging

**Evaluation Criteria**:
- **Recovery Success Rate**: >95% for common failures
- **User Notification Quality**: Clear, actionable messages
- **System Resilience**: Continue operating despite failures
- **Error Detection Accuracy**: Correct classification >90%
- **Recovery Time**: <5 seconds for most errors

---

## 📊 Real-World Failure Analysis

### Case Study 1: ChatGPT Outage Recovery

**Failure**: WebSocket connection drops during high load
**Recovery Strategy**:
- Automatic reconnection with exponential backoff
- Fallback to HTTP polling during WebSocket failures
- Client-side message queuing during disconnections
- User notification of connection status

**Lessons Learned**:
- Multiple transport protocols increase resilience
- Client-side queuing prevents message loss
- Transparent recovery improves user experience

### Case Study 2: VS Code Extension Crashes

**Failure**: Extension crashes due to memory exhaustion
**Recovery Strategy**:
- Memory monitoring and early warning
- Automatic restart with state restoration
- Graceful degradation to basic functionality
- Error reporting and crash analytics

**Lessons Learned**:
- Proactive monitoring prevents crashes
- State restoration preserves user work
- Gradual degradation maintains functionality

### Case Study 3: Slack Bot Failures

**Failure**: API rate limiting and webhook delivery failures
**Recovery Strategy**:
- Request queuing with priority handling
- Exponential backoff for retries
- Fallback to slower but reliable methods
- Admin notifications for persistent failures

**Lessons Learned**:
- Rate limiting requires intelligent queuing
- Multiple delivery methods increase reliability
- Monitoring prevents silent failures

---

## 🎯 Failure Prevention Checklist

### Proactive Monitoring
- [ ] Connection health monitoring
- [ ] Resource usage tracking
- [ ] Error rate monitoring
- [ ] Performance metrics collection
- [ ] User behavior analytics

### Prevention Strategies
- [ ] Input validation and sanitization
- [ ] Rate limiting and throttling
- [ ] Memory management and cleanup
- [ ] State validation and snapshots
- [ ] Graceful degradation planning

### Recovery Planning
- [ ] Automated recovery procedures
- [ ] Manual recovery options
- [ ] User communication templates
- [ ] Escalation procedures
- [ ] Post-incident analysis

### Testing and Validation
- [ ] Fault injection testing
- [ ] Recovery procedure testing
- [ ] Load testing with failures
- [ ] User experience testing
- [ ] Security testing of recovery

---

## 📋 Progress Check

- [ ] Implement all 5 failure mode handlers
- [ ] Build comprehensive error classification system
- [ ] Create automated recovery procedures
- [ ] Design user notification system
- [ ] Implement proactive monitoring
- [ ] Test failure scenarios with fault injection
- [ ] Document recovery procedures
- [ ] Analyze real-world failure examples
