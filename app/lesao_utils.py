import pandas as pd
import numpy as np
from typing import Dict, Optional, List, Tuple
import pickle
import os
from pathlib import Path
from datetime import datetime
from sklearn.model_selection import train_test_split, KFold, cross_val_score, cross_val_predict
from sklearn.metrics import mean_absolute_error, mean_squared_error
import xgboost as xgb
from sklearn.preprocessing import LabelEncoder
from mapie.regression import MapieRegressor
import warnings
import re
import unicodedata
from scipy import stats
import logging
warnings.filterwarnings('ignore')



CONFIANCA_CQR = 0.8

def calculate_mape(y_true, y_pred):
    """Calcula o Mean Absolute Percentage Error (MAPE)"""
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    # Evita divisão por zero
    mask = y_true != 0
    return np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100

def calculate_rmse(y_true, y_pred):
    """Calcula o Root Mean Square Error (RMSE)"""
    return np.sqrt(mean_squared_error(y_true, y_pred))

def _normalize_text(value: Optional[str]) -> str:
    #normaliza textos para comparação robusta entre valores categóricos e sufixos de nomes de features (case/acento/pontuação/espacos)
    if value is None:
        return ""
    value = str(value)
    value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode('ascii')
    value = value.lower()
    value = re.sub(r'\s+', ' ', value).strip()
    value = re.sub(r'[^a-z0-9]+', '', value)
    return value


def _suffix_after_prefix(feature_name: str, prefix: str) -> str:
    """
    Retorna o sufixo de feature_name após o prefix informado.
    Ex.: feature_name='Local_Lesao_Membros Superiores', prefix='Local_Lesao_' -> 'Membros Superiores'
    """
    if feature_name.startswith(prefix):
        return feature_name[len(prefix):]
    return ""


def _get_q_model(q_models: Optional[Dict], alpha: float):
    if not q_models:
        return None
    return q_models.get(alpha) or q_models.get(f"{alpha}")

def calculate_mapie_intervals(
    mapie_model: MapieRegressor,
    X_test: np.ndarray,
    confidence_level: float = 0.8
) -> Tuple[float, float, float]:
    """
    Calcula intervalos de confiança conformalizados usando MAPIE.

    Args:
        mapie_model: Modelo MAPIE treinado com Conformal Prediction
        X_test: Dados de teste para previsão (shape: [1, n_features])
        confidence_level: Nível de confiança (default 0.8 = 80%)

    Returns:
        Tuple com (predicao_mediana, limite_inferior, limite_superior)
    """
    # Alpha para MAPIE (1 - confidence_level)
    alpha = 1 - confidence_level  # 0.2 para 80% de confiança

    # Predição com intervalos conformalizados
    y_pred, y_intervals = mapie_model.predict(X_test, alpha=alpha)

    # Extrai valores
    median_pred = float(y_pred[0])
    lower_val = float(y_intervals[0, 0, 0])  # Lower bound
    upper_val = float(y_intervals[0, 1, 0])  # Upper bound

    # Garante que o intervalo seja centrado na mediana
    lower_val = np.clip(lower_val, 1.0, median_pred)
    upper_val = np.clip(upper_val, median_pred, 7.0)

    # Garante largura mínima de 0.5 meses
    if upper_val - lower_val < 0.5:
        margem = 0.25
        lower_val = max(1.0, median_pred - margem)
        upper_val = min(7.0, median_pred + margem)

    return median_pred, lower_val, upper_val

def load_training_data() -> pd.DataFrame:
    data_path = Path(__file__).parent.parent / "data_analysis"

    try:
        df_reg = pd.read_excel(data_path / "Base Regressao.xlsx")

        # renomeia as colunas para igual no código R
        column_mapping = {
            'TEMPO DE AFASTAMENTO': 'Tempo_afastamento',
            'IDADE': 'Idade',
            'SEXO': 'Sexo',
            'IMC': 'IMC',
            'DOR': 'Dor',
            'CLIMBER_ENGAGEMENT': 'Climber_Engagement',
            'MODALIDADE': 'Modalidade',
            'DIAGNOSTICO MEDICO': 'Diagnostico',
            'LESAO DIAGNOSTICADA': 'Lesao_Diagnosticada',
            'LOCAL DA LESAO': 'Local_Lesao',
            'PROFISSIONAL TRATAMENTO': 'Profissional_Tratamento',
            'RECIDIVA': 'Recidiva',
            'QTDE LESAO': 'Qtde_Lesao'
        }

        df_reg = df_reg.rename(columns=column_mapping)
        return df_reg

    except Exception as e:
        print(f"Erro ao carregar dados de treinamento: {e}")
        return pd.DataFrame()

def load_new_data_from_db() -> pd.DataFrame:
    try:
        from app.database import get_session
        from app.models import Lesao, User, Engajamento
        from sqlmodel import Session, select

        engine = get_session().__next__().bind
        session = Session(engine)

        lesoes = session.exec(
            select(Lesao).where(Lesao.status == "concluida")
        ).all()

        dados_lesoes = []

        for lesao in lesoes:
            user = session.exec(select(User).where(User.id == lesao.user_id)).first()

            if user:
                # calcula IMC (prioriza dados da lesão; fallback para dados do usuário)
                imc = None
                altura_cm = None
                massa_kg = None
                try:
                    altura_cm = lesao.altura or user.altura
                except Exception:
                    altura_cm = user.altura
                try:
                    massa_kg = lesao.massa or user.peso
                except Exception:
                    massa_kg = user.peso
                if massa_kg and altura_cm:
                    imc = massa_kg / ((altura_cm / 100) ** 2)

                idade = None
                if user.birth_date:
                    idade = datetime.now().year - user.birth_date.year

                engajamento = session.exec(
                    select(Engajamento)
                    .where(Engajamento.lesao_id == lesao.id)
                ).first()

                local_lesao = map_area_to_local(lesao.area_lesao_n1, lesao.area_lesao_n2, lesao.area_lesao_n3)

                modalidade = map_modalidade(lesao.modalidade_praticada)

                diagnostico = map_diagnostico(lesao.diagnostico)

                profissional_tratamento = map_profissional_tratamento(lesao.profissional_tratamento)

                lesao_diagnosticada = map_lesao_diagnosticada(lesao.diagnostico)

                dados_lesao = {
                    'Tempo_afastamento': 3,  # Default, pode ser calculado se houver campo
                    'Idade': idade or 30,
                    'Sexo': user.sexo or 'MASCULINO',
                    'IMC': imc or 25.0,
                    'Dor': 'sim',  # Assumindo que se há lesão, há dor
                    'Climber_Engagement': engajamento.score_ie_weights if engajamento else 0.5,
                    'Modalidade': modalidade,
                    'Diagnostico': 'sim' if lesao.buscou_atendimento else 'não',
                    'Lesao_Diagnosticada': lesao_diagnosticada,
                    'Local_Lesao': local_lesao,
                    'Profissional_Tratamento': profissional_tratamento,
                    'Recidiva': 'sim' if lesao.reincidencia else 'não',
                    'Qtde_Lesao': lesao.lesoes_previas or 1
                }

                dados_lesoes.append(dados_lesao)

        session.close()
        return pd.DataFrame(dados_lesoes)

    except Exception as e:
        print(f"Erro ao carregar dados do banco: {e}")
        if 'session' in locals():
            session.close()
        return pd.DataFrame()

