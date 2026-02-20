# Lesson 4: Integration Patterns

> **Your AI system doesn't live in isolation**

## 🎯 Overview

Integration patterns determine how your AI system connects with the broader ecosystem. This includes authentication, real-time communication, multi-platform deployment, and security boundaries. Poor integration design leads to security vulnerabilities, scaling problems, and user experience issues.

---

## 🔐 Authentication & Authorization Patterns

### Pattern 1: API Key Authentication

**Use Case**: B2B integrations, developer tools
```python
# API Key authentication middleware
class APIKeyAuth:
    def __init__(self, redis_client):
        self.redis = redis_client
    
    async def authenticate(self, api_key: str) -> Optional[User]:
        # Get key from cache or database
        key_data = await self.redis.get(f"api_key:{api_key}")
        
        if not key_data:
            return None
        
        key_info = json.loads(key_data)
        
        # Check if key is active
        if not key_info.get("active", False):
            return None
        
        # Check rate limits
        if await self.is_rate_limited(key_info["user_id"]):
            raise RateLimitException("Rate limit exceeded")
        
        return User(
            id=key_info["user_id"],
            permissions=key_info["permissions"],
            tier=key_info["tier"]
        )
    
    async def is_rate_limited(self, user_id: str) -> bool:
        rate_key = f"rate_limit:{user_id}"
        current = await self.redis.incr(rate_key)
        
        if current == 1:
            await self.redis.expire(rate_key, 60)  # 1 minute window
        
        # Rate limits by tier
        limits = {"free": 100, "pro": 1000, "enterprise": 10000}
        user_tier = await self.get_user_tier(user_id)
        limit = limits.get(user_tier, 100)
        
        return current > limit

# Usage in API endpoint
@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    api_key = request.headers.get("X-API-Key")
    
    if not api_key:
        return JSONResponse(
            {"error": "API key required"}, 
            status_code=401
        )
    
    user = await auth.authenticate(api_key)
    if not user:
        return JSONResponse(
            {"error": "Invalid API key"}, 
            status_code=401
        )
    
    # Add user to request state
    request.state.user = user
    response = await call_next(request)
    return response
```

**Pros**: Simple, stateless, easy to implement
**Cons**: Key management complexity, limited user context

---

### Pattern 2: OAuth 2.0 + JWT

**Use Case**: Consumer applications, enterprise integrations
```python
from jose import JWTError, jwt
from datetime import datetime, timedelta

class OAuthJWTAuth:
    def __init__(self, secret_key: str, algorithm: str = "HS256"):
        self.secret_key = secret_key
        self.algorithm = algorithm
    
    def create_access_token(self, user_data: dict, expires_delta: timedelta = None):
        to_encode = user_data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(hours=1)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[dict]:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            return None

# OAuth flow implementation
class OAuthFlow:
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.auth_manager = OAuthJWTAuth("your-secret-key")
    
    async def get_authorization_url(self, redirect_uri: str, scopes: list) -> str:
        # Build OAuth authorization URL
        params = {
            "client_id": self.client_id,
            "redirect_uri": redirect_uri,
            "scope": " ".join(scopes),
            "response_type": "code",
            "state": self.generate_state()
        }
        
        return f"https://oauth.provider.com/auth?{urlencode(params)}"
    
    async def exchange_code_for_token(self, code: str, redirect_uri: str) -> dict:
        # Exchange authorization code for access token
        token_data = await self.oauth_provider.exchange_code(
            code=code,
            client_id=self.client_id,
            client_secret=self.client_secret,
            redirect_uri=redirect_uri
        )
        
        # Create JWT for your system
        user_info = await self.get_user_info(token_data["access_token"])
        jwt_token = self.auth_manager.create_access_token(user_info)
        
        return {
            "access_token": jwt_token,
            "token_type": "bearer",
            "expires_in": 3600,
            "user": user_info
        }
```

**Pros**: Standard, secure, rich user context
**Cons**: Complex implementation, token management overhead

---

### Pattern 3: Session-Based Authentication

