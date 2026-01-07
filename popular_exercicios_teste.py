"""
Popula tabela de exercícios fisioterapêuticos com dados de teste.
URLs de vídeos ficam em branco para preenchimento posterior.
"""
from sqlalchemy import text
from app.database import get_session

exercicios_teste = [
    # ===== MEMBROS SUPERIORES - OMBRO =====
    {
        "nome": "Alongamento de Ombro - Rotação Externa",
        "descricao": "Exercício para alongamento do manguito rotador. Ideal para escaladores com rigidez no ombro.",
        "area_n1": 1, "area_n2": 2, "area_n3": 7,
        "tipo": "alongamento", "dificuldade": "fácil", "duracao": 5, "repeticoes": "3x10",
        "tags": "ombro,manguito,rotação,escalada"
    },
    {
        "nome": "Fortalecimento de Ombro - Rotador Externo",
        "descricao": "Fortalecimento dos rotadores externos do ombro com elástico.",
        "area_n1": 1, "area_n2": 2, "area_n3": 7,
        "tipo": "fortalecimento", "dificuldade": "médio", "duracao": 10, "repeticoes": "3x15",
        "tags": "ombro,fortalecimento,elástico,prevenção"
    },
    {
        "nome": "Mobilidade de Ombro - Circundução",
        "descricao": "Exercício de mobilidade para aumentar amplitude de movimento do ombro.",
        "area_n1": 1, "area_n2": 2, "area_n3": 8,
        "tipo": "mobilidade", "dificuldade": "fácil", "duracao": 8, "repeticoes": "3x10",
        "tags": "ombro,mobilidade,amplitude"
    },
    {
        "nome": "Alongamento Escapular Bilateral",
        "descricao": "Alongamento das escápulas para melhora da postura e mobilidade.",
        "area_n1": 1, "area_n2": 2, "area_n3": None,
        "tipo": "alongamento", "dificuldade": "fácil", "duracao": 5, "repeticoes": "2x15",
        "tags": "escápula,postura,alongamento"
    },
    
    # ===== MEMBROS SUPERIORES - COTOVELO =====
    {
        "nome": "Alongamento de Bíceps",
        "descricao": "Alongamento do bíceps braquial para prevenção de lesões.",
        "area_n1": 1, "area_n2": 4, "area_n3": 17,
        "tipo": "alongamento", "dificuldade": "fácil", "duracao": 4, "repeticoes": "3x30s",
        "tags": "cotovelo,bíceps,alongamento"
    },
    {
        "nome": "Fortalecimento Excêntrico de Cotovelo",
        "descricao": "Exercício excêntrico para tratamento de epicondilite.",
        "area_n1": 1, "area_n2": 4, "area_n3": 17,
        "tipo": "fortalecimento", "dificuldade": "médio", "duracao": 12, "repeticoes": "3x10",
        "tags": "cotovelo,excêntrico,epicondilite,tratamento"
    },
    
    # ===== MEMBROS SUPERIORES - PUNHO =====
    {
        "nome": "Fortalecimento de Extensores de Punho",
        "descricao": "Fortalecimento dos extensores do punho para prevenção de lesões em escaladores.",
        "area_n1": 1, "area_n2": 6, "area_n3": 23,
        "tipo": "fortalecimento", "dificuldade": "médio", "duracao": 10, "repeticoes": "3x15",
        "tags": "punho,extensores,escalada,prevenção"
    },
    {
        "nome": "Alongamento de Flexores de Punho",
        "descricao": "Alongamento dos flexores do punho e antebraço.",
        "area_n1": 1, "area_n2": 6, "area_n3": 23,
        "tipo": "alongamento", "dificuldade": "fácil", "duracao": 5, "repeticoes": "3x20s",
        "tags": "punho,flexores,alongamento,antebraço"
    },
    {
        "nome": "Mobilidade de Punho - 8 Direções",
        "descricao": "Exercício de mobilidade do punho em todas as direções.",
        "area_n1": 1, "area_n2": 6, "area_n3": 24,
        "tipo": "mobilidade", "dificuldade": "fácil", "duracao": 6, "repeticoes": "2x10",
        "tags": "punho,mobilidade,amplitude"
    },
    
    # ===== MEMBROS SUPERIORES - DEDOS E MÃOS =====
    {
        "nome": "Fortalecimento de Dedos - Hangboard",
        "descricao": "Protocolo de fortalecimento de dedos para escaladores avançados.",
        "area_n1": 1, "area_n2": 7, "area_n3": None,
        "tipo": "fortalecimento", "dificuldade": "difícil", "duracao": 15, "repeticoes": "5x10s",
        "tags": "dedos,hangboard,escalada,força"
    },
    {
        "nome": "Mobilidade de Dedos - Flexão e Extensão",
        "descricao": "Exercícios básicos de mobilidade para dedos das mãos.",
        "area_n1": 1, "area_n2": 7, "area_n3": 29,
        "tipo": "mobilidade", "dificuldade": "fácil", "duracao": 8, "repeticoes": "2x15",
        "tags": "dedos,mobilidade,flexibilidade"
    },
    {
        "nome": "Alongamento de Polegar",
        "descricao": "Alongamento específico para polegar, importante para escaladores.",
        "area_n1": 1, "area_n2": 7, "area_n3": 29,
        "tipo": "alongamento", "dificuldade": "fácil", "duracao": 4, "repeticoes": "3x20s",
        "tags": "polegar,alongamento,escalada"
    },
    
    # ===== TRONCO - COLUNA =====
    {
        "nome": "Mobilidade de Coluna Torácica",
        "descricao": "Exercícios para melhorar mobilidade da coluna torácica.",
        "area_n1": 2, "area_n2": 8, "area_n3": 44,
        "tipo": "mobilidade", "dificuldade": "médio", "duracao": 10, "repeticoes": "3x10",
        "tags": "coluna,torácica,mobilidade,postura"
    },
    {
        "nome": "Alongamento de Peitorais",
        "descricao": "Alongamento dos músculos peitorais para melhora da postura.",
        "area_n1": 2, "area_n2": 8, "area_n3": 45,
        "tipo": "alongamento", "dificuldade": "fácil", "duracao": 5, "repeticoes": "3x30s",
        "tags": "peitoral,alongamento,postura"
    },
    {
        "nome": "Fortalecimento de Core - Prancha",
        "descricao": "Exercício de prancha para fortalecimento do core.",
        "area_n1": 2, "area_n2": 9, "area_n3": None,
        "tipo": "fortalecimento", "dificuldade": "médio", "duracao": 8, "repeticoes": "3x30s",
        "tags": "core,abdome,estabilização,prancha"
    },
    
    # ===== TRONCO - LOMBAR =====
    {
        "nome": "Alongamento Lombar - Cat-Cow",
        "descricao": "Exercício cat-cow para mobilidade e alongamento lombar.",
        "area_n1": 2, "area_n2": 10, "area_n3": None,
        "tipo": "alongamento", "dificuldade": "fácil", "duracao": 6, "repeticoes": "3x10",
        "tags": "lombar,alongamento,mobilidade,yoga"
    },
    {
        "nome": "Fortalecimento Lombar - Superman",
        "descricao": "Exercício superman para fortalecimento da região lombar.",
        "area_n1": 2, "area_n2": 10, "area_n3": None,
        "tipo": "fortalecimento", "dificuldade": "médio", "duracao": 8, "repeticoes": "3x12",
        "tags": "lombar,fortalecimento,costas"
    },
    
    # ===== MEMBROS INFERIORES - QUADRIL =====
    {
        "nome": "Alongamento de Quadril - Piriforme",
        "descricao": "Alongamento do músculo piriforme para alívio de tensão no quadril.",
        "area_n1": 3, "area_n2": 11, "area_n3": 55,
        "tipo": "alongamento", "dificuldade": "fácil", "duracao": 5, "repeticoes": "3x30s",
        "tags": "quadril,piriforme,alongamento,ciático"
    },
    {
        "nome": "Mobilidade de Quadril - 90/90",
        "descricao": "Exercício 90/90 para mobilidade de rotação de quadril.",
        "area_n1": 3, "area_n2": 11, "area_n3": None,
        "tipo": "mobilidade", "dificuldade": "médio", "duracao": 10, "repeticoes": "3x10",
        "tags": "quadril,mobilidade,rotação"
    },
    {
        "nome": "Fortalecimento de Glúteos - Ponte",
        "descricao": "Exercício de ponte para fortalecimento dos glúteos.",
        "area_n1": 3, "area_n2": 11, "area_n3": 59,
        "tipo": "fortalecimento", "dificuldade": "fácil", "duracao": 8, "repeticoes": "3x15",
        "tags": "glúteo,fortalecimento,ponte"
    },
    
    # ===== MEMBROS INFERIORES - JOELHO =====
    {
        "nome": "Fortalecimento de Joelho - Agachamento",
        "descricao": "Agachamento básico para fortalecimento de joelho e coxa.",
        "area_n1": 3, "area_n2": 13, "area_n3": 65,
        "tipo": "fortalecimento", "dificuldade": "médio", "duracao": 10, "repeticoes": "3x12",
        "tags": "joelho,agachamento,fortalecimento,coxa"
    },
    {
        "nome": "Alongamento de Quadríceps",
        "descricao": "Alongamento do músculo quadríceps femoral.",
        "area_n1": 3, "area_n2": 12, "area_n3": 61,
        "tipo": "alongamento", "dificuldade": "fácil", "duracao": 5, "repeticoes": "3x30s",
        "tags": "quadríceps,alongamento,coxa"
    },
    
    # ===== MEMBROS INFERIORES - TORNOZELO E PÉ =====
    {
        "nome": "Mobilidade de Tornozelo",
        "descricao": "Exercícios de mobilidade para tornozelo, importante para escaladores.",
        "area_n1": 3, "area_n2": 15, "area_n3": 77,
        "tipo": "mobilidade", "dificuldade": "fácil", "duracao": 6, "repeticoes": "3x10",
        "tags": "tornozelo,mobilidade,escalada"
    },
    {
        "nome": "Fortalecimento de Panturrilha",
        "descricao": "Elevação de panturrilha para fortalecimento.",
        "area_n1": 3, "area_n2": 14, "area_n3": 73,
        "tipo": "fortalecimento", "dificuldade": "fácil", "duracao": 8, "repeticoes": "3x20",
        "tags": "panturrilha,fortalecimento,perna"
    },
    {
        "nome": "Alongamento de Panturrilha e Tendão de Aquiles",
        "descricao": "Alongamento para panturrilha e tendão de Aquiles.",
        "area_n1": 3, "area_n2": 14, "area_n3": 75,
        "tipo": "alongamento", "dificuldade": "fácil", "duracao": 5, "repeticoes": "3x30s",
        "tags": "panturrilha,tendão,aquiles,alongamento"
    },
    
    # ===== EXERCÍCIOS GERAIS =====
    {
        "nome": "Aquecimento Geral - Mobilidade Articular",
        "descricao": "Sequência de aquecimento com mobilidade de todas as articulações.",
        "area_n1": None, "area_n2": None, "area_n3": None,
        "tipo": "aquecimento", "dificuldade": "fácil", "duracao": 10, "repeticoes": None,
        "tags": "aquecimento,mobilidade,geral"
    },
    {
        "nome": "Alongamento Completo de Membros Superiores",
        "descricao": "Sequência completa de alongamento para membros superiores.",
        "area_n1": 1, "area_n2": None, "area_n3": None,
        "tipo": "alongamento", "dificuldade": "fácil", "duracao": 15, "repeticoes": None,
        "tags": "alongamento,completo,membros-superiores"
    },
    {
        "nome": "Prevenção de Lesões para Escaladores",
        "descricao": "Protocolo completo de exercícios para prevenção de lesões em escalada.",
        "area_n1": 1, "area_n2": None, "area_n3": None,
        "tipo": "prevenção", "dificuldade": "médio", "duracao": 20, "repeticoes": None,
        "tags": "prevenção,escalada,completo,lesão"
    },
]