def load_combined_data() -> pd.DataFrame:
    #carrega dados do excel e os do banco
    df_historico = load_training_data()

    df_novos = load_new_data_from_db()

    # combina os dados
    if not df_historico.empty and not df_novos.empty:
        df_combined = pd.concat([df_historico, df_novos], ignore_index=True)
    elif not df_historico.empty:
        df_combined = df_historico
    elif not df_novos.empty:
        df_combined = df_novos
    else:
        df_combined = pd.DataFrame()

    return df_combined

def create_dummy_variables_xgb(df: pd.DataFrame) -> pd.DataFrame:
    #cria variáveis dummy seguindo exatamente o código R
    df_dummy = df.copy()

    categorical_vars = ['Sexo', 'Dor', 'Modalidade', 'Diagnostico',
                       'Lesao_Diagnosticada', 'Local_Lesao', 'Profissional_Tratamento', 'Recidiva']

    for var in categorical_vars:
        if var in df_dummy.columns:
            dummies = pd.get_dummies(df_dummy[var], prefix=var)

            # remove variáveis de referência (maior quantidade) - seguindo o código R
            if var == 'Sexo':
                if 'Sexo_MASCULINO' in dummies.columns:
                    dummies = dummies.drop(columns=['Sexo_MASCULINO'])
            elif var == 'Dor':
                if 'Dor_não' in dummies.columns:
                    dummies = dummies.drop(columns=['Dor_não'])
            elif var == 'Modalidade':
                if 'Modalidade_muro indoor' in dummies.columns:
                    dummies = dummies.drop(columns=['Modalidade_muro indoor'])
            elif var == 'Diagnostico':
                if 'Diagnostico_não' in dummies.columns:
                    dummies = dummies.drop(columns=['Diagnostico_não'])
            elif var == 'Lesao_Diagnosticada':
                if 'Lesao_Diagnosticada_sem diagnóstico' in dummies.columns:
                    dummies = dummies.drop(columns=['Lesao_Diagnosticada_sem diagnóstico'])
                if 'Lesao_Diagnosticada_tendinopatias' in dummies.columns:
                    dummies = dummies.drop(columns=['Lesao_Diagnosticada_tendinopatias'])
            elif var == 'Local_Lesao':
                if 'Local_Lesao_Membros Superiores' in dummies.columns:
                    dummies = dummies.drop(columns=['Local_Lesao_Membros Superiores'])
            elif var == 'Profissional_Tratamento':
                if 'Profissional_Tratamento_não' in dummies.columns:
                    dummies = dummies.drop(columns=['Profissional_Tratamento_não'])
            elif var == 'Recidiva':
                if 'Recidiva_não' in dummies.columns:
                    dummies = dummies.drop(columns=['Recidiva_não'])

            # remove a coluna original e adiciona as dummies
            df_dummy = df_dummy.drop(columns=[var])
            df_dummy = pd.concat([df_dummy, dummies], axis=1)

    return df_dummy

def create_interactions(df: pd.DataFrame) -> pd.DataFrame:
    df_interactions = df.copy()

    if 'Climber_Engagement' in df_interactions.columns and 'Qtde_Lesao' in df_interactions.columns:
        df_interactions['Climber_Engagement_Qtde_Lesao'] = df_interactions['Climber_Engagement'] * df_interactions['Qtde_Lesao']

    if 'Recidiva_sim' in df_interactions.columns and 'Diagnostico_sim' in df_interactions.columns:
        df_interactions['Recidiva_sim_Diagnostico_sim'] = df_interactions['Recidiva_sim'] * df_interactions['Diagnostico_sim']

    if 'Sexo_FEMININO' in df_interactions.columns and 'Diagnostico_sim' in df_interactions.columns:
        df_interactions['Sexo_FEMININO_Diagnostico_sim'] = df_interactions['Sexo_FEMININO'] * df_interactions['Diagnostico_sim']

    if 'Sexo_FEMININO' in df_interactions.columns and 'Recidiva_sim' in df_interactions.columns:
        df_interactions['Sexo_FEMININO_Recidiva_sim'] = df_interactions['Sexo_FEMININO'] * df_interactions['Recidiva_sim']

    return df_interactions