**Use Case**: Web applications, internal tools
```python
class SessionAuth:
    def __init__(self, redis_client):
        self.redis = redis_client
        self.session_timeout = 3600  # 1 hour
    
    async def create_session(self, user_id: str, user_data: dict) -> str:
        session_id = secrets.token_urlsafe(32)
        
        session_data = {
            "user_id": user_id,
            "user_data": user_data,
            "created_at": datetime.utcnow().isoformat(),
            "last_accessed": datetime.utcnow().isoformat()
        }
        
        await self.redis.setex(
            f"session:{session_id}",
            self.session_timeout,
            json.dumps(session_data)
        )
        
        return session_id
    
    async def validate_session(self, session_id: str) -> Optional[dict]:
        session_data = await self.redis.get(f"session:{session_id}")
        
        if not session_data:
            return None
        
        session = json.loads(session_data)
        
        # Update last accessed time
        session["last_accessed"] = datetime.utcnow().isoformat()
        await self.redis.setex(
            f"session:{session_id}",
            self.session_timeout,
            json.dumps(session)
        )
        
        return session
    
    async def revoke_session(self, session_id: str):
        await self.redis.delete(f"session:{session_id}")
```

**Pros**: Simple for web apps, easy to revoke
**Cons**: Server state, scaling challenges

---

## 🔄 Real-time Communication Patterns

### Pattern 1: WebSocket Integration

**Use Case**: Chat applications, real-time collaboration
```python
import asyncio
import websockets
from typing import Set

class WebSocketManager:
    def __init__(self):
        self.active_connections: Set[websockets.WebSocketServerProtocol] = set()
        self.user_connections: Dict[str, Set[websockets.WebSocketServerProtocol]] = {}
    
    async def connect(self, websocket: websockets.WebSocketServerProtocol, user_id: str):
        await websocket.accept()
        self.active_connections.add(websocket)
        
        if user_id not in self.user_connections:
            self.user_connections[user_id] = set()
        self.user_connections[user_id].add(websocket)
    
    def disconnect(self, websocket: websockets.WebSocketServerProtocol, user_id: str):
        self.active_connections.discard(websocket)
        if user_id in self.user_connections:
            self.user_connections[user_id].discard(websocket)
    
    async def send_personal_message(self, message: str, user_id: str):
        if user_id in self.user_connections:
            for connection in self.user_connections[user_id]:
                try:
                    await connection.send_text(message)
                except websockets.exceptions.ConnectionClosed:
                    self.disconnect(connection, user_id)
    
    async def broadcast(self, message: str):
        for connection in self.active_connections.copy():
            try:
                await connection.send_text(message)
            except websockets.exceptions.ConnectionClosed:
                # Remove disconnected clients
                self.active_connections.discard(connection)

# FastAPI WebSocket integration
from fastapi import WebSocket, WebSocketDisconnect

manager = WebSocketManager()

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            
            # Process message through AI system
            response = await process_ai_message(data, user_id)
            
            # Send response back to user
            await manager.send_personal_message(response, user_id)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
```

**Pros**: Real-time, low latency, bidirectional
**Cons**: Connection management complexity, scaling challenges

---

### Pattern 2: Server-Sent Events (SSE)

**Use Case**: One-way streaming, notifications
```python
from fastapi.responses import StreamingResponse
import asyncio
import json

class SSEManager:
    def __init__(self):
        self.active_streams: Dict[str, asyncio.Queue] = {}
    
    async def add_stream(self, stream_id: str):
        self.active_streams[stream_id] = asyncio.Queue()
        return self.active_streams[stream_id]
    
    async def remove_stream(self, stream_id: str):
        if stream_id in self.active_streams:
            del self.active_streams[stream_id]
    
    async def send_to_stream(self, stream_id: str, data: dict):
        if stream_id in self.active_streams:
            await self.active_streams[stream_id].put(data)

sse_manager = SSEManager()

@app.get("/stream/{stream_id}")
async def stream_endpoint(stream_id: str):
    queue = await sse_manager.add_stream(stream_id)
    
    async def event_stream():
        try:
            while True:
                data = await queue.get()
                yield f"data: {json.dumps(data)}\n\n"
        except asyncio.CancelledError:
            await sse_manager.remove_stream(stream_id)
    
    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*"
        }
    )

# Usage in AI processing
async def process_with_streaming(prompt: str, stream_id: str):
    # Send start event
    await sse_manager.send_to_stream(stream_id, {
        "type": "start",
        "timestamp": datetime.utcnow().isoformat()
    })
    
    # Stream AI response
    async for token in generate_streaming_response(prompt):
        await sse_manager.send_to_stream(stream_id, {
            "type": "token",
            "content": token,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    # Send completion event
    await sse_manager.send_to_stream(stream_id, {
        "type": "complete",
        "timestamp": datetime.utcnow().isoformat()
    })
```

