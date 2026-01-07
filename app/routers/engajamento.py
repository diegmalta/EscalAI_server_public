from fastapi import APIRouter, HTTPException, Depends, Header
from sqlmodel import Session, select
from typing import List, Optional
import numpy as np
import json
from datetime import datetime
from app.lesao_utils import predict_afastamento_time, retrain_model_with_new_data
import pickle
from pathlib import Path
from app.database import get_session
from app.models import User, Lesao, Engajamento
from app.schemas import (
    EngajamentoRequest,
    EngajamentoResponse,
    PrevisaoAfastamentoRequest,
    PrevisaoAfastamentoResponse,
    EngajamentoRead,
    EngajamentoHistoricoResponse
)
from app.engajamento_utils import calcula_indice_engajamento
from app.auth_utils import decode_token

router = APIRouter(prefix="/engajamento", tags=["Engajamento"])

def validar_token(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token ausente ou mal formatado")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_token(token)
        return payload
    except Exception:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado")

@router.post("/calcular", response_model=EngajamentoResponse)
async def calcular_engajamento(
    request: EngajamentoRequest,
    session: Session = Depends(get_session),
    user=Depends(validar_token)
):
    """
    Calcula o índice de engajamento do usuário e salva no banco de dados.
    """
    try:
        # ⚠️ SEGURANÇA: Obtém ID do usuário autenticado do token
        email = user.get('sub')
        user_obj = session.exec(select(User).where(User.email == email)).first()
        if not user_obj:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")

        # Converte os dados para dicionário (novo formato)
        user_data = {
            'freq_escalada_tradicional_brasileira': request.freq_escalada_tradicional_brasileira,
            'horas_escalada_tradicional_brasileira': request.horas_escalada_tradicional_brasileira,
            'grau_escalada_brasileira_redpoint': request.grau_escalada_brasileira_redpoint,
            'grau_escalada_brasileira_on_sight': request.grau_escalada_brasileira_on_sight,
            'tempo_escalada_meses': request.tempo_escalada_meses,
        }

        # Calcula o índice de engajamento
        resultado = calcula_indice_engajamento(user_data)

        # Determina a mensagem baseada no score
        score_ie = resultado["score_ie_weights"]
        if score_ie >= 0.8:
            message = "Excelente nível de engajamento! Continue assim!"
        elif score_ie >= 0.6:
            message = "Bom nível de engajamento. Há espaço para melhorias."
        elif score_ie >= 0.4:
            message = "Engajamento moderado. Considere aumentar a frequência de treinos."
        else:
            message = "Engajamento baixo. Recomenda-se aumentar a prática de escalada."

        # Salva o engajamento no banco de dados (novas colunas)
        engajamento = Engajamento(
            user_id=user_obj.id,  # ✅ Usa ID do usuário autenticado
            freq_escalada_tradicional_brasileira=request.freq_escalada_tradicional_brasileira,
            horas_escalada_tradicional_brasileira=request.horas_escalada_tradicional_brasileira,
            grau_escalada_brasileira_redpoint=request.grau_escalada_brasileira_redpoint,
            grau_escalada_brasileira_onsight=request.grau_escalada_brasileira_on_sight,
            tempo_escalada_meses=request.tempo_escalada_meses,
            score_equal_weights=resultado["score_equal_weights"],
            score_ie_weights=resultado["score_ie_weights"],
            weights_ie=resultado["weights_ie"]
        )

        session.add(engajamento)
        session.commit()
        session.refresh(engajamento)

        return EngajamentoResponse(
            user_id=user_obj.id,  # ✅ Usa ID do usuário autenticado
            score_equal_weights=resultado["score_equal_weights"],
            score_ie_weights=resultado["score_ie_weights"],
            weights_ie=resultado["weights_ie"],
            message=message
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao calcular engajamento: {str(e)}")

@router.get("/historico/{user_id}", response_model=EngajamentoHistoricoResponse)
async def obter_historico_engajamento(
    user_id: int,
    session: Session = Depends(get_session),
    user=Depends(validar_token)
):
    """
    Obtém o histórico de engajamento do usuário.
    """
    try:
        # Verifica se o usuário existe
        user_obj = session.exec(select(User).where(User.id == user_id)).first()
        if not user_obj:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")

        # Busca engajamentos do usuário ordenados por data de criação
        engajamentos = session.exec(
            select(Engajamento).where(Engajamento.user_id == user_id).order_by(Engajamento.created_at.desc())
        ).all()

        # Converte para o formato de resposta
        engajamentos_read = []
        for eng in engajamentos:
            engajamentos_read.append(EngajamentoRead(
                id=eng.id,
                user_id=eng.user_id,
                score_equal_weights=eng.score_equal_weights,
                score_ie_weights=eng.score_ie_weights,
                weights_ie=eng.weights_ie,
                created_at=eng.created_at,
                updated_at=eng.updated_at
            ))

        # Obtém o último cálculo e score atual
        ultimo_calculo = None
        score_atual = None
        if engajamentos_read:
            ultimo_calculo = engajamentos_read[0].created_at
            score_atual = engajamentos_read[0].score_ie_weights

        return EngajamentoHistoricoResponse(
            user_id=user_id,
            engajamentos=engajamentos_read,
            total_registros=len(engajamentos_read),
            ultimo_calculo=ultimo_calculo,
            score_atual=score_atual
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao obter histórico: {str(e)}")

@router.get("/atual/{user_id}", response_model=EngajamentoRead)
async def obter_engajamento_atual(
    user_id: int,
    session: Session = Depends(get_session),
    user=Depends(validar_token)
):
    """
    Obtém o engajamento mais recente do usuário.
    """
    try:
        # Verifica se o usuário existe
        user_obj = session.exec(select(User).where(User.id == user_id)).first()
        if not user_obj:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")

        # Busca o engajamento mais recente
        engajamento = session.exec(
            select(Engajamento).where(Engajamento.user_id == user_id).order_by(Engajamento.created_at.desc())
        ).first()

        if not engajamento:
            raise HTTPException(status_code=404, detail="Nenhum engajamento encontrado para este usuário")

        return EngajamentoRead(
            id=engajamento.id,
            user_id=engajamento.user_id,
            score_equal_weights=engajamento.score_equal_weights,
            score_ie_weights=engajamento.score_ie_weights,
            weights_ie=engajamento.weights_ie,
            created_at=engajamento.created_at,
            updated_at=engajamento.updated_at
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao obter engajamento atual: {str(e)}")

@router.post("/prever-afastamento", response_model=PrevisaoAfastamentoResponse)
async def prever_tempo_afastamento(
    request: PrevisaoAfastamentoRequest,
    session: Session = Depends(get_session),
    user=Depends(validar_token)
):
    """
    Prevê o tempo de afastamento necessário para recuperação da lesão.
    Esta é uma implementação básica que será expandida com ML.
    """
    try:
        # ⚠️ SEGURANÇA: Obtém ID do usuário autenticado do token
        email = user.get('sub')
        user_obj = session.exec(select(User).where(User.email == email)).first()
        if not user_obj:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")

        # Calcula o índice de engajamento baseado nos dados da lesão
        # (usando dados aproximados baseados nas informações disponíveis)
        user_data = {
            'freq_escalada_tradicional_brasileira': request.frequencia_semanal,
            'horas_escalada_tradicional_brasileira': request.horas_semanais,
            'grau_escalada_brasileira_on_sight': request.grau_escalada,
            'grau_escalada_brasileira_redpoint': request.grau_escalada,
            'tempo_de_escalada': request.tempo_de_escalada # em meses
            }

        # Calcula o engajamento
        engajamento = calcula_indice_engajamento(user_data)
        score_engajamento = engajamento["score_ie_weights"]

        # Algoritmo básico de previsão (será substituído por ML)
        # Fatores considerados:
        # - Área da lesão (mais grave = mais tempo)
        # - Histórico de lesões (reincidência = mais tempo)
        # - Engajamento (maior engajamento = mais tempo para recuperação completa)
        # - Busca de atendimento (sem atendimento = mais tempo)

        # Base de tempo por área da lesão (em dias)
        tempo_base = {
            1: 14,   # Dedos
            2: 21,   # Punho
            3: 28,   # Cotovelo
            4: 35,   # Ombro
            5: 42,   # Coluna
            6: 21,   # Quadril
            7: 28,   # Joelho
            8: 21,   # Tornozelo
            9: 14    # Pé
        }

        tempo_dias = tempo_base.get(request.area_lesao_n1, 21)

        # Ajustes baseados em outros fatores
        if request.reincidencia:
            tempo_dias *= 1.5

        if not request.buscou_atendimento:
            tempo_dias *= 1.3

        if request.lesoes_previas > 2:
            tempo_dias *= 1.2

        # Ajuste baseado no engajamento (maior engajamento = mais tempo para recuperação completa)
        if score_engajamento > 0.7:
            tempo_dias *= 1.1  # Atletas muito engajados precisam de mais tempo para recuperação completa

        # Ajuste baseado na idade (aproximação)
        if user_obj.peso and user_obj.altura:
            imc = user_obj.peso / ((user_obj.altura / 100) ** 2)
            if imc > 30:
                tempo_dias *= 1.2

        # Converte dias para meses e arredonda para múltiplos de 0.5
        tempo_dias = int(round(tempo_dias))
        tempo_meses = tempo_dias / 30.0

        # Discretiza para múltiplos de 0.5 meses
        tempo_meses = round(tempo_meses * 2) / 2
        tempo_meses = max(1.0, min(7.0, tempo_meses))

        # Calcula intervalo de confiança em meses (margem de ±0.5 meses)
        intervalo_min = max(1.0, tempo_meses - 0.5)
        intervalo_max = min(7.0, tempo_meses + 0.5)

        # Fatores principais
        fatores_principais = [
            "Previsão baseada em algoritmo heurístico",
            f"Área da lesão: {request.area_lesao_n1}",
        ]

        if request.reincidencia:
            fatores_principais.append("Reincidência aumenta tempo de recuperação")

        if not request.buscou_atendimento:
            fatores_principais.append("Recomendado buscar atendimento médico")

        return PrevisaoAfastamentoResponse(
            user_id=user_obj.id,  # ✅ Usa ID do usuário autenticado
            tempo_afastamento_meses=tempo_meses,  # Predição pontual
            confianca=0.6,  # Confiança menor para algoritmo heurístico
            intervalo_confianca_min=intervalo_min,
            intervalo_confianca_max=intervalo_max,
            fatores_principais=fatores_principais,
            message=f"Previsão de {tempo_meses} meses (intervalo: {intervalo_min}-{intervalo_max} meses)"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao prever tempo de afastamento: {str(e)}")

@router.get("/historico-lesoes/{user_id}")
async def obter_historico_lesoes(
    user_id: int,
    session: Session = Depends(get_session),
    user=Depends(validar_token)
):
    """
    Obtém o histórico de lesões do usuário.
    """
    try:
        # Verifica se o usuário existe
        user_obj = session.exec(select(User).where(User.id == user_id)).first()
        if not user_obj:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")

        # Busca lesões do usuário
        lesoes = session.exec(
            select(Lesao).where(Lesao.user_id == user_id).order_by(Lesao.created_at.desc())
        ).all()

        return {
            "user_id": user_id,
            "total_lesoes": len(lesoes),
            "lesoes": [
                {
                    "id": lesao.id,
                    "area_lesao": lesao.area_lesao_n1,
                    "status": lesao.status,
                    "created_at": lesao.created_at,
                    "updated_at": lesao.updated_at
                }
                for lesao in lesoes
            ]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao obter histórico: {str(e)}")

@router.post("/lesao/prever-afastamento-ml", response_model=PrevisaoAfastamentoResponse)
async def prever_tempo_afastamento_ml(
    request: PrevisaoAfastamentoRequest,
    session: Session = Depends(get_session),
    user=Depends(validar_token)
):
    """Prevê tempo de afastamento usando modelo ML treinado."""
    try:
        # ⚠️ SEGURANÇA: Obtém ID do usuário autenticado do token
        email = user.get('sub')
        user_obj = session.exec(select(User).where(User.email == email)).first()
        if not user_obj:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")

        # Se temos lesao_id, usa a nova função que busca dados reais
        lesao_atualizada = None
        if hasattr(request, 'lesao_id') and request.lesao_id:
            from app.lesao_utils import predict_afastamento_by_lesao_id
            from app.models import Lesao
            resultado = predict_afastamento_by_lesao_id(request.lesao_id, session)
            
            # Atualiza a lesão com a nova previsão
            lesao = session.get(Lesao, request.lesao_id)
            if lesao:
                # Verifica se a lesão pertence ao usuário autenticado
                if lesao.user_id != user_obj.id:
                    raise HTTPException(status_code=403, detail="Não autorizado a modificar lesão de outro usuário")
                
                lesao.tempo_afastamento_meses = resultado.get('tempo_afastamento_meses')
                lesao.intervalo_confianca_min = resultado.get('intervalo_confianca_min')
                lesao.intervalo_confianca_max = resultado.get('intervalo_confianca_max')
                lesao.updated_at = datetime.now()
                session.add(lesao)
                session.commit()
                session.refresh(lesao)
                lesao_atualizada = lesao
                print(f"Previsão atualizada na lesão {request.lesao_id}: {resultado.get('tempo_afastamento_meses')} meses")
        else:
            # Fallback para o método anterior (usando dados básicos)
            # Calcula IMC
            imc = None
            if user_obj.peso and user_obj.altura:
                imc = user_obj.peso / ((user_obj.altura / 100) ** 2)

            # Calcula idade
            idade = None
            if user_obj.birth_date:
                idade = datetime.now().year - user_obj.birth_date.year

            # Prepara dados para o modelo XGBoost (novo formato)
            # Busca o índice de engajamento mais recente do usuário para usar no XGBoost
            engajamento_recente = session.exec(
                select(Engajamento)
                .where(Engajamento.user_id == user_obj.id)  # ✅ Usa ID do usuário autenticado
                .order_by(Engajamento.created_at.desc())
            ).first()
            climber_engagement_score = None
            if engajamento_recente:
                climber_engagement_score = engajamento_recente.score_ie_weights
            else:
                # Tenta calcular o índice de engajamento via TOPSIS com os dados do request
                try:
                    user_eng_data = {
                        'freq_escalada_tradicional_brasileira': request.frequencia_semanal or 0,
                        'horas_escalada_tradicional_brasileira': request.horas_semanais or 0,
                        'grau_escalada_brasileira_redpoint': request.grau_escalada or 0,
                        'grau_escalada_brasileira_on_sight': request.grau_escalada or 0,
                        'tempo_escalada_meses': request.tempo_pratica_meses or 0,
                    }
                    eng_calc = calcula_indice_engajamento(user_eng_data)
                    climber_engagement_score = float(eng_calc.get('score_ie_weights', 0.5))
                except Exception:
                    climber_engagement_score = 0.5

            user_data = {
                'idade': idade or 30,
                'imc': imc or 25.0,
                'sexo': user_obj.sexo or 'MASCULINO',
                'dor': 'sim',  # Default
                'modalidade': 'muro indoor',  # Default
                'diagnostico_medico': 'sim' if request.buscou_atendimento else 'não',
                'lesao_diagnosticada': 'tendinopatias',  # Default
                'local_lesao': 'Membros Superiores',  # Default
                'profissional_tratamento': 'sim' if request.buscou_atendimento else 'não',
                'recidiva': 'sim' if request.reincidencia else 'não',
                'qtde_lesao': request.lesoes_previas,
                # Usa TOPSIS (score_ie_weights) se existir; caso contrário, fallback 0.5
                'climber_engagement': climber_engagement_score
            }

            # Faz previsão usando XGBoost
            from app.lesao_utils import predict_afastamento_time
            resultado = predict_afastamento_time(user_data)

        # Determina fatores principais baseados nos dados do CQR
        fatores_principais = []

        # Adiciona informações sobre o intervalo de confiança
        intervalo_largura = resultado.get('intervalo_confianca_max', 0) - resultado.get('intervalo_confianca_min', 0)
        if intervalo_largura <= 1.0:
            fatores_principais.append("Intervalo de confiança estreito (alta precisão)")
        elif intervalo_largura <= 2.0:
            fatores_principais.append("Intervalo de confiança moderado")
        else:
            fatores_principais.append("Intervalo de confiança amplo (maior incerteza)")

        # Adiciona informações sobre o MAE do modelo
        if 'model_mae' in resultado:
            fatores_principais.append(f"Erro médio absoluto: {resultado['model_mae']:.2f} meses")

        return PrevisaoAfastamentoResponse(
            user_id=user_obj.id,  # ✅ Usa ID do usuário autenticado
            tempo_afastamento_meses=resultado.get('tempo_afastamento_meses', 3.0),  # Predição pontual
            confianca=resultado['confianca'],
            intervalo_confianca_min=resultado['intervalo_confianca_min'],  # Já está em meses
            intervalo_confianca_max=resultado['intervalo_confianca_max'],  # Já está em meses
            fatores_principais=fatores_principais,
            message=resultado['message']
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na previsão: {str(e)}")

@router.post("/lesao/retreinar-modelo")
async def retreinar_modelo_lesao(
    session: Session = Depends(get_session),
    user=Depends(validar_token)
):
    """Retreina o modelo de lesão com dados atualizados."""
    try:
        # Retreina modelo
        success = retrain_model_with_new_data()

        if success:
            return {
                "message": "Modelo retreinado com sucesso",
                "status": "success"
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Erro ao retreinar modelo"
            )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro: {str(e)}"
        )

@router.post("/lesao/forcar-retreinar-modelo")
async def forcar_retreinar_modelo_lesao(
    session: Session = Depends(get_session),
    user=Depends(validar_token)
):
    """Força o retreinamento do modelo de lesão, removendo o modelo antigo."""
    try:
        # Força retreinamento
        from app.lesao_utils import force_retrain_model
        success = force_retrain_model()

        if success:
            return {
                "message": "Modelo retreinado com sucesso (forçado)",
                "status": "success"
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Erro ao retreinar modelo"
            )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro: {str(e)}"
        )