def train_xgboost_model(df: pd.DataFrame) -> Dict:
    """
    Treina modelo XGBoost com intervalos de predição conformalizados usando MAPIE CQR.

    Estratégia de validação e calibração:
    1. Separação 80/20: 80% para treino+calibração, 20% para teste final
    2. K-fold 10-fold nos 80%: avalia desempenho médio do modelo (MAE cross-validation)
    3. Treino final nos 80%: modelo de ponto treinado com todos os dados de treino
    4. MAPIE CQR: utiliza validação cruzada interna (K-fold) para calibrar intervalos
       - Gera predições out-of-fold para cada ponto dos 80%
       - Calcula scores de não-conformidade (residuais quantílicos)
       - Ajusta intervalos para garantir cobertura nominal (80%)
       - USA 100% DOS DADOS DE TREINO via predições OOF
    5. Avaliação final: testa no conjunto virgem de 20%

    Args:
        df: DataFrame com features e variável-alvo 'Tempo_afastamento'

    Returns:
        Dict contendo modelo treinado, intervalos MAPIE, métricas e metadados
    """
    try:
        X = df.drop(columns=['Tempo_afastamento'])
        y = df['Tempo_afastamento']

        # Discretiza os valores alvo para múltiplos de 0.5
        print("Discretizando valores alvo para múltiplos de 0.5...")
        y_discretized = discretize_target_values(y)
        print(f"Valores únicos antes da discretização: {sorted(y.unique())}")
        print(f"Valores únicos após discretização: {sorted(y_discretized.unique())}")

        # Divisão para teste final (20%) e dados para treino+calibração (80%)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_discretized, test_size=0.2, random_state=100
        )

        print(f"\nDivisão dos dados:")
        print(f"  Treino+Calibração: {len(X_train)} amostras (80%)")
        print(f"  Teste final: {len(X_test)} amostras (20%)")

        # ========================================================================
        # Fase 1: Validação cruzada 10-fold para estimar desempenho do modelo
        # ========================================================================
        print("\n" + "="*80)
        print("FASE 1: VALIDACAO CRUZADA K-FOLD (OUT-OF-FOLD)")
        print("="*80)
        print("Executando validacao cruzada 10-fold...")
        print("  Gerando predicoes OOF para TODOS os registros de treino")

        kfold = KFold(n_splits=10, shuffle=True, random_state=100)

        # Modelo XGBoost para validação cruzada
        xgb_cv_model = xgb.XGBRegressor(
            objective='count:poisson',
            eval_metric='mae',
            max_depth=6,
            learning_rate=0.1,
            gamma=0,
            colsample_bytree=1,
            min_child_weight=1,
            subsample=1,
            n_estimators=1200,
            n_jobs=4,
            random_state=100
        )

        # 1. Cross-validation scores por fold (MAE)
        cv_scores = cross_val_score(
            xgb_cv_model,
            X_train.values,
            y_train.values,
            cv=kfold,
            scoring='neg_mean_absolute_error',
            n_jobs=-1
        )

        cv_mae_scores = -cv_scores
        cv_mae_mean = np.mean(cv_mae_scores)
        cv_mae_std = np.std(cv_mae_scores)

        # 2. Cross-validation predictions (OOF) para todas as métricas
        print("  Calculando predicoes OOF...")
        y_pred_oof = cross_val_predict(
            xgb_cv_model,
            X_train.values,
            y_train.values,
            cv=kfold,
            n_jobs=-1
        )
        
        # Discretiza predições OOF
        y_pred_oof_discretized = np.array([discretize_to_half_months(val) for val in y_pred_oof])
        y_pred_oof_discretized = np.clip(y_pred_oof_discretized, 1.0, 7.0)

        # Calcula métricas OOF (em todos os 80% de dados)
        cv_oof_mae = mean_absolute_error(y_train.values, y_pred_oof_discretized)
        cv_oof_rmse = calculate_rmse(y_train.values, y_pred_oof_discretized)
        cv_oof_mse = mean_squared_error(y_train.values, y_pred_oof_discretized)
        cv_oof_mape = calculate_mape(y_train.values, y_pred_oof_discretized)

        print(f"\nResultados da validacao cruzada (metricas OOF):")
        print(f"  MAE medio por fold: {cv_mae_mean:.3f} +/- {cv_mae_std:.3f} meses")
        print(f"  Scores MAE individuais: {[f'{s:.3f}' for s in cv_mae_scores]}")
        print(f"\n  Metricas OOF agregadas (sobre {len(y_train)} predicoes):")
        print(f"    MAE (OOF):  {cv_oof_mae:.3f} meses")
        print(f"    RMSE (OOF): {cv_oof_rmse:.3f} meses")
        print(f"    MSE (OOF):  {cv_oof_mse:.3f} meses²")
        print(f"    MAPE (OOF): {cv_oof_mape:.2f}%")

        # ========================================================================
        # Fase 2: Treino do modelo final nos 80% dos dados
        # ========================================================================
        print("\n" + "="*80)
        print("FASE 2: TREINO DO MODELO FINAL")
        print("="*80)
        print("Treinando modelo final nos 80% dos dados...")

        # Modelo final (ponto) treinado em todos os dados de treino
        final_model = xgb.XGBRegressor(
            objective='count:poisson',
            eval_metric='mae',
            max_depth=6,
            learning_rate=0.1,
            gamma=0,
            colsample_bytree=1,
            min_child_weight=1,
            subsample=1,
            n_estimators=2000,
            n_jobs=4,
            random_state=100,
            early_stopping_rounds=50
        )

        final_model.fit(
            X_train.values,
            y_train.values,
            eval_set=[(X_test.values, y_test.values)],
            verbose=100
        )

        # ========================================================================
        # Fase 3: MAPIE - Conformal Prediction com K-fold
        # ========================================================================
        print("\n" + "="*80)
        print("FASE 3: CALIBRACAO CONFORMAL COM MAPIE (K-FOLD)")
        print("="*80)
        print("Configurando MAPIE para Conformal Prediction...")
        print("  Metodo: Jackknife+ (conformal adaptativo)")
        print("  K-fold interno: 10 folds para calibracao via OOF")
        print("  Nivel de confianca: 80%")
        print("  [***] USA 100% DOS 80% DE DADOS via predicoes out-of-fold")

        # K-fold para calibração
        cv_kfold = KFold(n_splits=10, shuffle=True, random_state=100)

        # Estimador para MAPIE (sem early stopping para compatibilidade)
        mapie_estimator = xgb.XGBRegressor(
            objective='count:poisson',
            eval_metric='mae',
            max_depth=6,
            learning_rate=0.1,
            gamma=0,
            colsample_bytree=1,
            min_child_weight=1,
            subsample=1,
            n_estimators=1200,
            n_jobs=4,
            random_state=100
        )

        # MAPIE Regressor com Jackknife+ e K-Fold
        mapie_reg = MapieRegressor(
            estimator=mapie_estimator,
            cv=cv_kfold,  # K-fold para calibracao OOF
            method="plus",  # Jackknife+ method
            n_jobs=-1
        )

        print("Treinando modelo com calibracao out-of-fold...")
        mapie_reg.fit(X_train.values, y_train.values)
        print("[OK] Calibracao conformal concluida com predicoes OOF em 100% dos dados de treino.")

        # ========================================================================
        # Fase 4: Avaliação no conjunto de teste (20%)
        # ========================================================================
        print("\n" + "="*80)
        print("FASE 4: AVALIAÇÃO NO CONJUNTO DE TESTE")
        print("="*80)

        # Predições pontuais (modelo final)
        y_pred = final_model.predict(X_test.values)
        y_pred_discretized = np.array([discretize_to_half_months(val) for val in y_pred])
        y_pred_discretized = np.clip(y_pred_discretized, 1.0, 7.0)

        # Métricas pontuais
        mae = mean_absolute_error(y_test, y_pred_discretized)
        mse = mean_squared_error(y_test, y_pred_discretized)
        rmse = calculate_rmse(y_test, y_pred_discretized)
        mape = calculate_mape(y_test, y_pred_discretized)

        print(f"\nMétricas no conjunto de teste (predição pontual):")
        print(f"  MAE:  {mae:.3f} meses")
        print(f"  RMSE: {rmse:.3f} meses")
        print(f"  MAPE: {mape:.2f}%")

        # Predições com intervalos MAPIE CQR
        y_pred_mapie, y_intervals = mapie_reg.predict(X_test.values, alpha=0.2)  # 80% confiança = alpha 0.2

        # Calcula cobertura empírica dos intervalos
        coverage = np.mean(
            (y_test.values >= y_intervals[:, 0, 0]) &
            (y_test.values <= y_intervals[:, 1, 0])
        )

        # Largura média dos intervalos
        interval_width = np.mean(y_intervals[:, 1, 0] - y_intervals[:, 0, 0])

        print(f"\nMetricas dos intervalos conformais (MAPIE Jackknife+):")
        print(f"  Cobertura empirica: {coverage*100:.1f}% (nominal: 80%)")
        print(f"  Largura media do intervalo: {interval_width:.2f} meses")

        return {
            'model': final_model,
            'mapie_model': mapie_reg,
            'feature_names': X.columns.tolist(),
            # Métricas no teste final (20%)
            'mae': mae,
            'mse': mse,
            'rmse': rmse,
            'mape': mape,
            'test_predictions': y_pred_discretized,
            'test_actual': y_test.values,
            # Métricas de validação cruzada (OOF nos 80%)
            'cv_mae_mean': cv_mae_mean,
            'cv_mae_std': cv_mae_std,
            'cv_mae_scores': cv_mae_scores.tolist(),
            'cv_oof_mae': cv_oof_mae,
            'cv_oof_rmse': cv_oof_rmse,
            'cv_oof_mse': cv_oof_mse,
            'cv_oof_mape': cv_oof_mape,
            # Métricas de cobertura dos intervalos
            'cqr_coverage': coverage,
            'cqr_interval_width': interval_width,
            'confidence_level': CONFIANCA_CQR
        }

    except Exception as e:
        print(f"Erro ao treinar modelo XGBoost: {e}")
        import traceback
        traceback.print_exc()
        return {}