**Pros**: Simple, HTTP-compatible, good for streaming
**Cons**: One-way only, less efficient than WebSockets

---

### Pattern 3: Webhook Integration

**Use Case**: Asynchronous processing, third-party integrations
```python
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend

class WebhookManager:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key.encode()
        self.pending_webhooks: Dict[str, dict] = {}
    
    def generate_signature(self, payload: str) -> str:
        # Generate HMAC signature for webhook verification
        import hmac
        import hashlib
        
        signature = hmac.new(
            self.secret_key,
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return f"sha256={signature}"
    
    async def send_webhook(self, url: str, data: dict, webhook_id: str = None):
        payload = json.dumps(data)
        signature = self.generate_signature(payload)
        
        headers = {
            "Content-Type": "application/json",
            "X-Webhook-Signature": signature,
            "X-Webhook-ID": webhook_id or str(uuid.uuid4())
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, data=payload, headers=headers) as response:
                    if response.status == 200:
                        return {"status": "success", "response": await response.text()}
                    else:
                        return {"status": "error", "code": response.status}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def verify_webhook(self, payload: str, signature: str) -> bool:
        expected_signature = self.generate_signature(payload)
        return hmac.compare_digest(signature, expected_signature)

# Webhook receiver endpoint
@app.post("/webhook")
async def receive_webhook(request: Request):
    payload = await request.body()
    signature = request.headers.get("X-Webhook-Signature")
    
    if not webhook_manager.verify_webhook(payload.decode(), signature):
        raise HTTPException(status_code=401, detail="Invalid signature")
    
    data = json.loads(payload)
    webhook_id = request.headers.get("X-Webhook-ID")
    
    # Process webhook data
    result = await process_webhook_data(data, webhook_id)
    
    return {"status": "received", "processed": result}
```

**Pros**: Asynchronous, reliable, standard pattern
**Cons**: Latency, delivery guarantees required

---

## 🌐 Multi-Platform Deployment Patterns

### Pattern 1: API Gateway + Microservices

**Architecture**:
```
Client → API Gateway → [Auth Service, AI Service, Storage Service, Notification Service]
```

```python
# API Gateway configuration
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx

gateway = FastAPI()

# CORS configuration
gateway.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service routing
@gateway.api_route("/ai/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def route_to_ai_service(request: Request, path: str):
    async with httpx.AsyncClient() as client:
        response = await client.request(
            method=request.method,
            url=f"http://ai-service:8001/{path}",
            headers=dict(request.headers),
            content=await request.body()
        )
        return Response(
            content=response.content,
            status_code=response.status_code,
            headers=dict(response.headers)
        )

@gateway.api_route("/auth/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def route_to_auth_service(request: Request, path: str):
    async with httpx.AsyncClient() as client:
        response = await client.request(
            method=request.method,
            url=f"http://auth-service:8002/{path}",
            headers=dict(request.headers),
            content=await request.body()
        )
        return Response(
            content=response.content,
            status_code=response.status_code,
            headers=dict(response.headers)
        )
```

---

### Pattern 2: Edge Deployment