print("="*80)
print("POPULANDO EXERCICIOS DE TESTE")
print("="*80)
print(f"Total de exercícios a inserir: {len(exercicios_teste)}")
print("")

sql = """
INSERT INTO exercicios_fisioterapeuticos (
    nome, descricao, video_url,
    area_corporal_n1_id, area_corporal_n2_id, area_corporal_n3_id,
    tipo, dificuldade, duracao_minutos, repeticoes, tags,
    likes, visualizacoes, ativo
) VALUES (
    :nome, :descricao, '',
    :area_n1, :area_n2, :area_n3,
    :tipo, :dificuldade, :duracao, :repeticoes, :tags,
    0, 0, TRUE
)
RETURNING id;
"""

session = next(get_session())
count = 0

try:
    for ex in exercicios_teste:
        result = session.execute(text(sql), {
            "nome": ex["nome"],
            "descricao": ex["descricao"],
            "area_n1": ex["area_n1"],
            "area_n2": ex["area_n2"],
            "area_n3": ex["area_n3"],
            "tipo": ex["tipo"],
            "dificuldade": ex["dificuldade"],
            "duracao": ex["duracao"],
            "repeticoes": ex["repeticoes"],
            "tags": ex["tags"]
        })
        
        ex_id = result.fetchone()[0]
        count += 1
        
        print(f"[{count:2d}] ID {ex_id:2d} - {ex['nome'][:50]}")
    
    session.commit()
    
    print("\n" + "="*80)
    print(f"SUCESSO! {count} exercicios inseridos.")
    print("="*80)
    
    print("\nResumo por tipo:")
    result = session.execute(text("""
        SELECT tipo, COUNT(*) as total
        FROM exercicios_fisioterapeuticos
        WHERE ativo = TRUE
        GROUP BY tipo
        ORDER BY total DESC
    """))
    for row in result:
        print(f"  {row[0] or 'Nenhum':15s}: {row[1]} exercícios")
    
    print("\nResumo por área N1:")
    result = session.execute(text("""
        SELECT 
            COALESCE(n1.nome, 'Sem área definida') as area,
            COUNT(e.id) as total
        FROM exercicios_fisioterapeuticos e
        LEFT JOIN areas_corporais_n1 n1 ON e.area_corporal_n1_id = n1.id
        WHERE e.ativo = TRUE
        GROUP BY n1.nome
        ORDER BY total DESC
    """))
    for row in result:
        print(f"  {row[0]:25s}: {row[1]} exercícios")
    
    print("\n" + "="*80)
    print("PROXIMOS PASSOS:")
    print("="*80)
    print("1. Preencha as URLs dos vídeos no banco de dados")
    print("2. Execute:")
    print("   UPDATE exercicios_fisioterapeuticos")
    print("   SET video_url = 'SUA_URL_AQUI'")
    print("   WHERE id = X;")
    print("")
    print("3. Ou use o app/admin para adicionar as URLs")
    print("="*80)
    
except Exception as e:
    session.rollback()
    print(f"\nERRO: {e}")
    import traceback
    traceback.print_exc()
finally:
    session.close()