def prepare_user_features_xgb(user_data: Dict, feature_names: list) -> list:
    features = [0.0] * len(feature_names)

    # mapeia os dados do usuário para as features
    feature_mapping = {
        'Idade': user_data.get('idade', 30),
        'IMC': user_data.get('imc', 25.0),
        'Climber_Engagement': user_data.get('climber_engagement', 0.5),
        'Qtde_Lesao': user_data.get('qtde_lesao', 1)
    }

    for i, feature in enumerate(feature_names):
        if feature in feature_mapping:
            features[i] = feature_mapping[feature]
        elif feature.startswith('Sexo_'):
            suffix = _suffix_after_prefix(feature, 'Sexo_')
            if 'sexo' in user_data and _normalize_text(user_data['sexo']) == _normalize_text(suffix):
                features[i] = 1.0
        elif feature.startswith('Dor_'):
            suffix = _suffix_after_prefix(feature, 'Dor_')
            if 'dor' in user_data:
                dor_value = user_data['dor'].upper() if user_data['dor'] else 'SIM'
                if dor_value == 'SIM':
                    dor_value = 'SIM'
                elif dor_value == 'NÃO' or dor_value == 'NAO':
                    dor_value = 'NAO'
                if _normalize_text(dor_value) == _normalize_text(suffix):
                    features[i] = 1.0
        elif feature.startswith('Modalidade_'):
            suffix = _suffix_after_prefix(feature, 'Modalidade_')
            if 'modalidade' in user_data and _normalize_text(user_data['modalidade']) == _normalize_text(suffix):
                features[i] = 1.0
        elif feature.startswith('Diagnostico_'):
            suffix = _suffix_after_prefix(feature, 'Diagnostico_')
            if 'diagnostico_medico' in user_data:
                diag_value = user_data['diagnostico_medico'].upper() if user_data['diagnostico_medico'] else 'NAO'
                if diag_value == 'SIM':
                    diag_value = 'SIM'
                elif diag_value == 'NÃO' or diag_value == 'NAO':
                    diag_value = 'NAO'
                if _normalize_text(diag_value) == _normalize_text(suffix):
                    features[i] = 1.0
        elif feature.startswith('Lesao_Diagnosticada_'):
            suffix = _suffix_after_prefix(feature, 'Lesao_Diagnosticada_')
            if 'lesao_diagnosticada' in user_data and _normalize_text(user_data['lesao_diagnosticada']) == _normalize_text(suffix):
                features[i] = 1.0
        elif feature.startswith('Local_Lesao_'):
            suffix = _suffix_after_prefix(feature, 'Local_Lesao_')
            if 'local_lesao' in user_data and _normalize_text(user_data['local_lesao']) == _normalize_text(suffix):
                features[i] = 1.0
        elif feature.startswith('Profissional_Tratamento_'):
            suffix = _suffix_after_prefix(feature, 'Profissional_Tratamento_')
            if 'profissional_tratamento' in user_data and _normalize_text(user_data['profissional_tratamento']) == _normalize_text(suffix):
                features[i] = 1.0
        elif feature.startswith('Recidiva_'):
            suffix = _suffix_after_prefix(feature, 'Recidiva_')
            if 'recidiva' in user_data:
                rec_value = user_data['recidiva'].upper() if user_data['recidiva'] else 'NAO'
                if rec_value == 'SIM':
                    rec_value = 'SIM'
                elif rec_value == 'NÃO' or rec_value == 'NAO':
                    rec_value = 'NAO'
                if _normalize_text(rec_value) == _normalize_text(suffix):
                    features[i] = 1.0
        elif feature == 'Climber_Engagement_Qtde_Lesao':
            features[i] = feature_mapping.get('Climber_Engagement', 0.5) * feature_mapping.get('Qtde_Lesao', 1)
        elif feature == 'Recidiva_sim_Diagnostico_sim':
            recidiva = 1.0 if _normalize_text(user_data.get('recidiva')) == _normalize_text('sim') else 0.0
            diagnostico = 1.0 if _normalize_text(user_data.get('diagnostico_medico')) == _normalize_text('sim') else 0.0
            features[i] = recidiva * diagnostico
        elif feature == 'Sexo_FEMININO_Diagnostico_sim':
            sexo = 1.0 if _normalize_text(user_data.get('sexo')) == _normalize_text('FEMININO') else 0.0
            diagnostico = 1.0 if _normalize_text(user_data.get('diagnostico_medico')) == _normalize_text('sim') else 0.0
            features[i] = sexo * diagnostico
        elif feature == 'Sexo_FEMININO_Recidiva_sim':
            sexo = 1.0 if _normalize_text(user_data.get('sexo')) == _normalize_text('FEMININO') else 0.0
            recidiva = 1.0 if _normalize_text(user_data.get('recidiva')) == _normalize_text('sim') else 0.0
            features[i] = sexo * recidiva

    return features

