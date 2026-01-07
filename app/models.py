from typing import Optional, Dict, Any
from sqlmodel import SQLModel, Field
from datetime import date, datetime, timezone
from sqlalchemy import JSON, Column

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    name: str
    last_name: str
    birth_date: Optional[date] = None
    celular: Optional[str] = None
    sexo: Optional[str] = None
    gender: Optional[str] = None
    hashed_password: str

    # Campos de verificação de conta
    is_active: bool = Field(default=False)
    is_verified: bool = Field(default=False)
    verification_code: Optional[str] = None
    verification_code_expires_at: Optional[datetime] = None

    # Informações complementares
    peso: Optional[float] = None
    altura: Optional[int] = None
    grau_escalada_redpoint: Optional[int] = None
    grau_escalada_onsight: Optional[int] = None
    grau_escalada_boulder: Optional[int] = None
    weight_height_last_update: Optional[datetime] = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class Agua(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    date: str
    water_consumed: int

class Dor(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    date: str
    area_dor_n1: int
    area_dor_n2: int
    area_dor_n3: int
    intensidade_dor: int

class Humor(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    date: str
    joy_level: int
    sadness_level: int
    anxiety_level: int
    stress_level: int
    calm_level: int

class Sono(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    date: str
    sleep_time: str
    wake_time: str
    total_sleep_time_minutes: int
    sleep_quality: int

class Treino(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    date: str
    tipo_treino: str
    duracao_minutos: int

class Lesao(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    area_lesao_n1: int
    area_lesao_n2: int
    area_lesao_n3: int
    massa: Optional[float] = None
    altura: Optional[int] = None
    grau_escalada: int
    tempo_pratica_meses: int
    frequencia_semanal: int
    horas_semanais: int
    lesoes_previas: int
    reincidencia: bool
    buscou_atendimento: bool
    profissional_atendimento: int
    diagnostico: int
    profissional_tratamento: int
    modalidade_praticada: int
    status: str = Field(default="em_andamento")
    data_inicio: Optional[date] = None
    data_conclusao: Optional[date] = None
    # Campos de previsão de tempo de afastamento
    tempo_afastamento_meses: Optional[float] = None
    intervalo_confianca_min: Optional[float] = None
    intervalo_confianca_max: Optional[float] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class Engajamento(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    lesao_id: int = Field(foreign_key="lesao.id")

    # Dados de entrada para o cálculo
    freq_escalada_tradicional_brasileira: int
    horas_escalada_tradicional_brasileira: int
    grau_escalada_brasileira_redpoint: int
    grau_escalada_brasileira_onsight: int
    tempo_escalada_meses: int

    # Resultados do cálculo
    score_equal_weights: float
    score_ie_weights: float
    weights_ie: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        sa_column=Column(JSON)
    )

    # Metadados
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class RefreshToken(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    token: str = Field(unique=True, index=True)
    expires_at: datetime
    is_revoked: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class AreaCorporalN1(SQLModel, table=True):
    """
    Áreas corporais - Nível 1 (mais geral).
    Ex: Cabeça e pescoço, Membros superiores, Tronco, Membros inferiores
    """
    __tablename__ = "areas_corporais_n1"

    id: int = Field(primary_key=True)  # ID fixo conforme enum
    nome: str = Field(max_length=100, unique=True)


class AreaCorporalN2(SQLModel, table=True):
    """
    Áreas corporais - Nível 2 (intermediário).
    Ex: Ombro/clavícula, Cotovelo, Punho, etc.
    """
    __tablename__ = "areas_corporais_n2"

    id: int = Field(primary_key=True)  # ID fixo conforme enum
    nome: str = Field(max_length=100, unique=True)
    area_n1_id: int = Field(foreign_key="areas_corporais_n1.id")


class AreaCorporalN3(SQLModel, table=True):
    """
    Áreas corporais - Nível 3 (mais específico).
    Ex: Ombro direito, Ombro esquerdo, Cotovelo direito, etc.
    """
    __tablename__ = "areas_corporais_n3"

    id: int = Field(primary_key=True)  # ID fixo conforme enum
    nome: str = Field(max_length=100)
    area_n2_id: int = Field(foreign_key="areas_corporais_n2.id")


class ExercicioFisioterapeutico(SQLModel, table=True):
    """
    Exercícios fisioterapêuticos com vídeos hospedados externamente.
    Armazena apenas a URL (YouTube, Google Drive, Vimeo, etc).
    Gerenciado apenas por admins diretamente no banco.
    """
    __tablename__ = "exercicios_fisioterapeuticos"

    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str = Field(max_length=200, index=True)
    descricao: Optional[str] = None
    video_url: str = Field(max_length=500)  # URL do YouTube/Drive/Vimeo

    # Referências para áreas corporais (hierárquico)
    area_corporal_n1_id: Optional[int] = Field(default=None, foreign_key="areas_corporais_n1.id")
    area_corporal_n2_id: Optional[int] = Field(default=None, foreign_key="areas_corporais_n2.id")
    area_corporal_n3_id: Optional[int] = Field(default=None, foreign_key="areas_corporais_n3.id")

    # Categorização
    tipo: Optional[str] = Field(default=None, max_length=50)
    # Exemplos: "alongamento", "fortalecimento", "mobilidade", "aquecimento"

    dificuldade: Optional[str] = Field(default=None, max_length=20)
    # "fácil", "médio", "difícil"

    duracao_minutos: Optional[int] = None
    repeticoes: Optional[str] = None  # Ex: "3x10", "2x15", etc.

    tags: Optional[str] = None  # Tags separadas por vírgula

    # Estatísticas
    likes: int = Field(default=0)
    visualizacoes: int = Field(default=0)

    # Controle
    ativo: bool = Field(default=True)
    criado_em: datetime = Field(default_factory=datetime.now)
    atualizado_em: datetime = Field(default_factory=datetime.now)
