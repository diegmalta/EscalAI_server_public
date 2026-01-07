"""
Script para adicionar campos de previsão de tempo de afastamento na tabela Lesao.
"""
from sqlalchemy import text
from app.database import get_session

print("="*80)
print("ATUALIZANDO SCHEMA DO BANCO DE DADOS")
print("Adicionando campos de previsão de tempo de afastamento na tabela Lesao")
print("="*80)

try:
    session = next(get_session())
    
    # Adiciona novas colunas se não existirem
    alterations = [
        ("tempo_afastamento_meses", "REAL"),
        ("intervalo_confianca_min", "REAL"),
        ("intervalo_confianca_max", "REAL"),
    ]
    
    for i, (col_name, col_type) in enumerate(alterations, 1):
        print(f"\n[{i}/{len(alterations)}] Verificando coluna '{col_name}'...")
        try:
            # Verifica se a coluna já existe
            check_sql = f"""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='lesao' AND column_name='{col_name}';
            """
            result = session.execute(text(check_sql))
            exists = result.fetchone() is not None
            
            if exists:
                print(f"    [INFO] Coluna '{col_name}' já existe, pulando...")
            else:
                # Adiciona a coluna
                add_sql = f"ALTER TABLE lesao ADD COLUMN {col_name} {col_type};"
                session.execute(text(add_sql))
                session.commit()
                print(f"    [OK] Coluna '{col_name}' adicionada com sucesso")
        except Exception as e:
            session.rollback()
            print(f"    [ERRO] {e}")
            raise
    
    session.commit()
    session.close()
    
    print("\n" + "="*80)
    print("SUCESSO! Campos de previsão adicionados na tabela Lesao.")
    print("="*80)
    print("\nColunas adicionadas:")
    print("  - tempo_afastamento_meses (REAL)")
    print("  - intervalo_confianca_min (REAL)")
    print("  - intervalo_confianca_max (REAL)")
    print("="*80)
    
except Exception as e:
    print(f"\nERRO: {e}")
    import traceback
    traceback.print_exc()

