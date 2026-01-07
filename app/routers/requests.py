from fastapi import APIRouter, Depends, HTTPException, status, Header
from app.schemas import AguaRequest, LesaoRead, LesaoRequest, LesaoResponse, LesaoData, DorRequest, HumorRequest, SonoRequest, TreinoRequest, DadosUsuarioResponse, UserProfileResponse
from app.auth_utils import decode_token
from app.database import get_session
from sqlmodel import Session, select
from app.models import Lesao, User, Engajamento
from typing import Optional, List
from app.models import Agua, Dor, Humor, Sono, Treino
from datetime import datetime, timedelta, date
from app.engajamento_utils import calcula_indice_engajamento

router = APIRouter(prefix="/api", tags=["Requests"])

def validar_token(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Token ausente ou mal formatado")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_token(token)
        return payload
    except Exception:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Token inválido ou expirado")

@router.post("/agua/")
def post_agua(data: AguaRequest, user=Depends(validar_token), session: Session = Depends(get_session)):
    from sqlmodel import select
    from app.models import User
    # O payload do token está em 'user', que contém o email em 'sub'
    email = user.get('sub')
    usuario = session.exec(select(User).where(User.email == email)).first()
    if not usuario:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")
    user_id = usuario.id
    if user_id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="ID do usuário não encontrado")
    print("Recebido no endpoint /api/agua/:", data)

    # Usa a data do servidor em vez da data enviada pelo cliente
    data_servidor = datetime.now().strftime("%Y-%m-%d")

    try:
        # Verifica se já existe registro para o mesmo user_id e date
        agua_existente = session.exec(
            select(Agua).where((Agua.user_id == user_id) & (Agua.date == data_servidor))
        ).first()
        if agua_existente:
            # Soma a quantidade de água
            agua_existente.water_consumed += data.water_consumed
            session.add(agua_existente)
            session.commit()
            session.refresh(agua_existente)
            print("Registro atualizado com id:", agua_existente.id)
            return {"success": True, "message": "Água somada com sucesso", "id": agua_existente.id, "total_water": agua_existente.water_consumed}
        else:
            agua = Agua(
                user_id=user_id,
                date=data_servidor,
                water_consumed=data.water_consumed
            )
            session.add(agua)
            session.commit()
            session.refresh(agua)
            print("Registro salvo com id:", agua.id)
            return {"success": True, "message": "Água registrada com sucesso", "id": agua.id, "total_water": agua.water_consumed}
    except Exception as e:
        print("ERRO AO SALVAR NO BANCO:", e)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/dor/")