**Use Case**: Low latency, geographic distribution
```python
# Edge function deployment (Cloudflare Workers example)
class EdgeAIHandler:
    def __init__(self):
        self.model_endpoint = "https://api.ai-provider.com/v1/completions"
        self.cache = Cache()  # Edge cache
    
    async def handle_request(self, request):
        # Parse request
        data = await request.json()
        prompt = data.get("prompt", "")
        
        # Check cache first
        cache_key = f"ai_response:{hash(prompt)}"
        cached_response = self.cache.get(cache_key)
        
        if cached_response:
            return Response.json(cached_response)
        
        # Check if we can handle locally (small model)
        if len(prompt) < 100 and self.is_simple_query(prompt):
            response = await self.local_inference(prompt)
        else:
            # Forward to main API
            response = await self.forward_to_main_api(prompt)
        
        # Cache response
        self.cache.set(cache_key, response, ttl=300)  # 5 minutes
        
        return Response.json(response)
    
    async def local_inference(self, prompt):
        # Use small local model for simple queries
        # This would be a quantized model running at edge
        return {"response": "Local model response", "model": "edge-local"}
    
    async def forward_to_main_api(self, prompt):
        # Forward to main AI service
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.model_endpoint,
                json={"prompt": prompt, "max_tokens": 100}
            )
            return response.json()
```

---

### Pattern 3: Hybrid Cloud Architecture

**Use Case**: Enterprise, compliance, cost optimization
```python
class HybridOrchestrator:
    def __init__(self):
        self.local_models = LocalModelManager()
        self.cloud_client = CloudAIClient()
        self.compliance_engine = ComplianceEngine()
    
    async def process_request(self, request: AIRequest):
        # Check compliance requirements
        compliance_level = self.compliance_engine.check_request(request)
        
        if compliance_level == "strict":
            # Process locally for data privacy
            return await self.local_models.process(request)
        elif compliance_level == "moderate":
            # Try local first, fallback to cloud
            try:
                return await self.local_models.process(request)
            except LocalModelException:
                return await self.cloud_client.process(request)
        else:
            # Use cloud for best performance/cost
            return await self.cloud_client.process(request)
    
    async def batch_process(self, requests: List[AIRequest]):
        # Optimize batch processing across environments
        local_requests = []
        cloud_requests = []
        
        for request in requests:
            if self.compliance_engine.should_process_locally(request):
                local_requests.append(request)
            else:
                cloud_requests.append(request)
        
        # Process in parallel
        local_results, cloud_results = await asyncio.gather(
            self.local_models.batch_process(local_requests),
            self.cloud_client.batch_process(cloud_requests)
        )
        
        return self.merge_results(local_results, cloud_results)
```

---

## 🛠 Hands-On Exercise

### Project: Multi-Platform AI Integration System

**Task**: Build an AI system that integrates across multiple platforms and authentication methods

**Requirements**:
1. Support API key, OAuth, and session authentication
2. Implement WebSocket and SSE real-time communication
3. Create webhook integration for third-party services
4. Build API gateway for microservices
5. Add edge deployment capabilities

**Implementation Steps**:

1. **Authentication System**
```python
# Implement unified authentication manager
class UnifiedAuthManager:
    def __init__(self):
        self.api_key_auth = APIKeyAuth(redis_client)
        self.oauth_auth = OAuthJWTAuth(secret_key)
        self.session_auth = SessionAuth(redis_client)
    
    async def authenticate(self, request: Request) -> Optional[User]:
        # Try different auth methods
        auth_header = request.headers.get("Authorization")
        api_key = request.headers.get("X-API-Key")
        session_cookie = request.cookies.get("session_id")
        
        if api_key:
            return await self.api_key_auth.authenticate(api_key)
        elif auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            return await self.oauth_auth.verify_token(token)
        elif session_cookie:
            return await self.session_auth.validate_session(session_cookie)
        
        return None
```

2. **Real-time Communication Hub**
```python
# Implement unified real-time manager
class RealtimeManager:
    def __init__(self):
        self.websocket_manager = WebSocketManager()
        self.sse_manager = SSEManager()
        self.webhook_manager = WebhookManager(webhook_secret)
    
    async def send_message(self, user_id: str, message: dict, method: str = "auto"):
        if method == "auto":
            # Choose best available method
            if user_id in self.websocket_manager.user_connections:
                await self.websocket_manager.send_personal_message(
                    json.dumps(message), user_id
                )
            elif user_id in self.sse_manager.active_streams:
                await self.sse_manager.send_to_stream(user_id, message)
            else:
                await self.webhook_manager.send_webhook(
                    user_webhook_url, message
                )
```

