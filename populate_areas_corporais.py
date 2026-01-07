"""
Popula as tabelas de áreas corporais (N1, N2, N3) com os dados.
Fixture com todos os dados das áreas corporais.
"""
from sqlalchemy import text
from app.database import get_session

print("="*80)
print("POPULANDO ÁREAS CORPORAIS")
print("="*80)

# Dados N1
areas_n1 = [
    (0, "Cabeça e pescoço"),
    (1, "Membros superiores"),
    (2, "Tronco"),
    (3, "Membros inferiores"),
]

# Dados N2
areas_n2 = [
    # Cabeça e pescoço
    (0, "Cabeça/face", 0),
    (1, "Pescoço/coluna cervical", 0),
    
    # Membros superiores
    (2, "Ombro/clavícula", 1),
    (3, "Braço", 1),
    (4, "Cotovelo", 1),
    (5, "Antebraço", 1),
    (6, "Punho", 1),
    (7, "Mão/dedos/polegar", 1),
    
    # Tronco
    (8, "Esterno/costela/torácica", 2),
    (9, "Abdome", 2),
    (10, "Lombar/sacro", 2),
    
    # Membros inferiores
    (11, "Quadril/virilha", 3),
    (12, "Coxa", 3),
    (13, "Joelho", 3),
    (14, "Perna/tendão calcâneo", 3),
    (15, "Tornozelo", 3),
    (16, "Pé/dedos do pé", 3),
]

# Dados N3
areas_n3 = [
    # Cabeça/face (0, 0)
    (0, "Testa", 0),
    (1, "Nuca", 0),
    
    # Pescoço/coluna cervical (1, 0)
    (2, "Pescoço anterior", 1),
    (3, "Pescoço posterior", 1),
    (4, "Coluna cervical", 1),
    (5, "Trapézio direito", 1),
    (6, "Trapézio esquerdo", 1),
    
    # Ombro/clavícula (2, 1)
    (7, "Ombro direito", 2),
    (8, "Ombro esquerdo", 2),
    (9, "Clavícula direita", 2),
    (10, "Clavícula esquerda", 2),
    (11, "Escápula direita", 2),
    (12, "Escápula esquerda", 2),
    
    # Braço (3, 1)
    (13, "Bíceps direito", 3),
    (14, "Bíceps esquerdo", 3),
    (15, "Tríceps direito", 3),
    (16, "Tríceps esquerdo", 3),
    
    # Cotovelo (4, 1)
    (17, "Cotovelo direito", 4),
    (18, "Cotovelo esquerdo", 4),
    
    # Antebraço (5, 1)
    (19, "Antebraço direito anterior", 5),
    (20, "Antebraço direito posterior", 5),
    (21, "Antebraço esquerdo anterior", 5),
    (22, "Antebraço esquerdo posterior", 5),
    
    # Punho (6, 1)
    (23, "Punho direito", 6),
    (24, "Punho esquerdo", 6),
    
    # Mão/dedos/polegar (7, 1)
    (25, "Palma da mão direita", 7),
    (26, "Costa da mão direita", 7),
    (27, "Palma da mão esquerda", 7),
    (28, "Costa da mão esquerda", 7),
    (29, "Polegar direito", 7),
    (30, "Indicador direito", 7),
    (31, "Dedo médio direito", 7),
    (32, "Anelar direito", 7),
    (33, "Dedo mínimo direito", 7),
    (34, "Polegar esquerdo", 7),
    (35, "Indicador esquerdo", 7),
    (36, "Dedo médio esquerdo", 7),
    (37, "Anelar esquerdo", 7),
    (38, "Dedo mínimo esquerdo", 7),
    
    # Esterno/costela/torácica (8, 2)
    (39, "Esterno", 8),
    (40, "Costela direita", 8),
    (41, "Costela esquerda", 8),
    (42, "Tórax anterior", 8),
    (43, "Tórax posterior", 8),
    (44, "Coluna torácica", 8),
    (45, "Peitoral direito", 8),
    (46, "Peitoral esquerdo", 8),
    
    # Abdome (9, 2)
    (47, "Abdome superior", 9),
    (48, "Abdome inferior", 9),
    (49, "Abdome lateral direito", 9),
    (50, "Abdome lateral esquerdo", 9),
    
    # Lombar/sacro (10, 2)
    (51, "Lombar direita", 10),
    (52, "Lombar esquerda", 10),
    (53, "Sacro", 10),
    (54, "Cóccix", 10),
    
    # Quadril/virilha (11, 3)
    (55, "Quadril direito", 11),
    (56, "Quadril esquerdo", 11),
    (57, "Virilha direita", 11),
    (58, "Virilha esquerda", 11),
    (59, "Glúteo direito", 11),
    (60, "Glúteo esquerdo", 11),
    
    # Coxa (12, 3)
    (61, "Coxa direita anterior", 12),
    (62, "Coxa direita posterior", 12),
    (63, "Coxa esquerda anterior", 12),
    (64, "Coxa esquerda posterior", 12),
    
    # Joelho (13, 3)
    (65, "Joelho direito", 13),
    (66, "Joelho esquerdo", 13),
    (67, "Patela direita", 13),
    (68, "Patela esquerda", 13),
    
    # Perna/tendão calcâneo (14, 3)
    (69, "Perna direita anterior", 14),
    (70, "Perna direita posterior", 14),
    (71, "Perna esquerda anterior", 14),
    (72, "Perna esquerda posterior", 14),
    (73, "Panturrilha direita", 14),
    (74, "Panturrilha esquerda", 14),
    (75, "Tendão calcâneo direito", 14),
    (76, "Tendão calcâneo esquerdo", 14),
    
    # Tornozelo (15, 3)
    (77, "Tornozelo direito", 15),
    (78, "Tornozelo esquerdo", 15),
    (79, "Maléolos direito", 15),
    (80, "Maléolos esquerdo", 15),
    
    # Pé/dedos do pé (16, 3)
    (81, "Dorso do pé direito", 16),
    (82, "Planta do pé direito", 16),
    (83, "Dorso do pé esquerdo", 16),
    (84, "Planta do pé esquerdo", 16),
    (85, "Calcanhar direito", 16),
    (86, "Calcanhar esquerdo", 16),
    (87, "Dedos do pé direito", 16),
    (88, "Dedos do pé esquerdo", 16),
    (89, "Hálux direito", 16),
    (90, "Hálux esquerdo", 16),
]

