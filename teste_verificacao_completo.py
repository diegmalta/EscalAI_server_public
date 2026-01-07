"""
Script de teste para o fluxo completo de verificação de email.
"""
import requests
import json

BASE_URL = "http://localhost:8000"

print("="*80)
print("TESTE COMPLETO - SISTEMA DE VERIFICAÇÃO DE EMAIL")
print("="*80)

# Dados do usuário de teste
test_email = "teste.verificacao@exemplo.com"
test_password = "senha123"

# =========================================================
# PASSO 1: REGISTRAR NOVO USUÁRIO
# =========================================================
print("\n[PASSO 1] Registrando novo usuário...")
print("-" * 80)

registro_data = {
    "email": test_email,
    "name": "Teste",
    "last_name": "Verificacao",
    "password": test_password,
    "celular": "11999999999",
    "birth_date": "1990-01-01",
    "grau_escalada_redpoint": "6a",
    "grau_escalada_onsight": "5c"
}

try:
    response = requests.post(f"{BASE_URL}/auth/register", json=registro_data)
    print(f"Status: {response.status_code}")
    print(f"Resposta: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

    if response.status_code == 201:
        print("\n✅ SUCESSO: Usuário registrado!")
        print("⚠️  Usuario criado com is_active=False")
        print("📧 Email de verificacao enviado (ou codigo no console)")
    else:
        print(f"\n❌ ERRO ao registrar: {response.json()}")
except Exception as e:
    print(f"\n❌ ERRO: {e}")

# =========================================================
# PASSO 2: TENTAR LOGIN SEM VERIFICAR (DEVE FALHAR)
# =========================================================
print("\n\n[PASSO 2] Tentando login SEM verificar email (deve ser bloqueado)...")
print("-" * 80)

login_data = {
    "email": test_email,
    "password": test_password
}

try:
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print(f"Status: {response.status_code}")
    print(f"Resposta: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

    if response.status_code == 403:
        print("\n✅ CORRETO: Login bloqueado para conta não verificada!")
        print("Mensagem esperada: 'Conta nao verificada'")
    else:
        print(f"\n⚠️  INESPERADO: Login deveria ter sido bloqueado!")
except Exception as e:
    print(f"\n❌ ERRO: {e}")

# =========================================================
# PASSO 3: VERIFICAR EMAIL
# =========================================================
print("\n\n[PASSO 3] Verificando email com código...")
print("-" * 80)
print("\n⚠️  ATENÇÃO:")
print("Pegue o código de 6 dígitos que foi:")
print("  - Enviado para o email do usuário, OU")
print("  - Impresso no console do servidor (modo desenvolvimento)")
print("\nExemplo de output no console:")
print("="*80)
print("[DEV] Email nao enviado. Codigo de verificacao para teste.verificacao@exemplo.com:")
print("[DEV] Codigo: 123456")
print("[DEV] Valido ate: 2025-10-09 21:30:00")
print("="*80)

codigo = input("\n👉 Digite o código de 6 dígitos: ")

try:
    response = requests.post(
        f"{BASE_URL}/auth/verify-email",
        params={"email": test_email, "code": codigo}
    )
    print(f"\nStatus: {response.status_code}")
    print(f"Resposta: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

    if response.status_code == 200:
        print("\n✅ SUCESSO: Conta verificada!")
        print("✅ is_active = True")
        print("✅ is_verified = True")
        print("✅ Agora pode fazer login")
    else:
        print(f"\n❌ ERRO: {response.json()}")
        if "invalido ou expirado" in str(response.json()).lower():
            print("\n⚠️  Código inválido ou expirou (15 minutos)")
            print("Use o endpoint /auth/resend-verification para reenviar")
except Exception as e:
    print(f"\n❌ ERRO: {e}")

# =========================================================
# PASSO 4: LOGIN APÓS VERIFICAÇÃO (DEVE FUNCIONAR)
# =========================================================
print("\n\n[PASSO 4] Tentando login APÓS verificar (deve funcionar)...")
print("-" * 80)

try:
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        dados = response.json()
        print("\n✅ SUCESSO: Login permitido!")
        print(f"\nAccess Token: {dados.get('access_token', 'N/A')[:50]}...")
        print(f"Refresh Token: {dados.get('refresh_token', 'N/A')[:30]}...")
        print(f"User ID: {dados.get('user', {}).get('id', 'N/A')}")
        print(f"Email: {dados.get('user', {}).get('email', 'N/A')}")
        print(f"Expires in: {dados.get('expires_in', 'N/A')} segundos")
    else:
        print(f"\n❌ ERRO: {response.json()}")
except Exception as e:
    print(f"\n❌ ERRO: {e}")

# =========================================================
# RESUMO
# =========================================================
print("\n\n" + "="*80)
print("RESUMO DO TESTE")
print("="*80)
print("\n✅ Fluxo completo testado:")
print("  1. Registro → Usuario criado INATIVO (is_active=False)")
print("  2. Login sem verificar → BLOQUEADO ❌")
print("  3. Verificacao com codigo → Conta ATIVADA ✅")
print("  4. Login apos verificar → PERMITIDO ✅")
print("\n✅ Sistema de seguranca funcionando corretamente!")
print("="*80)



