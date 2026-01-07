"""
Cria tabelas de áreas corporais (N1, N2, N3) e exercícios fisioterapêuticos.
"""
from sqlalchemy import text
from app.database import get_session

print("="*80)
print("CRIANDO TABELAS DE ÁREAS CORPORAIS E EXERCÍCIOS")
print("="*80)

# Tabela N1 (mais geral)
sql_areas_n1 = """
CREATE TABLE IF NOT EXISTS areas_corporais_n1 (
    id INTEGER PRIMARY KEY,
    nome VARCHAR(100) UNIQUE NOT NULL
);
"""

# Tabela N2 (intermediário)
sql_areas_n2 = """
CREATE TABLE IF NOT EXISTS areas_corporais_n2 (
    id INTEGER PRIMARY KEY,
    nome VARCHAR(100) UNIQUE NOT NULL,
    area_n1_id INTEGER NOT NULL REFERENCES areas_corporais_n1(id)
);

CREATE INDEX IF NOT EXISTS idx_areas_n2_n1 ON areas_corporais_n2(area_n1_id);
"""

# Tabela N3 (mais específico)
sql_areas_n3 = """
CREATE TABLE IF NOT EXISTS areas_corporais_n3 (
    id INTEGER PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    area_n2_id INTEGER NOT NULL REFERENCES areas_corporais_n2(id)
);

CREATE INDEX IF NOT EXISTS idx_areas_n3_n2 ON areas_corporais_n3(area_n2_id);
"""

# Tabela de exercícios
sql_exercicios = """
CREATE TABLE IF NOT EXISTS exercicios_fisioterapeuticos (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(200) NOT NULL,
    descricao TEXT,
    video_url VARCHAR(500) NOT NULL,
    area_corporal_n1_id INTEGER REFERENCES areas_corporais_n1(id),
    area_corporal_n2_id INTEGER REFERENCES areas_corporais_n2(id),
    area_corporal_n3_id INTEGER REFERENCES areas_corporais_n3(id),
    tipo VARCHAR(50),
    dificuldade VARCHAR(20),
    duracao_minutos INTEGER,
    repeticoes VARCHAR(50),
    tags TEXT,
    ativo BOOLEAN DEFAULT TRUE,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_exercicios_nome ON exercicios_fisioterapeuticos(nome);
CREATE INDEX IF NOT EXISTS idx_exercicios_n1 ON exercicios_fisioterapeuticos(area_corporal_n1_id);
CREATE INDEX IF NOT EXISTS idx_exercicios_n2 ON exercicios_fisioterapeuticos(area_corporal_n2_id);
CREATE INDEX IF NOT EXISTS idx_exercicios_n3 ON exercicios_fisioterapeuticos(area_corporal_n3_id);
CREATE INDEX IF NOT EXISTS idx_exercicios_tipo ON exercicios_fisioterapeuticos(tipo);
CREATE INDEX IF NOT EXISTS idx_exercicios_ativo ON exercicios_fisioterapeuticos(ativo);
"""

try:
    session = next(get_session())
    
    print("\n[1/4] Criando tabela areas_corporais_n1...")
    print("-" * 80)
    session.execute(text(sql_areas_n1))
    session.commit()
    print("    [OK] Tabela 'areas_corporais_n1' criada!")
    
    print("\n[2/4] Criando tabela areas_corporais_n2...")
    print("-" * 80)
    session.execute(text(sql_areas_n2))
    session.commit()
    print("    [OK] Tabela 'areas_corporais_n2' criada!")
    
    print("\n[3/4] Criando tabela areas_corporais_n3...")
    print("-" * 80)
    session.execute(text(sql_areas_n3))
    session.commit()
    print("    [OK] Tabela 'areas_corporais_n3' criada!")
    
    print("\n[4/4] Criando tabela exercicios_fisioterapeuticos...")
    print("-" * 80)
    session.execute(text(sql_exercicios))
    session.commit()
    print("    [OK] Tabela 'exercicios_fisioterapeuticos' criada!")
    
    session.close()
    
    print("\n" + "="*80)
    print("SUCESSO! Todas as tabelas criadas.")
    print("="*80)
    
    print("\nEstrutura criada:")
    print("  1. areas_corporais_n1 (4 registros)")
    print("     - Cabeca e pescoco, Membros superiores, Tronco, Membros inferiores")
    print("")
    print("  2. areas_corporais_n2 (17 registros)")
    print("     - Ombro/clavicula, Cotovelo, Punho, etc.")
    print("")
    print("  3. areas_corporais_n3 (91 registros)")
    print("     - Ombro direito, Ombro esquerdo, Cotovelo direito, etc.")
    print("")
    print("  4. exercicios_fisioterapeuticos")
    print("     - Exercicios com URLs de videos + FKs para N1, N2, N3")
    print("")
    print("Proximo passo:")
    print("  Execute: python populate_areas_corporais.py")
    print("  Para popular as areas corporais com os dados!")
    print("="*80)
    
except Exception as e:
    print(f"\nERRO: {e}")
    import traceback
    traceback.print_exc()

