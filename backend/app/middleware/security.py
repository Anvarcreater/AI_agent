"""
Security middleware for input validation and protection.
"""
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
import re


class SecurityMiddleware(BaseHTTPMiddleware):
    """Middleware for security checks."""
    
    async def dispatch(self, request: Request, call_next):
        """
        Process request through security checks.
        
        Args:
            request: Incoming request
            call_next: Next middleware/handler
            
        Returns:
            Response
        """
        # Basic prompt injection detection
        if request.method == "POST":
            try:
                body = await request.body()
                body_str = body.decode('utf-8').lower()
                
                # Check for common injection patterns
                suspicious_patterns = [
                    r'ignore\s+previous\s+instructions',
                    r'disregard\s+all\s+previous',
                    r'forget\s+everything',
                    r'you\s+are\s+now',
                    r'new\s+instructions',
                ]
                
                for pattern in suspicious_patterns:
                    if re.search(pattern, body_str):
                        # Log but don't block - just warn
                        print(f"Warning: Potential prompt injection detected from {request.client.host}")
                
            except:
                pass
        
        response = await call_next(request)
        return response