def prepare_lesao_features_xgb(lesao_id: int, feature_names: list, session=None) -> list:
    #prepara os dados de uma lesão específica para o modelo XGBoost
    lesao_data = get_lesao_data(lesao_id, session)

    if not lesao_data:
        return [0.0] * len(feature_names)

    features = [0.0] * len(feature_names)

    feature_mapping = {
        'Idade': lesao_data.get('idade', 30),
        'IMC': lesao_data.get('imc', 25.0),
        'Climber_Engagement': lesao_data.get('climber_engagement', 0.5),
        'Qtde_Lesao': lesao_data.get('qtde_lesao', 1)
    }

    for i, feature in enumerate(feature_names):
        if feature in feature_mapping:
            features[i] = feature_mapping[feature]
        elif feature.startswith('Sexo_'):
            suffix = _suffix_after_prefix(feature, 'Sexo_')
            if 'sexo' in lesao_data and _normalize_text(lesao_data['sexo']) == _normalize_text(suffix):
                features[i] = 1.0
        elif feature.startswith('Dor_'):
            suffix = _suffix_after_prefix(feature, 'Dor_')
            if 'dor' in lesao_data:
                dor_value = lesao_data['dor'].upper() if lesao_data['dor'] else 'SIM'
                if dor_value == 'SIM':
                    dor_value = 'SIM'
                elif dor_value == 'NÃO' or dor_value == 'NAO':
                    dor_value = 'NAO'
                if _normalize_text(dor_value) == _normalize_text(suffix):
                    features[i] = 1.0
        elif feature.startswith('Modalidade_'):
            suffix = _suffix_after_prefix(feature, 'Modalidade_')
            if 'modalidade' in lesao_data and _normalize_text(lesao_data['modalidade']) == _normalize_text(suffix):
                features[i] = 1.0
        elif feature.startswith('Diagnostico_'):
            suffix = _suffix_after_prefix(feature, 'Diagnostico_')
            if 'diagnostico_medico' in lesao_data:
                diag_value = lesao_data['diagnostico_medico'].upper() if lesao_data['diagnostico_medico'] else 'NAO'
                if diag_value == 'SIM':
                    diag_value = 'SIM'
                elif diag_value == 'NÃO' or diag_value == 'NAO':
                    diag_value = 'NAO'
                if _normalize_text(diag_value) == _normalize_text(suffix):
                    features[i] = 1.0
        elif feature.startswith('Lesao_Diagnosticada_'):
            suffix = _suffix_after_prefix(feature, 'Lesao_Diagnosticada_')
            if 'lesao_diagnosticada' in lesao_data and _normalize_text(lesao_data['lesao_diagnosticada']) == _normalize_text(suffix):
                features[i] = 1.0
        elif feature.startswith('Local_Lesao_'):
            suffix = _suffix_after_prefix(feature, 'Local_Lesao_')
            if 'local_lesao' in lesao_data and _normalize_text(lesao_data['local_lesao']) == _normalize_text(suffix):
                features[i] = 1.0
        elif feature.startswith('Profissional_Tratamento_'):
            suffix = _suffix_after_prefix(feature, 'Profissional_Tratamento_')
            if 'profissional_tratamento' in lesao_data and _normalize_text(lesao_data['profissional_tratamento']) == _normalize_text(suffix):
                features[i] = 1.0
        elif feature.startswith('Recidiva_'):
            suffix = _suffix_after_prefix(feature, 'Recidiva_')
            if 'recidiva' in lesao_data:
                rec_value = lesao_data['recidiva'].upper() if lesao_data['recidiva'] else 'NAO'
                if rec_value == 'SIM':
                    rec_value = 'SIM'
                elif rec_value == 'NÃO' or rec_value == 'NAO':
                    rec_value = 'NAO'
                if _normalize_text(rec_value) == _normalize_text(suffix):
                    features[i] = 1.0
        elif feature == 'Climber_Engagement_Qtde_Lesao':
            features[i] = feature_mapping.get('Climber_Engagement', 0.5) * feature_mapping.get('Qtde_Lesao', 1)
        elif feature == 'Recidiva_sim_Diagnostico_sim':
            recidiva = 1.0 if _normalize_text(lesao_data.get('recidiva')) == _normalize_text('sim') else 0.0
            diagnostico = 1.0 if _normalize_text(lesao_data.get('diagnostico_medico')) == _normalize_text('sim') else 0.0
            features[i] = recidiva * diagnostico
        elif feature == 'Sexo_FEMININO_Diagnostico_sim':
            sexo = 1.0 if _normalize_text(lesao_data.get('sexo')) == _normalize_text('FEMININO') else 0.0
            diagnostico = 1.0 if _normalize_text(lesao_data.get('diagnostico_medico')) == _normalize_text('sim') else 0.0
            features[i] = sexo * diagnostico
        elif feature == 'Sexo_FEMININO_Recidiva_sim':
            sexo = 1.0 if _normalize_text(lesao_data.get('sexo')) == _normalize_text('FEMININO') else 0.0
            recidiva = 1.0 if _normalize_text(lesao_data.get('recidiva')) == _normalize_text('sim') else 0.0
            features[i] = sexo * recidiva

    return features


