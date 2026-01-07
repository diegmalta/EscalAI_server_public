#!/usr/bin/env python3
"""
Script para iniciar o servidor FastAPI com configurações para conexões externas.
"""

import uvicorn
import socket

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "127.0.0.1"

def main():
    local_ip = get_local_ip()
    print("🚀 Iniciando EscalAI Server...")
    print(f"📡 IP Local: {local_ip}")
    print(f"🌐 URLs disponíveis:")
    print(f"   - Local: http://127.0.0.1:8000")
    print(f"   - Rede: http://{local_ip}:8000")
    print(f"📚 Documentação: http://{local_ip}:8000/docs")
    print(f"🔐 Endpoints:")
    print(f"   - POST http://{local_ip}:8000/auth/register")
    print(f"   - POST http://{local_ip}:8000/auth/login")
    print(f"✅ Teste: http://{local_ip}:8000/")
    print("\n⚠️  Certifique-se de que o firewall permite conexões na porta 8000")

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )

if __name__ == "__main__":
    main()