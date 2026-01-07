"""
Router para visualização de exercícios fisioterapêuticos.
Vídeos são hospedados externamente (YouTube, Google Drive, Vimeo).
Usuários podem apenas visualizar e curtir. Admins gerenciam diretamente no banco.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from typing import List, Optional

from app.database import get_session
from app.routers.auth import get_current_user
from app import models

router = APIRouter(prefix="/exercicios", tags=["Exercícios Fisioterapêuticos"])


@router.get("/", response_model=List[dict])
async def listar_exercicios(
    tipo: Optional[str] = Query(None, description="Filtrar por tipo"),
    n1_id: Optional[int] = Query(None, description="Filtrar por área corporal N1"),
    n2_id: Optional[int] = Query(None, description="Filtrar por área corporal N2"),
    n3_id: Optional[int] = Query(None, description="Filtrar por área corporal N3"),
    dificuldade: Optional[str] = Query(None, description="Filtrar por dificuldade"),
    limit: int = Query(50, le=100),
    offset: int = 0,
    session: Session = Depends(get_session)
):
    """
    Lista todos os exercícios disponíveis.

    Filtros opcionais:
    - **tipo**: Filtrar por tipo (alongamento, fortalecimento, etc)
    - **n1_id**: Filtrar por área corporal N1 (ex: 1 = Membros superiores)
    - **n2_id**: Filtrar por área corporal N2 (ex: 2 = Ombro/clavícula)
    - **n3_id**: Filtrar por área corporal N3 (ex: 7 = Ombro direito)
    - **dificuldade**: Filtrar por dificuldade

    Exemplos:
    - GET /exercicios - Lista todos
    - GET /exercicios?n1_id=1 - Lista exercícios de Membros superiores
    - GET /exercicios?n2_id=2 - Lista exercícios de Ombro/clavícula
    - GET /exercicios?n3_id=7 - Lista exercícios de Ombro direito
    - GET /exercicios?tipo=alongamento&n1_id=1 - Alongamentos de membros superiores
    """
    query = select(models.ExercicioFisioterapeutico).where(
        models.ExercicioFisioterapeutico.ativo == True
    )

    if tipo:
        query = query.where(models.ExercicioFisioterapeutico.tipo == tipo)

    if n1_id is not None:
        query = query.where(models.ExercicioFisioterapeutico.area_corporal_n1_id == n1_id)

    if n2_id is not None:
        query = query.where(models.ExercicioFisioterapeutico.area_corporal_n2_id == n2_id)

    if n3_id is not None:
        query = query.where(models.ExercicioFisioterapeutico.area_corporal_n3_id == n3_id)

    if dificuldade:
        query = query.where(models.ExercicioFisioterapeutico.dificuldade == dificuldade)

    query = query.offset(offset).limit(limit).order_by(
        models.ExercicioFisioterapeutico.nome
    )

    exercicios = session.exec(query).all()

    return [
        {
            "id": e.id,
            "nome": e.nome,
            "descricao": e.descricao,
            "video_url": e.video_url,
            "tipo": e.tipo,
            "area_corporal_n1_id": e.area_corporal_n1_id,
            "area_corporal_n2_id": e.area_corporal_n2_id,
            "area_corporal_n3_id": e.area_corporal_n3_id,
            "dificuldade": e.dificuldade,
            "duracao_minutos": e.duracao_minutos,
            "repeticoes": e.repeticoes,
            "tags": e.tags.split(",") if e.tags else [],
            "likes": e.likes if hasattr(e, 'likes') else 0,
            "visualizacoes": e.visualizacoes if hasattr(e, 'visualizacoes') else 0,
            "criado_em": e.criado_em.isoformat()
        }
        for e in exercicios
    ]


@router.get("/{exercicio_id}")
async def obter_exercicio(
    exercicio_id: int,
    session: Session = Depends(get_session)
):
    """
    Retorna informações detalhadas de um exercício.
    """
    exercicio = session.get(models.ExercicioFisioterapeutico, exercicio_id)

    if not exercicio or not exercicio.ativo:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Exercício não encontrado"
        )

    return {
        "id": exercicio.id,
        "nome": exercicio.nome,
        "descricao": exercicio.descricao,
        "video_url": exercicio.video_url,
        "tipo": exercicio.tipo,
        "area_corporal_n1_id": exercicio.area_corporal_n1_id,
        "area_corporal_n2_id": exercicio.area_corporal_n2_id,
        "area_corporal_n3_id": exercicio.area_corporal_n3_id,
        "dificuldade": exercicio.dificuldade,
        "duracao_minutos": exercicio.duracao_minutos,
        "repeticoes": exercicio.repeticoes,
        "tags": exercicio.tags.split(",") if exercicio.tags else [],
        "likes": exercicio.likes if hasattr(exercicio, 'likes') else 0,
        "visualizacoes": exercicio.visualizacoes if hasattr(exercicio, 'visualizacoes') else 0,
        "criado_em": exercicio.criado_em.isoformat(),
        "atualizado_em": exercicio.atualizado_em.isoformat()
    }


@router.post("/{exercicio_id}/like")
async def dar_like(
    exercicio_id: int,
    current_user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Dá like em um exercício.
    Incrementa o contador de likes.
    """
    exercicio = session.get(models.ExercicioFisioterapeutico, exercicio_id)

    if not exercicio or not exercicio.ativo:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Exercício não encontrado"
        )

    # Incrementa likes
    if not hasattr(exercicio, 'likes') or exercicio.likes is None:
        exercicio.likes = 0
    exercicio.likes += 1

    session.add(exercicio)
    session.commit()
    session.refresh(exercicio)

    return {
        "success": True,
        "message": "Like registrado com sucesso",
        "likes": exercicio.likes
    }


@router.get("/filtros/tipos")
async def listar_tipos(session: Session = Depends(get_session)):
    """
    Lista todos os tipos disponíveis de exercícios.
    """
    result = session.exec(
        select(models.ExercicioFisioterapeutico.tipo)
        .where(models.ExercicioFisioterapeutico.ativo == True)
        .where(models.ExercicioFisioterapeutico.tipo.isnot(None))
        .distinct()
    ).all()

    return {"tipos": [t for t in result if t]}