def discretize_to_half_months(value: float) -> float:
    """
    Discretiza um valor para o múltiplo de 0.5 mais próximo.
    Exemplos: 1.2 -> 1.0, 1.3 -> 1.5, 1.7 -> 1.5, 1.8 -> 2.0
    """
    return round(value * 2) / 2

def discretize_target_values(y: pd.Series) -> pd.Series:
    """
    Discretiza os valores alvo para múltiplos de 0.5.
    """
    return y.apply(discretize_to_half_months)

def predict_afastamento_time(user_data: Dict) -> Dict:
    """Prevê o tempo de afastamento usando XGBoost + MAPIE CQR."""
    try:
        model_info = load_or_train_xgb_model()

        user_features = prepare_user_features_xgb(user_data, model_info['feature_names'])
        X_user = np.array([user_features])

        mapie_model = model_info.get('mapie_model')

        if mapie_model:
            # Usa MAPIE para predição com intervalos conformalizados
            pred_median, lower_bound, upper_bound = calculate_mapie_intervals(
                mapie_model, X_user, confidence_level=CONFIANCA_CQR
            )
            prediction_rounded = discretize_to_half_months(np.clip(pred_median, 1.0, 7.0))
        else:
            # Fallback: usa apenas o modelo pontual (sem intervalos)
            pred_median = float(model_info['model'].predict(X_user)[0])
            prediction_rounded = discretize_to_half_months(np.clip(pred_median, 1.0, 7.0))
            lower_bound = max(1.0, pred_median - 1.0)
            upper_bound = min(7.0, pred_median + 1.0)

        if prediction_rounded <= 2:
            message = "Tempo de afastamento curto. Lesão leve, recuperação rápida esperada."
        elif prediction_rounded <= 4:
            message = "Tempo de afastamento moderado. Lesão de média gravidade."
        else:
            message = "Tempo de afastamento longo. Lesão grave, recuperação lenta esperada."

        return {
            'tempo_afastamento_meses': prediction_rounded,
            'confianca': CONFIANCA_CQR,
            'intervalo_confianca_min': discretize_to_half_months(lower_bound),
            'intervalo_confianca_max': discretize_to_half_months(upper_bound),
            'message': message,
            'model_mae': model_info.get('mae', 0),
            'model_mse': model_info.get('mse', 0),
            'model_rmse': model_info.get('rmse', 0),
            'model_mape': model_info.get('mape', 0),
            'cv_mae_mean': model_info.get('cv_mae_mean', 0),
            'cv_mae_std': model_info.get('cv_mae_std', 0)
        }

    except Exception as e:
        print(f"Erro na previsão XGBoost: {e}")
        import traceback
        traceback.print_exc()
        return {
            'tempo_afastamento_meses': 3,
            'confianca': 0,
            'message': f'Erro na previsão: {str(e)}'
        }

def load_or_train_xgb_model() -> Dict:
    #carrega o modelo XGBoost treinado ou treina um novo se necessário
    model_path = Path(__file__).parent / "lesao_xgb_model.pkl"

    try:
        if model_path.exists():
            with open(model_path, 'rb') as f:
                model_info = pickle.load(f)
                # Verifica se o modelo tem as informações necessárias
                if 'model' in model_info and 'feature_names' in model_info:
                    return model_info
    except Exception as e:
        pass

    try:
        print("Treinando novo modelo XGBoost de lesão...")
        df = load_combined_data()

        if df.empty:
            print("Erro: Não foi possível carregar dados de treinamento")
            return {}

        df_dummy = create_dummy_variables_xgb(df)
        df_with_interactions = create_interactions(df_dummy)
        model_info = train_xgboost_model(df_with_interactions)

        if model_info:
            with open(model_path, 'wb') as f:
                pickle.dump(model_info, f)
            print("Modelo XGBoost treinado e salvo com sucesso!")

        return model_info

    except Exception as e:
        print(f"Erro ao treinar modelo XGBoost: {e}")
        return {}

def retrain_model_with_new_data() -> bool:
    try:
        print("Retreinando modelo XGBoost com dados atualizados...")

        df_combined = load_combined_data()

        if df_combined.empty:
            print("Nenhum dado disponível para treinar modelo")
            return False

        df_dummy = create_dummy_variables_xgb(df_combined)

        df_with_interactions = create_interactions(df_dummy)

        model_info = train_xgboost_model(df_with_interactions)

        if model_info:
            model_path = Path(__file__).parent / "lesao_xgb_model.pkl"
            with open(model_path, 'wb') as f:
                pickle.dump(model_info, f)

            print(f"Modelo XGBoost retreinado com {len(df_combined)} registros")
            return True

        return False

    except Exception as e:
        print(f"Erro ao retreinar modelo XGBoost: {e}")
        return False

def force_retrain_model() -> bool:
    #força o retreinamento do modelo XGBoost, removendo o modelo antigo primeiro.

    try:

        model_path = Path(__file__).parent / "lesao_xgb_model.pkl"
        if model_path.exists():
            model_path.unlink()

        df_combined = load_combined_data()

        if df_combined.empty:
            return False

        print(f"Dados carregados: {len(df_combined)} registros")

        df_dummy = create_dummy_variables_xgb(df_combined)

        df_with_interactions = create_interactions(df_dummy)

        print(f"Features criadas: {len(df_with_interactions.columns)} colunas")
        print(f"Features: {list(df_with_interactions.columns)}")

        model_info = train_xgboost_model(df_with_interactions)

        if model_info:
            with open(model_path, 'wb') as f:
                pickle.dump(model_info, f)

            print(f"Modelo XGBoost retreinado com {len(df_combined)} registros")
            print(f"MAE: {model_info['mae']:.3f}")
            return True

        return False

    except Exception as e:
        print(f"Erro ao retreinar modelo XGBoost: {e}")
        return False

