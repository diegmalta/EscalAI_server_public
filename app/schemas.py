from datetime import date, datetime
from typing import Optional, List
from sqlmodel import SQLModel

class RegisterRequest(SQLModel):
    email: str
    password: str
    name: str
    celular: Optional[str] = None
    last_name: str
    birth_date: Optional[date] = None
    grau_escalada_redpoint: Optional[int] = None
    grau_escalada_onsight: Optional[int] = None

class LoginRequest(SQLModel):
    email: str
    password: str

class RefreshTokenRequest(SQLModel):
    refresh_token: str

class UserRead(SQLModel):
    id: int
    email: str
    name: str

class LoginResponse(SQLModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserRead
    expires_in: int

class RefreshTokenResponse(SQLModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_token: str

class UserDetail(SQLModel):
    id: int
    email: str
    name: str
    last_name: str
    celular: Optional[str] = None
    birth_date: Optional[date] = None
    sexo: Optional[str] = None
    gender: Optional[str] = None
    peso: Optional[float] = None
    altura: Optional[int] = None
    grau_escalada_redpoint: Optional[int] = None
    grau_escalada_onsight: Optional[int] = None
    grau_escalada_boulder: Optional[int] = None
    weight_height_last_update: Optional[datetime] = None

class UserUpdateRequest(SQLModel):
    name: Optional[str] = None
    last_name: Optional[str] = None
    celular: Optional[str] = None
    birth_date: Optional[date] = None
    sexo: Optional[str] = None
    gender: Optional[str] = None
    peso: Optional[float] = None
    altura: Optional[int] = None
    grau_escalada_redpoint: Optional[int] = None
    grau_escalada_onsight: Optional[int] = None
    grau_escalada_boulder: Optional[int] = None

class UserUpdateResponse(SQLModel):
    success: bool = True
    user: UserDetail

class AguaRequest(SQLModel):
    # user_id removido - obtido do JWT token
    date: str
    water_consumed: int

class DorRequest(SQLModel):
    # user_id removido - obtido do JWT token
    date: str
    area_dor_n1: int
    area_dor_n2: int
    area_dor_n3: int
    intensidade_dor: int

class HumorRequest(SQLModel):
    # user_id removido - obtido do JWT token
    date: str
    joy_level: int
    sadness_level: int
    anxiety_level: int
    stress_level: int
    calm_level: int

class SonoRequest(SQLModel):
    # user_id removido - obtido do JWT token
    date: str
    sleep_time: str
    wake_time: str
    total_sleep_time_minutes: int
    sleep_quality: int

class TreinoRequest(SQLModel):
    # user_id removido - obtido do JWT token
    date: str
    tipo_treino: str
    duracao_minutos: int

class LesaoRequest(SQLModel):
    # user_id removido - obtido do JWT token
    area_lesao_n1: int
    area_lesao_n2: int
    area_lesao_n3: int
    massa: Optional[float] = None  # Opcional - se não fornecido, usa do usuário
    altura: Optional[int] = None   # Opcional - se não fornecido, usa do usuário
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
    data_inicio: Optional[date] = None
    data_conclusao: Optional[date] = None
    # Novos campos opcionais para engajamento (compatibilidade com novo formato)
    freq_escalada_tradicional_brasileira: Optional[int] = None
    horas_escalada_tradicional_brasileira: Optional[int] = None
    grau_escalada_brasileira_on_sight: Optional[int] = None
    grau_escalada_brasileira_redpoint: Optional[int] = None
    tempo_escalada_meses: Optional[int] = None

# app/schemas.py - Correção do LesaoData
class LesaoData(SQLModel):
    id: Optional[int] = None
    user_id: int
    area_lesao_n1: int
    area_lesao_n2: int
    area_lesao_n3: int
    massa: Optional[float] = None  # Buscado da tabela User
    altura: Optional[int] = None   # Buscado da tabela User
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
    data_inicio: Optional[date] = None
    data_conclusao: Optional[date] = None
    tempo_afastamento_meses: Optional[float] = None
    intervalo_confianca_min: Optional[float] = None
    intervalo_confianca_max: Optional[float] = None
    created_at: Optional[str] = None  # String para compatibilidade com Android
    updated_at: Optional[str] = None  # String para compatibilidade com Android

class LesaoResponse(SQLModel):
    success: bool
    message: Optional[str] = None
    data: Optional["LesaoRead"] = None
    lesoes: Optional[List["LesaoRead"]] = None

class LesaoRead(SQLModel):
    id: int
    user_id: int
    area_lesao_n1: int
    area_lesao_n2: int
    area_lesao_n3: int
    massa: Optional[float] = None
    altura: Optional[int] = None
    grau_escalada: Optional[int] = None
    tempo_pratica_meses: Optional[int] = None
    frequencia_semanal: Optional[int] = None
    horas_semanais: Optional[int] = None
    lesoes_previas: Optional[int] = None
    reincidencia: bool
    buscou_atendimento: bool
    profissional_atendimento: Optional[int] = None
    diagnostico: Optional[int] = None
    profissional_tratamento: Optional[int] = None
    modalidade_praticada: Optional[int] = None
    data_inicio: Optional[date] = None
    data_conclusao: Optional[date] = None
    tempo_afastamento_meses: Optional[float] = None
    intervalo_confianca_min: Optional[float] = None
    intervalo_confianca_max: Optional[float] = None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True

class EngajamentoRequest(SQLModel):
    # user_id removido - obtido do JWT token
    # Novos dados (apenas brasileira)
    freq_escalada_tradicional_brasileira: int
    horas_escalada_tradicional_brasileira: int
    grau_escalada_brasileira_on_sight: int
    grau_escalada_brasileira_redpoint: int
    tempo_escalada_meses: int

class EngajamentoResponse(SQLModel):
    user_id: int
    score_equal_weights: float
    score_ie_weights: float
    weights_ie: dict
    message: str

class PrevisaoAfastamentoRequest(SQLModel):
    # user_id removido - obtido do JWT token
    lesao_id: Optional[int] = None  # ID da lesão para buscar dados reais
    # Os campos abaixo são opcionais; o endpoint ML precisa apenas de alguns
    area_lesao_n1: Optional[int] = None
    area_lesao_n2: Optional[int] = None
    area_lesao_n3: Optional[int] = None
    massa: Optional[float] = None
    altura: Optional[int] = None
    grau_escalada: Optional[int] = None
    tempo_pratica_meses: Optional[int] = None
    frequencia_semanal: Optional[int] = None
    horas_semanais: Optional[int] = None
    lesoes_previas: int = 0
    reincidencia: bool = False
    buscou_atendimento: bool = False
    profissional_atendimento: Optional[int] = None
    diagnostico: Optional[int] = None
    profissional_tratamento: Optional[int] = None
    modalidade_praticada: Optional[int] = None

class PrevisaoAfastamentoResponse(SQLModel):
    user_id: int
    tempo_afastamento_meses: float  # Predição pontual do modelo
    confianca: float
    intervalo_confianca_min: float  # em meses
    intervalo_confianca_max: float  # em meses
    fatores_principais: List[str]
    message: str

# Schemas para engajamento armazenado
class EngajamentoRead(SQLModel):
    id: int
    user_id: int
    score_equal_weights: float
    score_ie_weights: float
    weights_ie: dict
    created_at: datetime
    updated_at: datetime

class EngajamentoHistoricoResponse(SQLModel):
    user_id: int
    engajamentos: List[EngajamentoRead]
    total_registros: int
    ultimo_calculo: Optional[datetime] = None
    score_atual: Optional[float] = None

# Schemas para dados dos últimos X dias
class DadosUsuarioResponse(SQLModel):
    agua: List[AguaRequest]
    dores: List[DorRequest]
    humor: List[HumorRequest]
    sono: List[SonoRequest]
    treinos: List[TreinoRequest]
    periodo_dias: int
    data_inicio: str
    data_fim: str

class UserProfileResponse(SQLModel):
    id: int
    email: str
    name: str
    last_name: str
    birth_date: Optional[str] = None
    celular: Optional[str] = None
    sexo: Optional[str] = None
    gender: Optional[str] = None
    peso: Optional[float] = None
    altura: Optional[int] = None
    grau_escalada_redpoint: Optional[int] = None
    grau_escalada_onsight: Optional[int] = None
    grau_escalada_boulder: Optional[int] = None
    weight_height_last_update: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