3. **Integration Testing Suite**
```python
# Test all integration patterns
class IntegrationTestSuite:
    async def test_authentication_patterns(self):
        # Test API key auth
        # Test OAuth flow
        # Test session management
    
    async def test_realtime_communication(self):
        # Test WebSocket streaming
        # Test SSE streaming
        # Test webhook delivery
    
    async def test_multi_platform_deployment(self):
        # Test API gateway routing
        # Test edge caching
        # Test hybrid cloud processing
```

**Testing Strategy**:
1. Unit tests for each integration pattern
2. Integration tests for cross-platform functionality
3. Load testing for real-time features
4. Security testing for authentication
5. Performance testing for different deployment modes

---

## 📊 Real-World Integration Examples

### Case Study 1: Slack Bot Integration

**Architecture**: OAuth + Webhooks + Real-time Events
```python
class SlackIntegration:
    def __init__(self):
        self.oauth_flow = SlackOAuthFlow()
        self.event_handler = SlackEventHandler()
        self.webhook_manager = WebhookManager(slack_signing_secret)
    
    async def handle_slack_event(self, event: SlackEvent):
        if event.type == "message":
            # Process message through AI
            response = await self.process_message(event.text, event.user)
            
            # Send response back to Slack
            await self.send_slack_response(event.channel, response)
    
    async def process_message(self, text: str, user_id: str) -> str:
        # Get user context from Slack
        user_context = await self.get_slack_user_context(user_id)
        
        # Process through AI system
        ai_request = AIRequest(
            prompt=text,
            context=user_context,
            user_id=user_id
        )
        
        return await self.ai_system.process(ai_request)
```

**Key Insights**:
- OAuth for secure workspace access
- Event subscriptions for real-time messaging
- Webhooks for interactive components
- Rate limiting for API compliance

### Case Study 2: VS Code Extension Integration

**Architecture**: Local + Cloud Hybrid
```python
class VSCodeIntegration:
    def __init__(self):
        self.local_model = LocalCodeModel()
        self.cloud_api = CloudCodeAPI()
        self.context_collector = VSCodeContextCollector()
    
    async def provide_code_completion(self, document: str, position: int):
        # Collect context from VS Code
        context = await self.context_collector.get_context(document, position)
        
        # Choose processing strategy
        if self.should_use_local(context):
            return await self.local_model.complete(context)
        else:
            return await self.cloud_api.complete(context)
    
    def should_use_local(self, context: CodeContext) -> bool:
        # Use local for:
        # - Small files
        # - Simple completions
        # - Offline mode
        return (len(context.code) < 1000 and 
                context.complexity < 0.5 and
                not self.requires_large_model(context))
```

**Key Insights**:
- Local processing for privacy and speed
- Cloud fallback for complex tasks
- Rich context collection from IDE
- Seamless user experience

---

## 🎯 Integration Decision Framework

### Authentication Selection Guide

| Requirement | Recommended Method | Key Considerations |
|-------------|-------------------|-------------------|
| Developer tools | API Keys | Simple, stateless, rate limiting |
| Consumer apps | OAuth + JWT | Rich user context, standard flow |
| Internal tools | Session-based | Easy management, quick revocation |
| Enterprise | SAML/OAuth + RBAC | Integration with existing systems |

### Real-time Communication Selection

| Use Case | Best Method | Why |
|----------|-------------|-----|
| Chat applications | WebSocket | Bidirectional, low latency |
| Progress updates | SSE | Simple, HTTP-compatible |
| Third-party notifications | Webhooks | Asynchronous, reliable |
| Mobile apps | Push notifications | Battery efficient, works offline |

### Deployment Strategy Selection

| Scale | Recommended Architecture | Key Benefits |
|-------|--------------------------|--------------|
| Startup | Monolith + CDN | Simple, fast development |
| Growth | Microservices + Gateway | Scalable, team autonomy |
| Enterprise | Hybrid cloud | Compliance, cost optimization |
| Global | Edge deployment | Low latency, resilience |

---

## 📋 Progress Check

- [ ] Implement 3 authentication patterns
- [ ] Build WebSocket and SSE communication
- [ ] Create webhook integration system
- [ ] Design API gateway architecture
- [ ] Implement edge deployment strategy
- [ ] Test cross-platform compatibility
- [ ] Document integration decision framework
- [ ] Analyze 2 real-world integration examples