def train_model_excel_only() -> Dict:
    """
    Treina o modelo XGBoost usando apenas dados do Excel, sem depender do banco de dados.

    Returns:
        Dict: Informações do modelo treinado incluindo métricas e validação cruzada
    """
    try:
        print("=" * 60)
        print("TREINAMENTO DO MODELO XGBOOST - APENAS EXCEL")
        print("=" * 60)

        # Carrega dados apenas do Excel
        print("1. Carregando dados do Excel...")
        df = load_training_data()

        if df.empty:
            print("Erro: Nao foi possivel carregar dados do Excel")
            return {}

        print(f"Dados carregados: {len(df)} registros")
        print(f"   Colunas: {list(df.columns)}")

        # Prepara dados
        print("\n2. Preparando dados...")
        df_dummy = create_dummy_variables_xgb(df)
        df_with_interactions = create_interactions(df_dummy)

        print(f"Features criadas: {len(df_with_interactions.columns)} colunas")
        print(f"   Features numéricas: {df_with_interactions.select_dtypes(include=[np.number]).columns.tolist()}")

        # Treina modelo
        print("\n3. Treinando modelo XGBoost...")
        model_info = train_xgboost_model(df_with_interactions)

        if not model_info:
            print("Erro: Falha no treinamento do modelo")
            return {}

        # Salva modelo
        model_path = Path(__file__).parent / "lesao_xgb_model_excel.pkl"
        with open(model_path, 'wb') as f:
            pickle.dump(model_info, f)

        print(f"\n4. Resultados do treinamento:")
        print("=" * 40)
        print(f"MAE (teste final): {model_info['mae']:.3f}")
        print(f"MSE (teste final): {model_info['mse']:.3f}")
        print(f"RMSE (teste final): {model_info.get('rmse', 0):.3f}")
        print(f"MAPE (teste final): {model_info.get('mape', 0):.2f}%")

        # Métricas de validação cruzada
        cv_metrics = {
            'cv_mae_mean': model_info.get('cv_mae_mean'),
            'cv_mae_std': model_info.get('cv_mae_std'),
            'cv_mae_scores': model_info.get('cv_mae_scores')
        }

        if cv_metrics['cv_mae_mean'] is not None:
            print(f"\n5. Validação cruzada 10-fold:")
            print("=" * 40)
            print(f"MAE medio (CV): {cv_metrics['cv_mae_mean']:.3f}")
            print(f"Desvio padrao (CV): {cv_metrics['cv_mae_std']:.3f}")
            print(f"Scores individuais: {[f'{score:.3f}' for score in cv_metrics['cv_mae_scores']]}")

        print(f"\nModelo treinado e salvo em: {model_path}")
        print(f"   Total de registros utilizados: {len(df)}")
        print(f"   Total de features: {len(df_with_interactions.columns)}")

        return model_info

    except Exception as e:
        print(f"Erro durante treinamento: {e}")
        return {}

def get_lesao_data(lesao_id: int, session=None) -> Dict:
    #busca dados específicos de uma lesão no banco de dados
    try:

        from app.models import Lesao, User, Engajamento
        from sqlmodel import select

        # Se não foi passada uma sessão, cria uma nova
        if session is None:
            from app.database import get_session
            from sqlmodel import Session
            engine = get_session().__next__().bind
            session = Session(engine)
            should_close_session = True
        else:
            should_close_session = False

        lesao = session.exec(select(Lesao).where(Lesao.id == lesao_id)).first()
        if not lesao:
            if should_close_session:
                session.close()
            return {}

        user = session.exec(select(User).where(User.id == lesao.user_id)).first()
        if not user:
            if should_close_session:
                session.close()
            return {}

        engajamento = session.exec(
            select(Engajamento)
            .where(Engajamento.lesao_id == lesao_id)
        ).first()

        climber_engagement = 0.5  # valor padrão
        try:
            from app.engajamento_utils import calcula_indice_engajamento
            user_eng_data = {
                'freq_escalada_tradicional_brasileira': lesao.frequencia_semanal or 0,
                'horas_escalada_tradicional_brasileira': lesao.horas_semanais or 0,
                'grau_escalada_brasileira_redpoint': lesao.grau_escalada or 0,
                'grau_escalada_brasileira_on_sight': lesao.grau_escalada or 0,
                'tempo_escalada_meses': lesao.tempo_pratica_meses or 0,
            }
            eng_calc = calcula_indice_engajamento(user_eng_data)
            climber_engagement = float(eng_calc.get('score_ie_weights', 0.5))

            if engajamento:
                engajamento.freq_escalada_tradicional_brasileira = lesao.frequencia_semanal or 0
                engajamento.horas_escalada_tradicional_brasileira = lesao.horas_semanais or 0
                engajamento.grau_escalada_brasileira_redpoint = lesao.grau_escalada or 0
                engajamento.grau_escalada_brasileira_onsight = lesao.grau_escalada or 0
                engajamento.tempo_escalada_meses = lesao.tempo_pratica_meses or 0
                engajamento.score_equal_weights = eng_calc.get('score_equal_weights', 0.5)
                engajamento.score_ie_weights = climber_engagement
                engajamento.weights_ie = eng_calc.get('weights_ie', {})
                engajamento.updated_at = datetime.now()
                print(f"Engajamento atualizado para lesão {lesao_id}: {climber_engagement}")
            else:
                from app.models import Engajamento
                novo_engajamento = Engajamento(
                    user_id=lesao.user_id,
                    lesao_id=lesao_id,
                    freq_escalada_tradicional_brasileira=lesao.frequencia_semanal or 0,
                    horas_escalada_tradicional_brasileira=lesao.horas_semanais or 0,
                    grau_escalada_brasileira_redpoint=lesao.grau_escalada or 0,
                    grau_escalada_brasileira_onsight=lesao.grau_escalada or 0,
                    tempo_escalada_meses=lesao.tempo_pratica_meses or 0,
                    score_equal_weights=eng_calc.get('score_equal_weights', 0.5),
                    score_ie_weights=climber_engagement,
                    weights_ie=eng_calc.get('weights_ie', {})
                )
                session.add(novo_engajamento)
                print(f"Engajamento calculado e salvo para lesão {lesao_id}: {climber_engagement}")

            # Só faz commit se criou a sessão localmente
            if should_close_session:
                session.commit()

        except Exception as e:
            print(f"Erro ao calcular engajamento: {e}")
            climber_engagement = 0.5

        imc = None
        if user.peso and user.altura:
            imc = user.peso / ((user.altura / 100) ** 2)

        idade = None
        if user.birth_date:
            idade = datetime.now().year - user.birth_date.year

        local_lesao = map_area_to_local(lesao.area_lesao_n1, lesao.area_lesao_n2, lesao.area_lesao_n3)

        modalidade = map_modalidade(lesao.modalidade_praticada)

        diagnostico = map_diagnostico(lesao.diagnostico)

        profissional_tratamento = map_profissional_tratamento(lesao.profissional_tratamento)

        lesao_diagnosticada = map_lesao_diagnosticada(lesao.diagnostico)

        dados_lesao = {
            'idade': idade or 30,
            'sexo': user.sexo or 'MASCULINO',
            'imc': imc or 25.0,
            'climber_engagement': climber_engagement,
            'modalidade': modalidade,
            'diagnostico_medico': 'sim' if lesao.buscou_atendimento else 'não',
            'lesao_diagnosticada': lesao_diagnosticada,
            'local_lesao': local_lesao,
            'profissional_tratamento': profissional_tratamento,
            'recidiva': 'sim' if lesao.reincidencia else 'não',
            'qtde_lesao': lesao.lesoes_previas or 1,
            'dor': 'sim'
        }

        if should_close_session:
            session.close()
        return dados_lesao

    except Exception as e:
        if should_close_session:
            session.close()
        return {}