try:
    session = next(get_session())
    
    # Popular N1
    print("\n[1/3] Populando areas_corporais_n1...")
    print("-" * 80)
    for id_n1, nome in areas_n1:
        session.execute(
            text("INSERT INTO areas_corporais_n1 (id, nome) VALUES (:id, :nome) ON CONFLICT (id) DO NOTHING"),
            {"id": id_n1, "nome": nome}
        )
    session.commit()
    print(f"    [OK] {len(areas_n1)} registros inseridos/atualizados em N1")
    
    # Popular N2
    print("\n[2/3] Populando areas_corporais_n2...")
    print("-" * 80)
    for id_n2, nome, area_n1_id in areas_n2:
        session.execute(
            text("INSERT INTO areas_corporais_n2 (id, nome, area_n1_id) VALUES (:id, :nome, :area_n1_id) ON CONFLICT (id) DO NOTHING"),
            {"id": id_n2, "nome": nome, "area_n1_id": area_n1_id}
        )
    session.commit()
    print(f"    [OK] {len(areas_n2)} registros inseridos/atualizados em N2")
    
    # Popular N3
    print("\n[3/3] Populando areas_corporais_n3...")
    print("-" * 80)
    for id_n3, nome, area_n2_id in areas_n3:
        session.execute(
            text("INSERT INTO areas_corporais_n3 (id, nome, area_n2_id) VALUES (:id, :nome, :area_n2_id) ON CONFLICT (id) DO NOTHING"),
            {"id": id_n3, "nome": nome, "area_n2_id": area_n2_id}
        )
    session.commit()
    print(f"    [OK] {len(areas_n3)} registros inseridos/atualizados em N3")
    
    session.close()
    
    print("\n" + "="*80)
    print("SUCESSO! Areas corporais populadas.")
    print("="*80)
    
    print("\nResumo:")
    print(f"  N1: {len(areas_n1)} areas (ex: Membros superiores)")
    print(f"  N2: {len(areas_n2)} areas (ex: Ombro/clavicula)")
    print(f"  N3: {len(areas_n3)} areas (ex: Ombro direito)")
    print("")
    print("Agora voce pode:")
    print("  1. Criar exercicios via POST /exercicios")
    print("  2. Associar com area corporal usando:")
    print("     - area_corporal_n1_id (ex: 1 = Membros superiores)")
    print("     - area_corporal_n2_id (ex: 2 = Ombro/clavicula)")
    print("     - area_corporal_n3_id (ex: 7 = Ombro direito)")
    print("")
    print("Endpoints disponiveis:")
    print("  GET /areas-corporais/n1 - Lista todas N1")
    print("  GET /areas-corporais/n2?n1_id=1 - Lista N2 de uma N1")
    print("  GET /areas-corporais/n3?n2_id=2 - Lista N3 de uma N2")
    print("  GET /exercicios?n1_id=1 - Busca exercicios por N1")
    print("  GET /exercicios?n2_id=2 - Busca exercicios por N2")
    print("  GET /exercicios?n3_id=7 - Busca exercicios por N3")
    print("="*80)
    
except Exception as e:
    print(f"\nERRO: {e}")
    import traceback
    traceback.print_exc()

