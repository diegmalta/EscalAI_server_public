"""
Rate limiting simples para proteger endpoints de auth durante apresentação.
"""
from functools import wraps
from collections import defaultdict
from datetime import datetime, timedelta
from fastapi import HTTPException, Request, status

# Armazena tentativas por IP
attempts = defaultdict(list)

def rate_limit(max_requests: int = 5, window_seconds: int = 60):
    """
    Decorator para limitar requisições por IP.
    
    Args:
        max_requests: Número máximo de requisições
        window_seconds: Janela de tempo em segundos
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            # Obtém IP do cliente
            client_ip = request.client.host if request.client else "unknown"
            
            # Limpa tentativas antigas
            now = datetime.now()
            attempts[client_ip] = [
                timestamp for timestamp in attempts[client_ip]
                if now - timestamp < timedelta(seconds=window_seconds)
            ]
            
            # Verifica limite
            if len(attempts[client_ip]) >= max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Muitas tentativas. Tente novamente em {window_seconds} segundos."
                )
            
            # Registra tentativa
            attempts[client_ip].append(now)
            
            # Executa função
            return await func(request, *args, **kwargs)
        
        return wrapper
    return decorator