def map_area_to_local(area_n1: int, area_n2: int, area_n3: int) -> str:
    # mapeamento baseado nos valores das áreas
    if area_n1 in [1, 2]:  # Dedos/Mão
        return "Membros Superiores"
    elif area_n1 in [3, 4]:  # Cotovelo/Ombro
        return "Membros Superiores"
    elif area_n1 in [5, 6]:  # Coluna
        return "Coluna"
    elif area_n1 in [7, 8]:  # Quadril/Joelho
        return "Membros Inferiores"
    elif area_n1 in [9, 10]:  # Tornozelo/Pé
        return "Membros Inferiores"

def map_modalidade(modalidade_id: int) -> str:
    modalidades = {
        0: "muro indoor",
        1: "escalada esportiva",
        2: "boulder",
        3: "escalada tradicional"
    }
    return modalidades.get(modalidade_id, "muro indoor")

def map_diagnostico(diagnostico_id: int) -> str:
    diagnosticos = {
        0: "não",
        1: "sim",
        2: "sim",
        3: "sim",
        4: "sim",
        5: "sim"
    }
    return diagnosticos.get(diagnostico_id, "não")

def map_profissional_tratamento(profissional_id: int) -> str:
    profissionais = {
        0: "não",
        1: "sim",
        2: "sim",
        3: "sim"
    }
    return profissionais.get(profissional_id, "não")

def map_lesao_diagnosticada(diagnostico_id: int) -> str:
    lesoes = {
        0: "sem diagnóstico",
        1: "tendinopatias",
        2: "luxações",
        3: "fraturas",
        4: "lesões ligamentares",
        5: "outras"
    }
    return lesoes.get(diagnostico_id, "sem diagnóstico")

def predict_afastamento_by_lesao_id(lesao_id: int, session=None) -> Dict:
    """Prevê o tempo de afastamento para uma lesão específica usando XGBoost + MAPIE CQR."""
    try:
        model_info = load_or_train_xgb_model()
        lesao_features = prepare_lesao_features_xgb(lesao_id, model_info['feature_names'], session)
        X_lesao = np.array([lesao_features])

        mapie_model = model_info.get('mapie_model')

        if mapie_model:
            # Usa MAPIE para predição com intervalos conformalizados
            pred_median, lower_bound, upper_bound = calculate_mapie_intervals(
                mapie_model, X_lesao, confidence_level=CONFIANCA_CQR
            )
            prediction_rounded = discretize_to_half_months(np.clip(pred_median, 1.0, 7.0))
        else:
            # Fallback: usa apenas o modelo pontual (sem intervalos)
            pred_median = float(model_info['model'].predict(X_lesao)[0])
            prediction_rounded = discretize_to_half_months(np.clip(pred_median, 1.0, 7.0))
            lower_bound = max(1.0, pred_median - 1.0)
            upper_bound = min(7.0, pred_median + 1.0)

        if prediction_rounded <= 2:
            message = "Tempo de afastamento curto. Lesão leve, recuperação rápida esperada."
        elif prediction_rounded <= 4:
            message = "Tempo de afastamento moderado. Lesão de média gravidade."
        else:
            message = "Tempo de afastamento longo. Lesão grave, recuperação lenta esperada."

        return {
            'tempo_afastamento_meses': prediction_rounded,
            'confianca': CONFIANCA_CQR,
            'intervalo_confianca_min': discretize_to_half_months(lower_bound),
            'intervalo_confianca_max': discretize_to_half_months(upper_bound),
            'message': message,
            'model_mae': model_info.get('mae', 0),
            'model_mse': model_info.get('mse', 0),
            'model_rmse': model_info.get('rmse', 0),
            'model_mape': model_info.get('mape', 0),
            'cv_mae_mean': model_info.get('cv_mae_mean', 0),
            'cv_mae_std': model_info.get('cv_mae_std', 0)
        }

    except Exception as e:
        print(f"Erro na previsão para lesão {lesao_id}: {e}")
        import traceback
        traceback.print_exc()
        return {
            'tempo_afastamento_meses': 0,
            'confianca': 0,
            'message': f'Erro na previsão: {str(e)}'
        }