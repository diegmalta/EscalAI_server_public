"""
Utilitários para envio de emails de verificação.
"""
import smtplib
import secrets
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import os
from typing import Optional

def generate_verification_code() -> str:
    """
    Gera um código de verificação numérico de 6 dígitos.
    """
    return ''.join([str(secrets.randbelow(10)) for _ in range(6)])

def get_verification_expiry() -> datetime:
    """
    Retorna o datetime de expiração (15 minutos a partir de agora).
    """
    return datetime.now() + timedelta(minutes=15)

def send_verification_email(email: str, name: str, code: str) -> bool:
    """
    Envia email de verificação com o código temporário.
    
    Args:
        email: Email do destinatário
        name: Nome do usuário
        code: Código de 6 dígitos
        
    Returns:
        True se enviado com sucesso, False caso contrário
    """
    try:
        # Configurações do email (do .env)
        smtp_server = os.getenv('EMAIL_SMTP_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.getenv('EMAIL_SMTP_PORT', '587'))
        sender_email = os.getenv('EMAIL_SENDER')
        sender_password = os.getenv('EMAIL_PASSWORD')
        
        if not sender_email or not sender_password:
            print("[ERRO] Credenciais de email não configuradas no .env")
            return False
        
        # Cria a mensagem
        message = MIMEMultipart("alternative")
        message["Subject"] = f"Código de Verificação - EscalAI"
        message["From"] = f"EscalAI <{sender_email}>"
        message["To"] = email
        
        # Template HTML do email
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #f9f9f9;
                }}
                .header {{
                    background-color: #4CAF50;
                    color: white;
                    padding: 20px;
                    text-align: center;
                    border-radius: 5px 5px 0 0;
                }}
                .content {{
                    background-color: white;
                    padding: 30px;
                    border-radius: 0 0 5px 5px;
                }}
                .code {{
                    font-size: 32px;
                    font-weight: bold;
                    color: #4CAF50;
                    text-align: center;
                    padding: 20px;
                    background-color: #f0f0f0;
                    border-radius: 5px;
                    letter-spacing: 5px;
                    margin: 20px 0;
                }}
                .warning {{
                    color: #ff5722;
                    font-size: 14px;
                    margin-top: 20px;
                }}
                .footer {{
                    text-align: center;
                    margin-top: 20px;
                    font-size: 12px;
                    color: #666;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🧗 EscalAI</h1>
                    <p>Bem-vindo!</p>
                </div>
                <div class="content">
                    <h2>Olá, {name}!</h2>
                    <p>Obrigado por se cadastrar no EscalAI. Para ativar sua conta, utilize o código de verificação abaixo:</p>
                    
                    <div class="code">{code}</div>
                    
                    <p><strong>Este código é válido por 15 minutos.</strong></p>
                    
                    <p>Se você não solicitou este cadastro, por favor ignore este email.</p>
                    
                    <div class="warning">
                        ⚠️ <strong>Importante:</strong> Nunca compartilhe este código com ninguém. Nossa equipe nunca solicitará este código por telefone ou email.
                    </div>
                </div>
                <div class="footer">
                    <p>© 2025 EscalAI - Sistema de Análise de Lesões em Escalada</p>
                    <p>Este é um email automático, por favor não responda.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Versão texto simples (fallback)
        text_content = f"""
        EscalAI - Código de Verificação
        
        Olá, {name}!
        
        Obrigado por se cadastrar no EscalAI. Para ativar sua conta, utilize o código de verificação abaixo:
        
        Código: {code}
        
        Este código é válido por 15 minutos.
        
        Se você não solicitou este cadastro, por favor ignore este email.
        
        IMPORTANTE: Nunca compartilhe este código com ninguém.
        
        © 2025 EscalAI
        """
        
        # Adiciona ambas as versões
        part_text = MIMEText(text_content, "plain")
        part_html = MIMEText(html_content, "html")
        message.attach(part_text)
        message.attach(part_html)
        
        # Conecta ao servidor SMTP e envia (com timeout de 3 segundos)
        with smtplib.SMTP(smtp_server, smtp_port, timeout=3) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(message)
        
        print(f"[INFO] Email de verificação enviado para {email}")
        return True
        
    except Exception as e:
        print(f"[ERRO] Falha ao enviar email: {e}")
        return False

def is_code_valid(user_code: str, stored_code: str, expires_at: Optional[datetime]) -> bool:
    """
    Verifica se o código fornecido é válido.
    
    Args:
        user_code: Código fornecido pelo usuário
        stored_code: Código armazenado no banco
        expires_at: Data/hora de expiração
        
    Returns:
        True se o código é válido, False caso contrário
    """
    if not user_code or not stored_code:
        return False
    
    if user_code != stored_code:
        return False
    
    if not expires_at:
        return False
    
    if datetime.now() > expires_at:
        return False
    
    return True


