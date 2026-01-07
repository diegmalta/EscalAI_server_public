'''
Arquivo com funções de autenticação e autorização

- Função para criar token de acesso
- Função para criar token de atualização
- Função para gerar token de atualização
- Função para decodificar token de acesso
- Função para verificar se o token de acesso é válido
- Função para verificar se o token de atualização é válido






'''
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlmodel import Session, select

from app.database import get_session
from app import models, schemas
from app.auth_utils import (
    hash_pw,
    verify_pw,
    create_access_token,
    create_refresh_token,
    generate_refresh_token_string,
    decode_token,
    verify_token_type
)
from app.email_utils import (
    generate_verification_code,
    get_verification_expiry,
    send_verification_email,
    is_code_valid
)

router = APIRouter(prefix="/auth", tags=["Auth"])


def get_current_user(
    authorization: str | None = Header(default=None),
    session: Session = Depends(get_session),
):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token ausente ou mal formatado")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_token(token)
        user_id = payload.get("user_id")
        if user_id is not None:
            user = session.exec(select(models.User).where(models.User.id == user_id)).first()
        else:
            email = payload.get("sub")
            if not email:
                raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido")
            user = session.exec(select(models.User).where(models.User.email == email)).first()
        if not user:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Usuário não encontrado")
        return user
    except Exception:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido ou expirado")

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    data: schemas.RegisterRequest,
    session: Session = Depends(get_session),
):
    """
    Registra um novo usuário e envia código de verificação por email.
    O usuário é criado com is_active=False até verificar o email.
    """
    # Verifica se e-mail já existe
    exists = session.exec(
        select(models.User).where(models.User.email == data.email)
    ).first()
    if exists:
        raise HTTPException(400, "E-mail ja registrado")

    # Gera código de verificação
    verification_code = generate_verification_code()
    code_expires_at = get_verification_expiry()

    # Cria usuário inativo
    user = models.User(
        email=data.email,
        name=data.name,
        celular=data.celular,
        hashed_password=hash_pw(data.password),
        last_name=data.last_name,
        birth_date=data.birth_date,
        grau_escalada_redpoint=data.grau_escalada_redpoint,
        grau_escalada_onsight=data.grau_escalada_onsight,
        weight_height_last_update=datetime.now(),
        is_active=False,  # Usuário inativo até verificar email
        is_verified=False,
        verification_code=verification_code,
        verification_code_expires_at=code_expires_at,
    )

    session.add(user)
    session.commit()
    session.refresh(user)

    # Envia email de verificação
    email_sent = send_verification_email(user.email, user.name, verification_code)

    if not email_sent:
        # Se falhou o envio, imprime o código no console (desenvolvimento)
        print(f"\n{'='*80}")
        print(f"[DEV] Email nao enviado. Codigo de verificacao para {user.email}:")
        print(f"[DEV] Codigo: {verification_code}")
        print(f"[DEV] Valido ate: {code_expires_at}")
        print(f"{'='*80}\n")

    return {
        "success": True,
        "message": "Usuario criado. Verifique seu email para ativar a conta.",
        "email": user.email,
        "verification_required": True,
        "code_expires_in_minutes": 15
    }

@router.post("/login", response_model=schemas.LoginResponse)
async def login(
    data: schemas.LoginRequest,
    session: Session = Depends(get_session),
):
    """
    Realiza login do usuário. Requer que a conta esteja verificada.
    """
    user = session.exec(
        select(models.User).where(models.User.email == data.email)
    ).first()

    if not user or not verify_pw(data.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Credenciais invalidas")

    # Verifica se a conta está ativa
    if not user.is_active or not user.is_verified:
        # Verifica se o código de verificação expirou
        code_expired = (
            not user.verification_code_expires_at or
            datetime.now() > user.verification_code_expires_at
        )

        # Se o código expirou, gera e envia um novo
        if code_expired:
            new_code = generate_verification_code()
            new_expiry = get_verification_expiry()

            user.verification_code = new_code
            user.verification_code_expires_at = new_expiry
            session.add(user)
            session.commit()

            # Tenta enviar email
            email_sent = send_verification_email(user.email, user.name, new_code)

            if not email_sent:
                # Modo desenvolvimento: imprime no console
                print(f"\n{'='*80}")
                print(f"[DEV] Novo codigo gerado no login para {user.email}:")
                print(f"[DEV] Codigo: {new_code}")
                print(f"[DEV] Valido ate: {new_expiry}")
                print(f"{'='*80}\n")

        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            detail={
                "message": "Conta nao verificada. Por favor, verifique seu email.",
                "email": user.email,
                "requires_verification": True,
                "is_active": user.is_active,
                "is_verified": user.is_verified,
                "code_resent": code_expired  # Indica se um novo código foi enviado
            }
        )

    # Criar access token (1 hora)
    access_token = create_access_token(user.email, user_id=user.id)

    # Criar refresh token (7 dias)
    refresh_token_jwt = create_refresh_token(user.email, user_id=user.id)
    refresh_token_string = generate_refresh_token_string()

    # Salvar refresh token no banco
    refresh_token = models.RefreshToken(
        user_id=user.id,
        token=refresh_token_string,
        expires_at=datetime.utcnow() + timedelta(days=7)
    )
    session.add(refresh_token)
    session.commit()

    expires_in = 60 * 60  # 1 hora em segundos
    return schemas.LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token_string,
        user=schemas.UserRead.model_validate(user),
        expires_in=expires_in,
    )

