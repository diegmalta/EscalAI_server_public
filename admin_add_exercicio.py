"""
Script para admins adicionarem exercícios fisioterapêuticos.
Uso: python admin_add_exercicio.py
"""
from sqlalchemy import text
from app.database import get_session

def adicionar_exercicio(
    nome: str,
    video_url: str,
    descricao: str = None,
    n1_id: int = None,
    n2_id: int = None,
    n3_id: int = None,
    tipo: str = None,
    dificuldade: str = None,
    duracao_minutos: int = None,
    repeticoes: str = None,
    tags: str = None
):
    """
    Adiciona um exercício ao banco de dados.
    
    Args:
        nome: Nome do exercício
        video_url: URL do YouTube/Drive/Vimeo
        descricao: Descrição detalhada (opcional)
        n1_id: ID da área N1 (ex: 1 = Membros superiores)
        n2_id: ID da área N2 (ex: 2 = Ombro/clavícula)
        n3_id: ID da área N3 (ex: 7 = Ombro direito)
        tipo: alongamento, fortalecimento, mobilidade, etc.
        dificuldade: fácil, médio, difícil
        duracao_minutos: Duração em minutos
        repeticoes: Ex: "3x10", "2x15"
        tags: Tags separadas por vírgula
    """
    sql = """
    INSERT INTO exercicios_fisioterapeuticos (
        nome, descricao, video_url,
        area_corporal_n1_id, area_corporal_n2_id, area_corporal_n3_id,
        tipo, dificuldade, duracao_minutos, repeticoes, tags,
        likes, visualizacoes, ativo
    ) VALUES (
        :nome, :descricao, :video_url,
        :n1_id, :n2_id, :n3_id,
        :tipo, :dificuldade, :duracao_minutos, :repeticoes, :tags,
        0, 0, TRUE
    )
    RETURNING id;
    """
    
    session = next(get_session())
    
    try:
        result = session.execute(text(sql), {
            "nome": nome,
            "descricao": descricao,
            "video_url": video_url,
            "n1_id": n1_id,
            "n2_id": n2_id,
            "n3_id": n3_id,
            "tipo": tipo,
            "dificuldade": dificuldade,
            "duracao_minutos": duracao_minutos,
            "repeticoes": repeticoes,
            "tags": tags
        })
        
        session.commit()
        exercicio_id = result.fetchone()[0]
        
        print("="*60)
        print("EXERCICIO ADICIONADO COM SUCESSO!")
        print("="*60)
        print(f"ID: {exercicio_id}")
        print(f"Nome: {nome}")
        print(f"URL: {video_url}")
        print(f"Tipo: {tipo or 'N/A'}")
        print(f"Dificuldade: {dificuldade or 'N/A'}")
        print(f"Areas: N1={n1_id}, N2={n2_id}, N3={n3_id}")
        print("="*60)
        
        session.close()
        return exercicio_id
        
    except Exception as e:
        session.rollback()
        print(f"ERRO ao adicionar exercício: {e}")
        import traceback
        traceback.print_exc()
        session.close()
        return None


def listar_areas():
    """
    Lista as áreas corporais disponíveis.
    """
    print("\n" + "="*60)
    print("AREAS CORPORAIS DISPONIVEIS")
    print("="*60)
    
    session = next(get_session())
    
    # N1
    print("\nN1 (Geral):")
    result = session.execute(text("SELECT id, nome FROM areas_corporais_n1 ORDER BY id"))
    for row in result:
        print(f"  {row[0]} - {row[1]}")
    
    # N2 - Membros superiores
    print("\nN2 - Membros Superiores (N1=1):")
    result = session.execute(text("SELECT id, nome FROM areas_corporais_n2 WHERE area_n1_id = 1 ORDER BY id"))
    for row in result:
        print(f"  {row[0]} - {row[1]}")
    
    # N3 - Ombro
    print("\nN3 - Ombro/Clavicula (N2=2):")
    result = session.execute(text("SELECT id, nome FROM areas_corporais_n3 WHERE area_n2_id = 2 ORDER BY id"))
    for row in result:
        print(f"  {row[0]} - {row[1]}")
    
    session.close()
    print("="*60)


# ========== EXEMPLOS DE USO ==========

if __name__ == "__main__":
    import sys
    
    # Se passar --areas, lista as áreas disponíveis
    if len(sys.argv) > 1 and sys.argv[1] == "--areas":
        listar_areas()
        sys.exit(0)
    
    # ===== EXEMPLO 1: Alongamento de Ombro =====
    print("\nAdicionando exemplo 1...")
    adicionar_exercicio(
        nome="Alongamento de Ombro - Rotação Externa",
        video_url="https://www.youtube.com/watch?v=exemplo1",
        descricao="Exercício para alongamento do manguito rotador. Ideal para escaladores.",
        n1_id=1,  # Membros superiores
        n2_id=2,  # Ombro/clavícula
        n3_id=7,  # Ombro direito
        tipo="alongamento",
        dificuldade="fácil",
        duracao_minutos=5,
        repeticoes="3x10",
        tags="ombro,manguito,escalada,rotador"
    )
    
    # ===== EXEMPLO 2: Fortalecimento de Punho =====
    print("\nAdicionando exemplo 2...")
    adicionar_exercicio(
        nome="Fortalecimento de Punho - Extensores",
        video_url="https://www.youtube.com/watch?v=exemplo2",
        descricao="Fortalecimento dos extensores do punho para prevenção de lesões.",
        n1_id=1,  # Membros superiores
        n2_id=6,  # Punho
        n3_id=23, # Punho direito
        tipo="fortalecimento",
        dificuldade="médio",
        duracao_minutos=10,
        repeticoes="3x15",
        tags="punho,fortalecimento,escalada,prevenção"
    )
    
    # ===== EXEMPLO 3: Mobilidade de Dedos =====
    print("\nAdicionando exemplo 3...")
    adicionar_exercicio(
        nome="Mobilidade de Dedos - Exercícios Básicos",
        video_url="https://www.youtube.com/watch?v=exemplo3",
        descricao="Exercícios de mobilidade para dedos. Melhora a flexibilidade.",
        n1_id=1,  # Membros superiores
        n2_id=7,  # Mão/dedos/polegar
        n3_id=29, # Polegar direito
        tipo="mobilidade",
        dificuldade="fácil",
        duracao_minutos=8,
        repeticoes="2x10",
        tags="dedos,mobilidade,flexibilidade"
    )
    
    print("\n" + "="*60)
    print("SCRIPT CONCLUIDO!")
    print("="*60)
    print("\nPara listar areas disponiveis, execute:")
    print("  python admin_add_exercicio.py --areas")
    print("\nPara adicionar seus proprios exercicios,")
    print("edite este arquivo e modifique os exemplos!")
    print("="*60)

