import os
from sqlmodel import SQLModel, create_engine, Session
from dotenv import load_dotenv

load_dotenv()

# configuracao da conexao
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL não está definido nas variáveis de ambiente. "
        "Configure o arquivo .env com a string de conexão do banco de dados."
    )

engine = create_engine(
    DATABASE_URL,
    echo=True
)


def init_db() -> None:
    from app import models
    SQLModel.metadata.create_all(engine)

def get_session():
    # dependencia do FastAPI para injetar sessao do banco
    with Session(engine) as session:
        yield session
