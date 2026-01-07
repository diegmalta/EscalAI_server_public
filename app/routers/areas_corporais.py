"""
Router para consulta de áreas corporais (N1, N2, N3).
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from typing import List, Optional

from app.database import get_session
from app import models

router = APIRouter(prefix="/areas-corporais", tags=["Áreas Corporais"])


@router.get("/n1", response_model=List[dict])
async def listar_areas_n1(session: Session = Depends(get_session)):
    """
    Lista todas as áreas corporais N1 (mais gerais).
    
    Exemplos:
    - Cabeça e pescoço
    - Membros superiores
    - Tronco
    - Membros inferiores
    """
    areas = session.exec(select(models.AreaCorporalN1).order_by(models.AreaCorporalN1.id)).all()
    
    return [
        {
            "id": a.id,
            "nome": a.nome
        }
        for a in areas
    ]


@router.get("/n2", response_model=List[dict])
async def listar_areas_n2(
    n1_id: Optional[int] = Query(None, description="Filtrar por área N1"),
    session: Session = Depends(get_session)
):
    """
    Lista todas as áreas corporais N2 (intermediárias).
    
    Opcionalmente filtra por área N1.
    
    Exemplos:
    - GET /areas-corporais/n2 - Lista todas
    - GET /areas-corporais/n2?n1_id=1 - Lista apenas de Membros superiores
    """
    query = select(models.AreaCorporalN2).order_by(models.AreaCorporalN2.id)
    
    if n1_id is not None:
        query = query.where(models.AreaCorporalN2.area_n1_id == n1_id)
    
    areas = session.exec(query).all()
    
    return [
        {
            "id": a.id,
            "nome": a.nome,
            "area_n1_id": a.area_n1_id
        }
        for a in areas
    ]


@router.get("/n3", response_model=List[dict])
async def listar_areas_n3(
    n2_id: Optional[int] = Query(None, description="Filtrar por área N2"),
    session: Session = Depends(get_session)
):
    """
    Lista todas as áreas corporais N3 (mais específicas).
    
    Opcionalmente filtra por área N2.
    
    Exemplos:
    - GET /areas-corporais/n3 - Lista todas
    - GET /areas-corporais/n3?n2_id=2 - Lista apenas de Ombro/clavícula
    """
    query = select(models.AreaCorporalN3).order_by(models.AreaCorporalN3.id)
    
    if n2_id is not None:
        query = query.where(models.AreaCorporalN3.area_n2_id == n2_id)
    
    areas = session.exec(query).all()
    
    return [
        {
            "id": a.id,
            "nome": a.nome,
            "area_n2_id": a.area_n2_id
        }
        for a in areas
    ]


@router.get("/hierarquia/{n1_id}")
async def obter_hierarquia_completa(
    n1_id: int,
    session: Session = Depends(get_session)
):
    """
    Retorna a hierarquia completa de uma área N1.
    
    Retorna N1 com todas as suas N2, e cada N2 com todas as suas N3.
    
    Exemplo:
    GET /areas-corporais/hierarquia/1
    
    Retorna:
    {
      "id": 1,
      "nome": "Membros superiores",
      "areas_n2": [
        {
          "id": 2,
          "nome": "Ombro/clavícula",
          "areas_n3": [
            {"id": 7, "nome": "Ombro direito"},
            {"id": 8, "nome": "Ombro esquerdo"},
            ...
          ]
        },
        ...
      ]
    }
    """
    # Busca N1
    area_n1 = session.get(models.AreaCorporalN1, n1_id)
    if not area_n1:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Área N1 não encontrada")
    
    # Busca todas N2 desta N1
    areas_n2 = session.exec(
        select(models.AreaCorporalN2)
        .where(models.AreaCorporalN2.area_n1_id == n1_id)
        .order_by(models.AreaCorporalN2.id)
    ).all()
    
    # Para cada N2, busca suas N3
    result_n2 = []
    for n2 in areas_n2:
        areas_n3 = session.exec(
            select(models.AreaCorporalN3)
            .where(models.AreaCorporalN3.area_n2_id == n2.id)
            .order_by(models.AreaCorporalN3.id)
        ).all()
        
        result_n2.append({
            "id": n2.id,
            "nome": n2.nome,
            "areas_n3": [
                {"id": n3.id, "nome": n3.nome}
                for n3 in areas_n3
            ]
        })
    
    return {
        "id": area_n1.id,
        "nome": area_n1.nome,
        "areas_n2": result_n2
    }


@router.get("/buscar")
async def buscar_area_por_nome(
    nome: str = Query(..., description="Nome ou parte do nome da área"),
    session: Session = Depends(get_session)
):
    """
    Busca áreas corporais por nome (em todos os níveis).
    
    Exemplo:
    GET /areas-corporais/buscar?nome=ombro
    
    Retorna todas as áreas que contenham "ombro" no nome.
    """
    # Busca em N1
    n1_results = session.exec(
        select(models.AreaCorporalN1)
        .where(models.AreaCorporalN1.nome.ilike(f"%{nome}%"))
    ).all()
    
    # Busca em N2
    n2_results = session.exec(
        select(models.AreaCorporalN2)
        .where(models.AreaCorporalN2.nome.ilike(f"%{nome}%"))
    ).all()
    
    # Busca em N3
    n3_results = session.exec(
        select(models.AreaCorporalN3)
        .where(models.AreaCorporalN3.nome.ilike(f"%{nome}%"))
    ).all()
    
    return {
        "n1": [{"id": a.id, "nome": a.nome} for a in n1_results],
        "n2": [{"id": a.id, "nome": a.nome, "area_n1_id": a.area_n1_id} for a in n2_results],
        "n3": [{"id": a.id, "nome": a.nome, "area_n2_id": a.area_n2_id} for a in n3_results]
    }