@router.post("/refresh", response_model=schemas.RefreshTokenResponse)
async def refresh_token(
    data: schemas.RefreshTokenRequest,
    session: Session = Depends(get_session),
):
    # Buscar refresh token no banco
    refresh_token = session.exec(
        select(models.RefreshToken).where(
            models.RefreshToken.token == data.refresh_token,
            models.RefreshToken.is_revoked == False,
            models.RefreshToken.expires_at > datetime.utcnow()
        )
    ).first()

    if not refresh_token:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Refresh token inválido ou expirado"
        )

    # Buscar usuário
    user = session.exec(
        select(models.User).where(models.User.id == refresh_token.user_id)
    ).first()

    if not user:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Usuário não encontrado"
        )

    # Revogar o refresh token atual (single use)
    refresh_token.is_revoked = True
    session.add(refresh_token)

    # Criar novo access token
    new_access_token = create_access_token(user.email, user_id=user.id)

    # Criar novo refresh token (opaco)
    new_refresh_token_string = generate_refresh_token_string()

    # Salvar novo refresh token
    new_refresh_token = models.RefreshToken(
        user_id=user.id,
        token=new_refresh_token_string,
        expires_at=datetime.utcnow() + timedelta(days=7)
    )
    session.add(new_refresh_token)
    session.commit()

    expires_in = 60 * 60  # 1 hora em segundos
    return schemas.RefreshTokenResponse(
        access_token=new_access_token,
        expires_in=expires_in,
        refresh_token=new_refresh_token_string,
    )

@router.post("/logout")
async def logout(
    data: schemas.RefreshTokenRequest,
    session: Session = Depends(get_session),
):
    # Revogar refresh token
    refresh_token = session.exec(
        select(models.RefreshToken).where(
            models.RefreshToken.token == data.refresh_token
        )
    ).first()

    if refresh_token:
        refresh_token.is_revoked = True
        session.add(refresh_token)
        session.commit()

    return {"message": "Logout realizado com sucesso"}


@router.post("/verify-email")
async def verify_email(
    email: str,
    code: str,
    session: Session = Depends(get_session),
):
    """
    Verifica o código enviado por email e ativa a conta do usuário.
    """
    user = session.exec(
        select(models.User).where(models.User.email == email)
    ).first()

    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Usuario nao encontrado")

    if user.is_verified and user.is_active:
        return {
            "success": True,
            "message": "Conta ja verificada",
            "already_verified": True
        }

    # Valida o código
    if not is_code_valid(code, user.verification_code, user.verification_code_expires_at):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Codigo invalido ou expirado"
        )

    # Ativa a conta
    user.is_active = True
    user.is_verified = True
    user.verification_code = None  # Limpa o código usado
    user.verification_code_expires_at = None

    session.add(user)
    session.commit()

    return {
        "success": True,
        "message": "Conta verificada com sucesso! Voce ja pode fazer login.",
        "email": user.email
    }

@router.post("/resend-verification")
async def resend_verification(
    email: str,
    session: Session = Depends(get_session),
):
    """
    Reenvia o código de verificação para o email do usuário.
    """
    user = session.exec(
        select(models.User).where(models.User.email == email)
    ).first()

    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Usuario nao encontrado")

    if user.is_verified and user.is_active:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Conta ja verificada"
        )

    # Gera novo código
    new_code = generate_verification_code()
    new_expiry = get_verification_expiry()

    user.verification_code = new_code
    user.verification_code_expires_at = new_expiry

    session.add(user)
    session.commit()

    # Envia email
    email_sent = send_verification_email(user.email, user.name, new_code)

    if not email_sent:
        # Modo desenvolvimento: imprime no console
        print(f"\n{'='*80}")
        print(f"[DEV] Novo codigo de verificacao para {user.email}:")
        print(f"[DEV] Codigo: {new_code}")
        print(f"[DEV] Valido ate: {new_expiry}")
        print(f"{'='*80}\n")

    return {
        "success": True,
        "message": "Novo codigo enviado para seu email",
        "code_expires_in_minutes": 15
    }

@router.put("/user", response_model=schemas.UserUpdateResponse)
async def update_user(
    data: schemas.UserUpdateRequest,
    session: Session = Depends(get_session),
    current_user: models.User = Depends(get_current_user),
):
    user = current_user

    # Atualiza campos somente se fornecidos
    if data.name is not None:
        user.name = data.name
    if data.last_name is not None:
        user.last_name = data.last_name
    if data.celular is not None:
        user.celular = data.celular
    if data.birth_date is not None:
        user.birth_date = data.birth_date
    if data.sexo is not None:
        user.sexo = data.sexo
    if data.gender is not None:
        user.gender = data.gender

    peso_changed = False
    altura_changed = False
    if data.peso is not None:
        user.peso = data.peso
        peso_changed = True
    if data.altura is not None:
        user.altura = data.altura
        altura_changed = True

    if data.grau_escalada_redpoint is not None:
        user.grau_escalada_redpoint = data.grau_escalada_redpoint
    if data.grau_escalada_onsight is not None:
        user.grau_escalada_onsight = data.grau_escalada_onsight
    if data.grau_escalada_boulder is not None:
        user.grau_escalada_boulder = data.grau_escalada_boulder

    # Atualiza timestamp quando peso/altura mudarem
    if peso_changed or altura_changed:
        user.weight_height_last_update = datetime.now()

    session.add(user)
    session.commit()
    session.refresh(user)

    return schemas.UserUpdateResponse(
        user=schemas.UserDetail.model_validate(user)
    )
