"""
Script para inserir dados dos últimos 7 dias para um usuário específico
"""
from datetime import date, timedelta
from sqlmodel import Session, select
from app.database import engine
from app.models import User, Agua, Dor, Humor, Sono, Treino
import random

def inserir_dados_7_dias(email: str):
    """Insere dados dos últimos 7 dias para o usuário especificado"""
    
    with Session(engine) as session:
        # Buscar usuário
        user = session.exec(
            select(User).where(User.email == email)
        ).first()
        
        if not user:
            print(f"❌ Usuário com email {email} não encontrado!")
            return
        
        print(f"✅ Usuário encontrado: {user.name} (ID: {user.id})")
        print(f"\n📊 Inserindo dados dos últimos 7 dias...\n")
        
        # Datas dos últimos 7 dias
        hoje = date.today()
        datas = [hoje - timedelta(days=i) for i in range(6, -1, -1)]
        
        tipos_treino = ["Escalada", "Boulder", "Força", "Resistência", "Flexibilidade"]
        
        for i, data in enumerate(datas):
            data_str = data.strftime("%Y-%m-%d")
            dia_semana = data.strftime("%A")
            
            print(f"📅 {data_str} ({dia_semana})")
            
            # 1. ÁGUA (1500-3000ml por dia)
            agua = Agua(
                user_id=user.id,
                date=data_str,
                water_consumed=random.randint(1500, 3000)
            )
            session.add(agua)
            print(f"   💧 Água: {agua.water_consumed}ml")
            
            # 2. DOR (varia ao longo da semana)
            # Áreas: 0=sem dor, 1-10=diferentes áreas do corpo
            dor = Dor(
                user_id=user.id,
                date=data_str,
                area_dor_n1=random.randint(0, 10),
                area_dor_n2=random.randint(0, 10),
                area_dor_n3=random.randint(0, 10),
                intensidade_dor=random.randint(0, 10)  # 0=sem dor, 10=dor máxima
            )
            session.add(dor)
            print(f"   😣 Dor: áreas=[{dor.area_dor_n1}, {dor.area_dor_n2}, {dor.area_dor_n3}], intensidade={dor.intensidade_dor}")
            
            # 3. HUMOR (escalas de 0-10)
            humor = Humor(
                user_id=user.id,
                date=data_str,
                joy_level=random.randint(4, 10),
                sadness_level=random.randint(0, 5),
                anxiety_level=random.randint(0, 6),
                stress_level=random.randint(0, 7),
                calm_level=random.randint(4, 10)
            )
            session.add(humor)
            print(f"   😊 Humor: alegria={humor.joy_level}, tristeza={humor.sadness_level}, ansiedade={humor.anxiety_level}")
            
            # 4. SONO (6-9 horas)
            horas_sono = random.randint(6, 9)
            minutos_sono = random.randint(0, 59)
            total_minutos = horas_sono * 60 + minutos_sono
            
            # Horários realistas
            hora_dormir = random.randint(22, 23)
            minuto_dormir = random.randint(0, 59)
            
            # Calcular hora de acordar
            minutos_total_desde_meia_noite = (hora_dormir * 60 + minuto_dormir + total_minutos) % (24 * 60)
            hora_acordar = minutos_total_desde_meia_noite // 60
            minuto_acordar = minutos_total_desde_meia_noite % 60
            
            sono = Sono(
                user_id=user.id,
                date=data_str,
                sleep_time=f"{hora_dormir:02d}:{minuto_dormir:02d}",
                wake_time=f"{hora_acordar:02d}:{minuto_acordar:02d}",
                total_sleep_time_minutes=total_minutos,
                sleep_quality=random.randint(5, 10)  # 0-10
            )
            session.add(sono)
            print(f"   😴 Sono: {sono.sleep_time} → {sono.wake_time} ({total_minutos}min), qualidade={sono.sleep_quality}")
            
            # 5. TREINO (nem todos os dias tem treino)
            # Vamos fazer treino em 4-5 dias da semana
            if random.random() > 0.3:  # 70% de chance de treinar
                treino = Treino(
                    user_id=user.id,
                    date=data_str,
                    tipo_treino=random.choice(tipos_treino),
                    duracao_minutos=random.randint(60, 180)
                )
                session.add(treino)
                print(f"   🏋️  Treino: {treino.tipo_treino} - {treino.duracao_minutos} minutos")
            else:
                print(f"   🏋️  Treino: (descanso)")
            
            print()
        
        # Commit de todos os dados
        session.commit()
        print("✅ Todos os dados foram inseridos com sucesso!")
        
        # Estatísticas
        print("\n📈 RESUMO:")
        total_agua = session.exec(
            select(Agua).where(Agua.user_id == user.id)
        ).all()
        total_treinos = session.exec(
            select(Treino).where(Treino.user_id == user.id)
        ).all()
        
        print(f"   💧 Total de registros de água: {len(total_agua)}")
        print(f"   😣 Total de registros de dor: 7")
        print(f"   😊 Total de registros de humor: 7")
        print(f"   😴 Total de registros de sono: 7")
        print(f"   🏋️  Total de treinos: {len(total_treinos)}")

if __name__ == "__main__":
    email_usuario = "b@b.com"
    print("="*60)
    print(f"🚀 Inserindo dados para: {email_usuario}")
    print("="*60 + "\n")
    
    inserir_dados_7_dias(email_usuario)
    
    print("\n" + "="*60)
    print("✅ Processo concluído!")
    print("="*60)


