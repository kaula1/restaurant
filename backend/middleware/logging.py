"""
Logging middleware for request/response logging and monitoring.
"""

import time
import uuid
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
import structlog

logger = structlog.get_logger()


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging requests and responses."""
    
    def __init__(self, app):
        super().__init__(app)
        self.sensitive_headers = {
            "authorization",
            "x-api-key",
            "cookie",
            "x-device-token"
        }
        self.sensitive_paths = {
            "/api/v1/auth/login",
            "/api/v1/auth/register"
        }
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and log details."""
        # Generate request ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Start timing
        start_time = time.time()
        
        # Log request
        await self._log_request(request, request_id)
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Add headers
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = str(process_time)
            
            # Log response
            await self._log_response(request, response, process_time, request_id)
            
            return response
            
        except Exception as e:
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Log error
            logger.error(
                "Request failed",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                error=str(e),
                process_time=process_time,
                client_ip=self._get_client_ip(request),
                user_agent=request.headers.get("user-agent", ""),
                user_id=getattr(request.state, "user_id", None)
            )
            
            raise
    
    async def _log_request(self, request: Request, request_id: str) -> None:
        """Log incoming request."""
        # Get request body for POST/PUT requests (if not too large)
        body = None
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                body_bytes = await request.body()
                if len(body_bytes) < 1024:  # Only log small bodies
                    body = body_bytes.decode("utf-8")
                else:
                    body = f"<body too large: {len(body_bytes)} bytes>"
            except Exception:
                body = "<unable to read body>"
        
        # Filter sensitive information
        headers = self._filter_sensitive_headers(dict(request.headers))
        
        # Log request
        logger.info(
            "Request started",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            query_params=str(request.query_params) if request.query_params else None,
            headers=headers if request.url.path not in self.sensitive_paths else "<filtered>",
            body=body if request.url.path not in self.sensitive_paths else "<filtered>",
            client_ip=self._get_client_ip(request),
            user_agent=request.headers.get("user-agent", ""),
            user_id=getattr(request.state, "user_id", None),
            is_table_device=getattr(request.state, "is_table_device", False)
        )
    
    async def _log_response(
        self, 
        request: Request, 
        response: Response, 
        process_time: float,
        request_id: str
    ) -> None:
        """Log outgoing response."""
        # Get response body for small responses
        response_body = None
        if hasattr(response, "body") and len(response.body) < 1024:
            try:
                response_body = response.body.decode("utf-8")
            except Exception:
                response_body = "<unable to decode body>"
        
        # Determine log level based on status code
        if response.status_code >= 500:
            log_level = "error"
        elif response.status_code >= 400:
            log_level = "warning"
        else:
            log_level = "info"
        
        # Log response
        getattr(logger, log_level)(
            "Request completed",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            process_time=round(process_time, 4),
            response_size=len(response.body) if hasattr(response, "body") else 0,
            response_body=response_body if request.url.path not in self.sensitive_paths else "<filtered>",
            client_ip=self._get_client_ip(request),
            user_id=getattr(request.state, "user_id", None)
        )
        
        # Log slow requests
        if process_time > 2.0:
            logger.warning(
                "Slow request detected",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                process_time=round(process_time, 4),
                threshold=2.0
            )
    
    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address."""
        # Check for forwarded headers
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fallback to direct client IP
        return request.client.host if request.client else "unknown"
    
    def _filter_sensitive_headers(self, headers: dict) -> dict:
        """Filter sensitive headers from logs."""
        filtered = {}
        for key, value in headers.items():
            if key.lower() in self.sensitive_headers:
                filtered[key] = "<filtered>"
            else:
                filtered[key] = value
        return filtered


class MetricsMiddleware(BaseHTTPMiddleware):
    """Middleware for collecting metrics."""
    
    def __init__(self, app):
        super().__init__(app)
        self.request_count = 0
        self.error_count = 0
        self.total_process_time = 0.0
        self.endpoint_metrics = {}
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and collect metrics."""
        start_time = time.time()
        endpoint = f"{request.method} {request.url.path}"
        
        try:
            response = await call_next(request)
            process_time = time.time() - start_time
            
            # Update metrics
            self.request_count += 1
            self.total_process_time += process_time
            
            if response.status_code >= 400:
                self.error_count += 1
            
            # Update endpoint metrics
            if endpoint not in self.endpoint_metrics:
                self.endpoint_metrics[endpoint] = {
                    "count": 0,
                    "total_time": 0.0,
                    "errors": 0
                }
            
            self.endpoint_metrics[endpoint]["count"] += 1
            self.endpoint_metrics[endpoint]["total_time"] += process_time
            
            if response.status_code >= 400:
                self.endpoint_metrics[endpoint]["errors"] += 1
            
            return response
            
        except Exception as e:
            process_time = time.time() - start_time
            
            # Update error metrics
            self.error_count += 1
            self.total_process_time += process_time
            
            if endpoint not in self.endpoint_metrics:
                self.endpoint_metrics[endpoint] = {
                    "count": 0,
                    "total_time": 0.0,
                    "errors": 0
                }
            
            self.endpoint_metrics[endpoint]["count"] += 1
            self.endpoint_metrics[endpoint]["total_time"] += process_time
            self.endpoint_metrics[endpoint]["errors"] += 1
            
            raise
    
    def get_metrics(self) -> dict:
        """Get collected metrics."""
        avg_response_time = (
            self.total_process_time / self.request_count 
            if self.request_count > 0 else 0
        )
        
        error_rate = (
            self.error_count / self.request_count 
            if self.request_count > 0 else 0
        )
        
        endpoint_stats = {}
        for endpoint, metrics in self.endpoint_metrics.items():
            endpoint_stats[endpoint] = {
                "count": metrics["count"],
                "avg_time": metrics["total_time"] / metrics["count"] if metrics["count"] > 0 else 0,
                "error_rate": metrics["errors"] / metrics["count"] if metrics["count"] > 0 else 0
            }
        
        return {
            "total_requests": self.request_count,
            "total_errors": self.error_count,
            "error_rate": error_rate,
            "avg_response_time": avg_response_time,
            "endpoints": endpoint_stats
        }
    
    def reset_metrics(self) -> None:
        """Reset all metrics."""
        self.request_count = 0
        self.error_count = 0
        self.total_process_time = 0.0
        self.endpoint_metrics = {}


# Global metrics instance
metrics_middleware = MetricsMiddleware(None)

