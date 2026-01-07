# EscalAI Server

API backend para sistema de análise de lesões em escalada esportiva, desenvolvido como parte de Trabalho de Conclusão de Curso (TCC).

## Sobre o Projeto

Sistema completo para monitoramento e previsão de lesões em atletas de escalada esportiva, incluindo:

- Sistema de autenticação com verificação de email
- Registro de dados de saúde (água, sono, humor, dor)
- Registro e acompanhamento de lesões
- Cálculo de índice de engajamento do atleta
- Previsão de tempo de afastamento usando Machine Learning (XGBoost + MAPIE)
- Sistema de exercícios fisioterapêuticos por área corporal
- Intervalos de confiança para previsões (CQR - Conformalized Quantile Regression)

## Tecnologias Utilizadas

- **FastAPI** - Framework web moderno e rápido
- **SQLModel** - ORM para banco de dados
- **PostgreSQL** - Banco de dados relacional
- **XGBoost** - Modelo de Machine Learning para previsão
- **MAPIE** - Biblioteca para intervalos de confiança conformes
- **JWT** - Autenticação e autorização
- **Bcrypt** - Hash seguro de senhas

## Requisitos

- Python 3.10+
- PostgreSQL 12+
- pip (gerenciador de pacotes Python)

## Instalação

1. Clone o repositório:
```bash
git clone https://github.com/diegmalta/EscalAI_server_public.git
cd EscalAI_server_public
```

2. Crie um ambiente virtual:
```bash
python -m venv venv

# Windows
.\venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. Configure as variáveis de ambiente:

Copie o arquivo `.env.example` para `.env` e configure:

```bash
cp .env.example .env
```

Edite o arquivo `.env` com suas configurações:

```env
# Banco de Dados
DATABASE_URL=postgresql+psycopg://usuario:senha@localhost:5432/database

# JWT Secret (gere uma chave forte)
JWT_SECRET=sua_chave_secreta_forte_aqui
JWT_ALGORITHM=HS256

# Email (para verificação de conta)
EMAIL_SENDER=seu_email@gmail.com
EMAIL_PASSWORD=senha_de_aplicativo_gmail
EMAIL_SMTP_SERVER=smtp.gmail.com
EMAIL_SMTP_PORT=587

# CORS
ALLOWED_ORIGINS=http://localhost:3000
```

**Gerar JWT_SECRET:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

5. Execute o servidor:
```bash
uvicorn app.main:app --reload
```

O servidor estará disponível em `http://localhost:8000`

## Documentação da API

Após iniciar o servidor, acesse:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Estrutura do Projeto

```
EscalAI_server/
├── app/
│   ├── routers/          # Endpoints da API
│   │   ├── auth.py       # Autenticação e registro
│   │   ├── requests.py   # Dados de saúde e lesões
│   │   ├── engajamento.py # Cálculo de engajamento
│   │   ├── exercicios.py  # Exercícios fisioterapêuticos
│   │   └── areas_corporais.py # Áreas corporais
│   ├── models.py         # Modelos do banco de dados
│   ├── schemas.py        # Schemas Pydantic
│   ├── database.py       # Configuração do banco
│   ├── auth_utils.py     # Utilitários de autenticação
│   ├── email_utils.py    # Envio de emails
│   ├── lesao_utils.py    # Lógica de previsão de lesões
│   ├── engajamento_utils.py # Cálculo de engajamento
│   └── lesao_xgb_model.pkl  # Modelo ML treinado
├── data_analysis/        # Scripts R de análise de dados
├── requirements.txt      # Dependências Python
├── .env.example         # Template de configuração
└── README.md            # Este arquivo
```

## Principais Funcionalidades

### Autenticação
- Registro de usuário com verificação de email
- Login com JWT (Access Token + Refresh Token)
- Sistema de refresh de tokens

### Monitoramento de Saúde
- Registro de consumo de água
- Registro de qualidade do sono
- Registro de níveis de humor
- Registro de dor por área corporal
- Registro de treinos

### Gestão de Lesões
- Cadastro detalhado de lesões
- Previsão automática de tempo de afastamento
- Intervalos de confiança (95%) para previsões
- Acompanhamento do status da lesão
- Histórico completo de lesões

### Engajamento do Atleta
- Cálculo de índice de engajamento baseado em:
  - Frequência de escalada
  - Horas de prática
  - Grau de dificuldade alcançado
  - Tempo de prática
- Ponderação por importância estatística (Information Entropy)

### Exercícios Fisioterapêuticos
- Biblioteca de exercícios organizados por área corporal
- Vídeos hospedados externamente (YouTube, etc)
- Filtros por tipo, dificuldade e área afetada

## Modelo de Machine Learning

O sistema utiliza um modelo **XGBoost** treinado com:
- Validação cruzada estratificada (5 folds)
- Regressão quantílica para intervalos de confiança
- Framework MAPIE para conformalized prediction
- Métricas: MAE, RMSE, R²

## Segurança

- Senhas hasheadas com Bcrypt
- Autenticação JWT com refresh tokens opacos
- Validação obrigatória de variáveis de ambiente
- CORS configurável
- Verificação de email obrigatória
- Tokens de refresh de uso único (revogados após uso)

## Uso Acadêmico

Este projeto foi desenvolvido para fins educacionais e de pesquisa. Sinta-se livre para:

- Estudar o código
- Usar como referência para seus projetos acadêmicos
- Adaptar para suas necessidades de pesquisa

**Por favor, cite este trabalho se utilizá-lo em publicações acadêmicas.**

## Licença

Este projeto está licenciado sob a **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License**.

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)

**Isso significa que você pode:**
- Compartilhar e copiar o material
- Adaptar e modificar o código

**Sob as seguintes condições:**
- **Atribuição**: Você deve dar crédito apropriado ao autor original
- **Não Comercial**: Não pode usar para fins comerciais ou lucrativos
- **CompartilhaIgual**: Adaptações devem usar a mesma licença

Para mais detalhes, veja o arquivo [LICENSE](LICENSE).

## Contato

**Autor**: Diego Malta  
**Instituição**: [Sua Instituição]  
**Ano**: 2025

## Contribuições

Este é um projeto acadêmico. Sugestões e discussões são bem-vindas através das Issues do GitHub.

---

**Nota**: Este sistema foi desenvolvido para fins de pesquisa e educação. Não substitui orientação médica profissional. Sempre consulte profissionais de saúde qualificados para diagnóstico e tratamento de lesões.
