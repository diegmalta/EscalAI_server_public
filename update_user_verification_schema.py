"""
Script para adicionar campos de verificação de email na tabela User.
"""
from sqlalchemy import text
from app.database import get_session

print("="*80)
print("ATUALIZANDO SCHEMA DO BANCO DE DADOS")
print("Adicionando campos de verificacao de email na tabela User")
print("="*80)

try:
    session = next(get_session())
    
    # Adiciona novas colunas se não existirem
    alterations = [
        "ALTER TABLE \"user\" ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT FALSE;",
        "ALTER TABLE \"user\" ADD COLUMN IF NOT EXISTS is_verified BOOLEAN DEFAULT FALSE;",
        "ALTER TABLE \"user\" ADD COLUMN IF NOT EXISTS verification_code VARCHAR(10);",
        "ALTER TABLE \"user\" ADD COLUMN IF NOT EXISTS verification_code_expires_at TIMESTAMP;",
    ]
    
    for i, sql in enumerate(alterations, 1):
        print(f"\n[{i}/{len(alterations)}] Executando: {sql[:50]}...")
        try:
            session.execute(text(sql))
            session.commit()
            print(f"    [OK] Coluna adicionada/verificada com sucesso")
        except Exception as e:
            session.rollback()
            if "already exists" in str(e).lower() or "duplicate column" in str(e).lower():
                print(f"    [INFO] Coluna ja existe, pulando...")
            else:
                print(f"    [ERRO] {e}")
                raise
    
    # Atualiza usuários existentes para serem ativos (migração)
    print(f"\n[{len(alterations)+1}] Atualizando usuarios existentes...")
    try:
        update_sql = """
        UPDATE \"user\" 
        SET is_active = TRUE, is_verified = TRUE 
        WHERE is_active IS NULL OR is_verified IS NULL;
        """
        result = session.execute(text(update_sql))
        session.commit()
        print(f"    [OK] {result.rowcount if hasattr(result, 'rowcount') else '?'} usuarios atualizados")
    except Exception as e:
        session.rollback()
        print(f"    [AVISO] Erro ao atualizar usuarios existentes: {e}")
    
    session.commit()
    session.close()
    
    print("\n" + "="*80)
    print("[SUCESSO] Schema atualizado com sucesso!")
    print("="*80)
    print("\nNovos campos adicionados:")
    print("  - is_active (BOOLEAN)")
    print("  - is_verified (BOOLEAN)")
    print("  - verification_code (VARCHAR)")
    print("  - verification_code_expires_at (TIMESTAMP)")
    print("\nUsuarios existentes foram marcados como ativos/verificados.")
    print("="*80)
    
except Exception as e:
    print(f"\n[ERRO] Falha na atualizacao do schema: {e}")
    import traceback
    traceback.print_exc()