def post_dor(data: DorRequest, user=Depends(validar_token), session: Session = Depends(get_session)):
    from sqlmodel import select
    from app.models import User, Dor
    email = user.get('sub')
    usuario = session.exec(select(User).where(User.email == email)).first()
    if not usuario or usuario.id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")
    user_id = usuario.id

    # Usa a data do servidor em vez da data enviada pelo cliente
    data_servidor = datetime.now().strftime("%Y-%m-%d")

    try:
        dor_existente = session.exec(
            select(Dor).where((Dor.user_id == user_id) & (Dor.date == data_servidor))
        ).first()
        if dor_existente:
            dor_existente.area_dor_n1 = data.area_dor_n1
            dor_existente.area_dor_n2 = data.area_dor_n2
            dor_existente.area_dor_n3 = data.area_dor_n3
            dor_existente.intensidade_dor = data.intensidade_dor
            session.add(dor_existente)
            session.commit()
            session.refresh(dor_existente)
            return {"success": True, "message": "Dor atualizada com sucesso", "id": dor_existente.id, "data": dor_existente.model_dump()}
        else:
            dor = Dor(
                user_id=user_id,
                date=data_servidor,
                area_dor_n1=data.area_dor_n1,
                area_dor_n2=data.area_dor_n2,
                area_dor_n3=data.area_dor_n3,
                intensidade_dor=data.intensidade_dor
            )
            session.add(dor)
            session.commit()
            session.refresh(dor)
            return {"success": True, "message": "Dor registrada com sucesso", "id": dor.id, "data": dor.model_dump()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/humor/")
def post_humor(data: HumorRequest, user=Depends(validar_token), session: Session = Depends(get_session)):
    from sqlmodel import select
    from app.models import User, Humor
    email = user.get('sub')
    usuario = session.exec(select(User).where(User.email == email)).first()
    if not usuario or usuario.id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")
    user_id = usuario.id

    # Usa a data do servidor em vez da data enviada pelo cliente
    data_servidor = datetime.now().strftime("%Y-%m-%d")

    try:
        humor_existente = session.exec(
            select(Humor).where((Humor.user_id == user_id) & (Humor.date == data_servidor))
        ).first()
        if humor_existente:
            humor_existente.joy_level = data.joy_level
            humor_existente.sadness_level = data.sadness_level
            humor_existente.anxiety_level = data.anxiety_level
            humor_existente.stress_level = data.stress_level
            humor_existente.calm_level = data.calm_level
            session.add(humor_existente)
            session.commit()
            session.refresh(humor_existente)
            return {"success": True, "message": "Humor atualizado com sucesso", "id": humor_existente.id, "data": humor_existente.model_dump()}
        else:
            humor = Humor(
                user_id=user_id,
                date=data_servidor,
                joy_level=data.joy_level,
                sadness_level=data.sadness_level,
                anxiety_level=data.anxiety_level,
                stress_level=data.stress_level,
                calm_level=data.calm_level
            )
            session.add(humor)
            session.commit()
            session.refresh(humor)
            return {"success": True, "message": "Humor registrado com sucesso", "id": humor.id, "data": humor.model_dump()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sono/")
def post_sono(data: SonoRequest, user=Depends(validar_token), session: Session = Depends(get_session)):
    from sqlmodel import select
    from app.models import User, Sono
    email = user.get('sub')
    usuario = session.exec(select(User).where(User.email == email)).first()
    if not usuario or usuario.id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")
    user_id = usuario.id

    # Usa a data do servidor em vez da data enviada pelo cliente
    data_servidor = datetime.now().strftime("%Y-%m-%d")

    try:
        sono_existente = session.exec(
            select(Sono).where((Sono.user_id == user_id) & (Sono.date == data_servidor))
        ).first()
        if sono_existente:
            sono_existente.sleep_time = data.sleep_time
            sono_existente.wake_time = data.wake_time
            sono_existente.total_sleep_time_minutes = data.total_sleep_time_minutes
            sono_existente.sleep_quality = data.sleep_quality
            session.add(sono_existente)
            session.commit()
            session.refresh(sono_existente)
            return {"success": True, "message": "Sono atualizado com sucesso", "id": sono_existente.id, "data": sono_existente.model_dump()}
        else:
            sono = Sono(
                user_id=user_id,
                date=data_servidor,
                sleep_time=data.sleep_time,
                wake_time=data.wake_time,
                total_sleep_time_minutes=data.total_sleep_time_minutes,
                sleep_quality=data.sleep_quality
            )
            session.add(sono)
            session.commit()
            session.refresh(sono)
            return {"success": True, "message": "Sono registrado com sucesso", "id": sono.id, "data": sono.model_dump()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/treino/")
def post_treino(data: TreinoRequest, user=Depends(validar_token), session: Session = Depends(get_session)):
    from sqlmodel import select
    from app.models import User, Treino
    email = user.get('sub')
    usuario = session.exec(select(User).where(User.email == email)).first()
    if not usuario or usuario.id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")
    user_id = usuario.id

    # Usa a data do servidor em vez da data enviada pelo cliente
    data_servidor = datetime.now().strftime("%Y-%m-%d")

    try:
        treino_existente = session.exec(
            select(Treino).where((Treino.user_id == user_id) & (Treino.date == data_servidor))
        ).first()
        if treino_existente:
            treino_existente.tipo_treino = data.tipo_treino
            treino_existente.duracao_minutos = data.duracao_minutos
            session.add(treino_existente)
            session.commit()
            session.refresh(treino_existente)
            return {"success": True, "message": "Treino atualizado com sucesso", "id": treino_existente.id, "data": treino_existente.model_dump()}
        else:
            treino = Treino(
                user_id=user_id,
                date=data_servidor,
                tipo_treino=data.tipo_treino,
                duracao_minutos=data.duracao_minutos
            )
            session.add(treino)
            session.commit()
            session.refresh(treino)
            return {"success": True, "message": "Treino registrado com sucesso", "id": treino.id, "data": treino.model_dump()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/lesoes", response_model=LesaoResponse)
def create_lesao(data: LesaoRequest, user=Depends(validar_token), session: Session = Depends(get_session)):
    email = user.get('sub')
    usuario = session.exec(select(User).where(User.email == email)).first()
    if not usuario or usuario.id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")

    # Prepara dados da lesão
    lesao_data = data.model_dump()

    # ⚠️ SEGURANÇA: Força o user_id a ser o do token autenticado
    lesao_data['user_id'] = usuario.id

    # Se massa/altura não foram fornecidas, usa as do usuário
    if lesao_data.get('massa') is None:
        lesao_data['massa'] = usuario.peso
    if lesao_data.get('altura') is None:
        lesao_data['altura'] = usuario.altura

    # Se massa/altura foram fornecidas, atualiza o usuário
    if data.massa is not None:
        usuario.peso = data.massa
    if data.altura is not None:
        usuario.altura = data.altura
    if data.massa is not None or data.altura is not None:
        usuario.weight_height_last_update = datetime.now()
        session.add(usuario)

    # Cria a lesão
    lesao = Lesao(**lesao_data)
    session.add(lesao)
    session.commit()
    session.refresh(lesao)

    # Calcula o engajamento automaticamente baseado nos dados da lesão
    try:
        # Extrai dados relevantes (novo formato)
        freq = (
            data.freq_escalada_tradicional_brasileira
            if data.freq_escalada_tradicional_brasileira is not None
            else data.frequencia_semanal
        )
        horas = (
            data.horas_escalada_tradicional_brasileira
            if data.horas_escalada_tradicional_brasileira is not None
            else data.horas_semanais
        )
        grau_red = (
            data.grau_escalada_brasileira_redpoint
            if data.grau_escalada_brasileira_redpoint is not None
            else data.grau_escalada
        )
        grau_ons = (
            data.grau_escalada_brasileira_on_sight
            if data.grau_escalada_brasileira_on_sight is not None
            else data.grau_escalada
        )
        tempo_meses = (
            data.tempo_escalada_meses
            if data.tempo_escalada_meses is not None
            else data.tempo_pratica_meses
        )

        user_data = {
            'freq_escalada_tradicional_brasileira': freq,
            'horas_escalada_tradicional_brasileira': horas,
            'grau_escalada_brasileira_redpoint': grau_red,
            'grau_escalada_brasileira_on_sight': grau_ons,
            'tempo_escalada_meses': tempo_meses,
        }

        # Calcula o índice de engajamento
        resultado_engajamento = calcula_indice_engajamento(user_data)

        # Salva o engajamento no banco de dados (novos campos)
        engajamento = Engajamento(
            user_id=usuario.id,  # ✅ Usa ID do usuário autenticado
            freq_escalada_tradicional_brasileira=freq,
            horas_escalada_tradicional_brasileira=horas,
            grau_escalada_brasileira_redpoint=grau_red,
            grau_escalada_brasileira_onsight=grau_ons,
            tempo_escalada_meses=tempo_meses,
            score_equal_weights=resultado_engajamento["score_equal_weights"],
            score_ie_weights=resultado_engajamento["score_ie_weights"],
            weights_ie=resultado_engajamento["weights_ie"]
        )

        session.add(engajamento)
        session.commit()

        print(f"Engajamento calculado automaticamente para usuário {usuario.id}: Score IE = {resultado_engajamento['score_ie_weights']:.3f}")

    except Exception as e:
        print(f"Erro ao calcular engajamento automaticamente: {e}")
        # Não falha a criação da lesão se o cálculo de engajamento falhar

    # Calcula a previsão de tempo de afastamento automaticamente
    try:
        from app.lesao_utils import predict_afastamento_by_lesao_id
        previsao = predict_afastamento_by_lesao_id(lesao.id, session)

        # Salva a previsão na lesão
        lesao.tempo_afastamento_meses = previsao.get('tempo_afastamento_meses')
        lesao.intervalo_confianca_min = previsao.get('intervalo_confianca_min')
        lesao.intervalo_confianca_max = previsao.get('intervalo_confianca_max')
        session.add(lesao)
        session.commit()
        session.refresh(lesao)

        print(f"Previsão calculada automaticamente para lesão {lesao.id}: {previsao.get('tempo_afastamento_meses')} meses")
    except Exception as e:
        print(f"Erro ao calcular previsão automaticamente: {e}")
        # Não falha a criação da lesão se o cálculo de previsão falhar

    # Monta resposta explicitamente para evitar problemas com model_dump
    lesao_data = LesaoData(
        id=lesao.id,
        user_id=lesao.user_id,
        area_lesao_n1=lesao.area_lesao_n1,
        area_lesao_n2=lesao.area_lesao_n2,
        area_lesao_n3=lesao.area_lesao_n3,
        massa=lesao.massa,
        altura=lesao.altura,
        grau_escalada=lesao.grau_escalada,
        tempo_pratica_meses=lesao.tempo_pratica_meses,
        frequencia_semanal=lesao.frequencia_semanal,
        horas_semanais=lesao.horas_semanais,
        lesoes_previas=lesao.lesoes_previas,
        reincidencia=lesao.reincidencia,
        buscou_atendimento=lesao.buscou_atendimento,
        profissional_atendimento=lesao.profissional_atendimento,
        diagnostico=lesao.diagnostico,
        profissional_tratamento=lesao.profissional_tratamento,
        modalidade_praticada=lesao.modalidade_praticada,
        data_inicio=lesao.data_inicio,
        data_conclusao=lesao.data_conclusao,
        tempo_afastamento_meses=lesao.tempo_afastamento_meses,
        intervalo_confianca_min=lesao.intervalo_confianca_min,
        intervalo_confianca_max=lesao.intervalo_confianca_max,
        created_at=(
            lesao.created_at.isoformat() if hasattr(lesao.created_at, "isoformat") else str(lesao.created_at)
        ) if lesao.created_at else None,
        updated_at=(
            lesao.updated_at.isoformat() if hasattr(lesao.updated_at, "isoformat") else str(lesao.updated_at)
        ) if lesao.updated_at else None,
    )
    return LesaoResponse(success=True, data=lesao_data)

# @router.get("v1/lesoes/user/{user_id}", response_model=LesaoResponse)
# def get_user_lesoes_antigo(user_id: int, user=Depends(validar_token), session: Session = Depends(get_session)):
#     email = user.get('sub')
#     usuario = session.exec(select(User).where(User.email == email)).first()
#     if not usuario or usuario.id is None:
#         raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")

#     lesoes = session.exec(select(Lesao).where(Lesao.user_id == usuario.id)).all()
#     return LesaoResponse(success=True, lesoes=lesoes)

@router.get("/lesoes/user", response_model=LesaoResponse)
def get_user_lesoes_from_token(user=Depends(validar_token), session: Session = Depends(get_session)):
    """Retorna lesões do usuário autenticado (do JWT token)"""
    try:
        email = user.get('sub')
        usuario = session.exec(select(User).where(User.email == email)).first()
        if not usuario or usuario.id is None:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")

        lesoes = session.exec(select(Lesao).where(Lesao.user_id == usuario.id)).all()

        # Converte para LesaoData explicitamente
        lesoes_list = []
        for lesao in lesoes:
            # Se a lesão não tem massa/altura, usa as do usuário
            massa = lesao.massa if lesao.massa is not None else usuario.peso
            altura = lesao.altura if lesao.altura is not None else usuario.altura

            lesao_dict = {
                "id": lesao.id,
                "user_id": lesao.user_id,
                "area_lesao_n1": lesao.area_lesao_n1 or 0,
                "area_lesao_n2": lesao.area_lesao_n2 or 0,
                "area_lesao_n3": lesao.area_lesao_n3 or 0,
                "massa": massa,
                "altura": altura,
                "grau_escalada": lesao.grau_escalada or 0,
                "tempo_pratica_meses": lesao.tempo_pratica_meses or 0,
                "frequencia_semanal": lesao.frequencia_semanal or 0,
                "horas_semanais": lesao.horas_semanais or 0,
                "lesoes_previas": lesao.lesoes_previas or 0,
                "reincidencia": lesao.reincidencia if lesao.reincidencia is not None else False,
                "buscou_atendimento": lesao.buscou_atendimento if lesao.buscou_atendimento is not None else False,
                "profissional_atendimento": lesao.profissional_atendimento or 0,
                "diagnostico": lesao.diagnostico or 0,
                "profissional_tratamento": lesao.profissional_tratamento or 0,
                "modalidade_praticada": lesao.modalidade_praticada or 0,
                "data_inicio": lesao.data_inicio.isoformat() if lesao.data_inicio else None,
                "data_conclusao": lesao.data_conclusao.isoformat() if lesao.data_conclusao else None,
                "tempo_afastamento_meses": lesao.tempo_afastamento_meses,
                "intervalo_confianca_min": lesao.intervalo_confianca_min,
                "intervalo_confianca_max": lesao.intervalo_confianca_max,
                "created_at": lesao.created_at.isoformat() if lesao.created_at else None,
                "updated_at": lesao.updated_at.isoformat() if lesao.updated_at else None
            }
            lesoes_list.append(lesao_dict)

        return LesaoResponse(
            success=True,
            lesoes=lesoes_list
        )

    except Exception as e:
        return LesaoResponse(success=False, message=str(e))

# Rota alternativa para compatibilidade (singular)
@router.get("/lesao/user/{user_id}", response_model=LesaoResponse)
def get_user_lesoes_singular(user_id: int, user=Depends(validar_token), session: Session = Depends(get_session)):
    """Rota alternativa para compatibilidade com /lesao/user/{user_id}"""
    email = user.get('sub')
    usuario = session.exec(select(User).where(User.email == email)).first()
    if not usuario or usuario.id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")

    # Verifica se o user_id do token corresponde ao user_id da URL
    if usuario.id != user_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Não autorizado a acessar lesões de outro usuário")

    # Usa a mesma lógica do get_user_lesoes_from_token
    return get_user_lesoes_from_token(user, session)

@router.put("/lesoes/{id}", response_model=LesaoResponse)
async def update_lesao(id: int, data: LesaoRequest, session: Session = Depends(get_session), user=Depends(validar_token)):
    email = user.get('sub')
    usuario = session.exec(select(User).where(User.email == email)).first()
    if not usuario or usuario.id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")

    lesao = session.get(Lesao, id)
    if not lesao:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Lesão não encontrada")

    # Verifica se a lesão pertence ao usuário do token
    if lesao.user_id != usuario.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Não autorizado a modificar lesão de outro usuário")

    # Prepara dados para atualização
    lesao_data = data.dict(exclude_unset=True)

    # ⚠️ SEGURANÇA: Garante que o user_id não pode ser modificado
    lesao_data['user_id'] = usuario.id

    # Se massa/altura não foram fornecidas, usa as do usuário
    if lesao_data.get('massa') is None:
        lesao_data['massa'] = usuario.peso
    if lesao_data.get('altura') is None:
        lesao_data['altura'] = usuario.altura

    # Se massa/altura foram fornecidas, atualiza o usuário
    if data.massa is not None:
        usuario.peso = data.massa
    if data.altura is not None:
        usuario.altura = data.altura
    if data.massa is not None or data.altura is not None:
        usuario.weight_height_last_update = datetime.now()
        session.add(usuario)

    # Atualiza a lesão
    for key, value in lesao_data.items():
        setattr(lesao, key, value)
    lesao.updated_at = datetime.now()
    session.add(lesao)
    session.commit()
    session.refresh(lesao)

    # Recalcula o engajamento automaticamente após atualizar a lesão
    try:
        # Extrai dados relevantes para o cálculo de engajamento (novos campos)
        tempo_meses = (
            data.tempo_escalada_meses
            if getattr(data, 'tempo_escalada_meses', None) is not None
            else data.tempo_pratica_meses
        )
        user_data = {
            'freq_escalada_tradicional_brasileira': data.frequencia_semanal,
            'horas_escalada_tradicional_brasileira': data.horas_semanais,
            'grau_escalada_brasileira_redpoint': data.grau_escalada,
            'grau_escalada_brasileira_on_sight': data.grau_escalada,
            'tempo_escalada_meses': tempo_meses,
        }

        # Calcula o índice de engajamento
        resultado_engajamento = calcula_indice_engajamento(user_data)

        # Salva o engajamento no banco de dados (novos campos)
        engajamento = Engajamento(
            user_id=usuario.id,  # ✅ Usa ID do usuário autenticado
            freq_escalada_tradicional_brasileira=data.frequencia_semanal,
            horas_escalada_tradicional_brasileira=data.horas_semanais,
            grau_escalada_brasileira_redpoint=data.grau_escalada,
            grau_escalada_brasileira_onsight=data.grau_escalada,
            tempo_escalada_meses=tempo_meses,
            score_equal_weights=resultado_engajamento["score_equal_weights"],
            score_ie_weights=resultado_engajamento["score_ie_weights"],
            weights_ie=resultado_engajamento["weights_ie"]
        )

        session.add(engajamento)
        session.commit()

        print(f"Engajamento recalculado automaticamente para usuário {usuario.id}: Score IE = {resultado_engajamento['score_ie_weights']:.3f}")

    except Exception as e:
        print(f"Erro ao recalcular engajamento automaticamente: {e}")
        # Não falha a atualização da lesão se o cálculo de engajamento falhar

    # Recalcula a previsão de tempo de afastamento após atualizar a lesão
    try:
        from app.lesao_utils import predict_afastamento_by_lesao_id
        previsao = predict_afastamento_by_lesao_id(lesao.id, session)

        # Atualiza a previsão na lesão
        lesao.tempo_afastamento_meses = previsao.get('tempo_afastamento_meses')
        lesao.intervalo_confianca_min = previsao.get('intervalo_confianca_min')
        lesao.intervalo_confianca_max = previsao.get('intervalo_confianca_max')
        lesao.updated_at = datetime.now()
        session.add(lesao)
        session.commit()
        session.refresh(lesao)

        print(f"Previsão recalculada automaticamente para lesão {lesao.id}: {previsao.get('tempo_afastamento_meses')} meses")
    except Exception as e:
        print(f"Erro ao recalcular previsão automaticamente: {e}")
        # Não falha a atualização da lesão se o cálculo de previsão falhar

    lesao_dict = {
        "id": lesao.id,
        "user_id": lesao.user_id,
        "area_lesao_n1": lesao.area_lesao_n1,
        "area_lesao_n2": lesao.area_lesao_n2,
        "area_lesao_n3": lesao.area_lesao_n3,
        "massa": lesao.massa,
        "altura": lesao.altura,
        "grau_escalada": lesao.grau_escalada,
        "tempo_pratica_meses": lesao.tempo_pratica_meses,
        "frequencia_semanal": lesao.frequencia_semanal,
        "horas_semanais": lesao.horas_semanais,
        "lesoes_previas": lesao.lesoes_previas,
        "reincidencia": lesao.reincidencia,
        "buscou_atendimento": lesao.buscou_atendimento,
        "profissional_atendimento": lesao.profissional_atendimento,
        "diagnostico": lesao.diagnostico,
        "profissional_tratamento": lesao.profissional_tratamento,
        "modalidade_praticada": lesao.modalidade_praticada,
        "data_inicio": lesao.data_inicio,
        "data_conclusao": lesao.data_conclusao,
        "tempo_afastamento_meses": lesao.tempo_afastamento_meses,
        "intervalo_confianca_min": lesao.intervalo_confianca_min,
        "intervalo_confianca_max": lesao.intervalo_confianca_max,
        "created_at": lesao.created_at.isoformat() if lesao.created_at else None,
        "updated_at": lesao.updated_at.isoformat() if lesao.updated_at else None
    }

    return LesaoResponse(
        success=True,
        data=LesaoRead.model_validate(lesao_dict)
    )


@router.patch("/lesoes/{id}/concluir", response_model=LesaoResponse)
def concluir_lesao(id: int, session: Session = Depends(get_session), user=Depends(validar_token)):
    """
    Marca uma lesão como recuperada, definindo a data de conclusão para hoje.
    Se a data_conclusao já estiver preenchida, significa que a lesão já foi concluída.
    """
    email = user.get('sub')
    usuario = session.exec(select(User).where(User.email == email)).first()
    if not usuario or usuario.id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")

    lesao = session.get(Lesao, id)
    if not lesao:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Lesão não encontrada")

    # Verifica se a lesão pertence ao usuário do token
    if lesao.user_id != usuario.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Não autorizado a modificar lesão de outro usuário")

    # Verifica se a lesão já foi concluída
    if lesao.data_conclusao is not None:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            detail="Lesão já foi concluída anteriormente"
        )

    # Marca a lesão como recuperada
    lesao.data_conclusao = date.today()
    lesao.updated_at = datetime.now()
    session.add(lesao)
    session.commit()
    session.refresh(lesao)

    # Monta a resposta
    lesao_dict = {
        "id": lesao.id,
        "user_id": lesao.user_id,
        "area_lesao_n1": lesao.area_lesao_n1,
        "area_lesao_n2": lesao.area_lesao_n2,
        "area_lesao_n3": lesao.area_lesao_n3,
        "massa": lesao.massa,
        "altura": lesao.altura,
        "grau_escalada": lesao.grau_escalada,
        "tempo_pratica_meses": lesao.tempo_pratica_meses,
        "frequencia_semanal": lesao.frequencia_semanal,
        "horas_semanais": lesao.horas_semanais,
        "lesoes_previas": lesao.lesoes_previas,
        "reincidencia": lesao.reincidencia,
        "buscou_atendimento": lesao.buscou_atendimento,
        "profissional_atendimento": lesao.profissional_atendimento,
        "diagnostico": lesao.diagnostico,
        "profissional_tratamento": lesao.profissional_tratamento,
        "modalidade_praticada": lesao.modalidade_praticada,
        "data_inicio": lesao.data_inicio,
        "data_conclusao": lesao.data_conclusao,
        "tempo_afastamento_meses": lesao.tempo_afastamento_meses,
        "intervalo_confianca_min": lesao.intervalo_confianca_min,
        "intervalo_confianca_max": lesao.intervalo_confianca_max,
        "created_at": lesao.created_at.isoformat() if lesao.created_at else None,
        "updated_at": lesao.updated_at.isoformat() if lesao.updated_at else None
    }

    return LesaoResponse(
        success=True,
        message="Lesão marcada como recuperada com sucesso",
        data=LesaoRead.model_validate(lesao_dict)
    )


@router.delete("/lesoes/{id}", response_model=LesaoResponse)
def delete_lesao(id: int, session: Session = Depends(get_session), user=Depends(validar_token)):
    """
    Exclui uma lesão do banco de dados.
    Apenas o dono da lesão pode excluí-la.
    Também exclui os registros de engajamento relacionados.
    """
    email = user.get('sub')
    usuario = session.exec(select(User).where(User.email == email)).first()
    if not usuario or usuario.id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")

    lesao = session.get(Lesao, id)
    if not lesao:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Lesão não encontrada")

    # Verifica se a lesão pertence ao usuário do token
    if lesao.user_id != usuario.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Não autorizado a excluir lesão de outro usuário")

    # Exclui os registros de engajamento relacionados à lesão
    engajamentos = session.exec(select(Engajamento).where(Engajamento.lesao_id == id)).all()
    for engajamento in engajamentos:
        session.delete(engajamento)

    # Exclui a lesão
    session.delete(lesao)
    session.commit()

    return LesaoResponse(
        success=True,
        message="Lesão excluída com sucesso"
    )


@router.get("/dados-usuario/{dias}", response_model=DadosUsuarioResponse)
def get_dados_usuario_ultimos_dias(dias: int, user=Depends(validar_token), session: Session = Depends(get_session)):
    """
    Retorna todos os dados de água, humor, dores, sono e treinos dos últimos X dias de um usuário.
    O número de dias é passado como parâmetro na URL.
    """
    # Validação do número de dias
    if dias <= 0 or dias > 365:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Número de dias deve estar entre 1 e 365")

    # Obtém o usuário do token
    email = user.get('sub')
    usuario = session.exec(select(User).where(User.email == email)).first()
    if not usuario or usuario.id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")

    user_id = usuario.id

    # Calcula as datas de início e fim
    data_fim = datetime.now().date()
    data_inicio = data_fim - timedelta(days=dias-1)

    # Converte para string no formato YYYY-MM-DD
    data_inicio_str = data_inicio.strftime("%Y-%m-%d")
    data_fim_str = data_fim.strftime("%Y-%m-%d")

    try:
        # Busca dados de água
        agua_query = select(Agua).where(
            (Agua.user_id == user_id) &
            (Agua.date >= data_inicio_str) &
            (Agua.date <= data_fim_str)
        ).order_by(Agua.date.desc())
        agua_data = session.exec(agua_query).all()

        # Busca dados de dores
        dores_query = select(Dor).where(
            (Dor.user_id == user_id) &
            (Dor.date >= data_inicio_str) &
            (Dor.date <= data_fim_str)
        ).order_by(Dor.date.desc())
        dores_data = session.exec(dores_query).all()

        # Busca dados de humor
        humor_query = select(Humor).where(
            (Humor.user_id == user_id) &
            (Humor.date >= data_inicio_str) &
            (Humor.date <= data_fim_str)
        ).order_by(Humor.date.desc())
        humor_data = session.exec(humor_query).all()

        # Busca dados de sono
        sono_query = select(Sono).where(
            (Sono.user_id == user_id) &
            (Sono.date >= data_inicio_str) &
            (Sono.date <= data_fim_str)
        ).order_by(Sono.date.desc())
        sono_data = session.exec(sono_query).all()

        # Busca dados de treinos
        treinos_query = select(Treino).where(
            (Treino.user_id == user_id) &
            (Treino.date >= data_inicio_str) &
            (Treino.date <= data_fim_str)
        ).order_by(Treino.date.desc())
        treinos_data = session.exec(treinos_query).all()

        # Converte os dados para os schemas de resposta
        agua_response = [AguaRequest(**agua.model_dump()) for agua in agua_data]
        dores_response = [DorRequest(**dor.model_dump()) for dor in dores_data]
        humor_response = [HumorRequest(**humor.model_dump()) for humor in humor_data]
        sono_response = [SonoRequest(**sono.model_dump()) for sono in sono_data]
        treinos_response = [TreinoRequest(**treino.model_dump()) for treino in treinos_data]

        return DadosUsuarioResponse(
            agua=agua_response,
            dores=dores_response,
            humor=humor_response,
            sono=sono_response,
            treinos=treinos_response,
            periodo_dias=dias,
            data_inicio=data_inicio_str,
            data_fim=data_fim_str
        )

    except Exception as e:
        print(f"Erro ao buscar dados do usuário: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}")

@router.get("/user/profile", response_model=UserProfileResponse)
def get_user_profile(user=Depends(validar_token), session: Session = Depends(get_session)):
    """
    Retorna os dados do perfil do usuário baseado no token de autenticação.
    """
    try:
        # Obtém o email do token
        email = user.get('sub')
        if not email:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Token inválido")

        # Busca o usuário no banco de dados
        usuario = session.exec(select(User).where(User.email == email)).first()
        if not usuario:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado")

        # Converte as datas para string se existirem
        birth_date_str = None
        if usuario.birth_date:
            birth_date_str = usuario.birth_date.isoformat()

        weight_height_update_str = None
        if usuario.weight_height_last_update:
            weight_height_update_str = usuario.weight_height_last_update.isoformat()

        created_at_str = None
        if usuario.created_at:
            created_at_str = usuario.created_at.isoformat()

        updated_at_str = None
        if usuario.updated_at:
            updated_at_str = usuario.updated_at.isoformat()

        # Retorna os dados do usuário
        return UserProfileResponse(
            id=usuario.id,
            email=usuario.email,
            name=usuario.name,
            last_name=usuario.last_name,
            birth_date=birth_date_str,
            celular=usuario.celular,
            sexo=usuario.sexo,
            gender=usuario.gender,
            peso=usuario.peso,
            altura=usuario.altura,
            grau_escalada_redpoint=usuario.grau_escalada_redpoint,
            grau_escalada_onsight=usuario.grau_escalada_onsight,
            grau_escalada_boulder=usuario.grau_escalada_boulder,
            weight_height_last_update=weight_height_update_str,
            created_at=created_at_str,
            updated_at=updated_at_str
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"Erro ao buscar perfil do usuário: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}")