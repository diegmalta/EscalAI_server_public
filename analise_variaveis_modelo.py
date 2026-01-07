"""
Script para analisar as variáveis utilizadas no treinamento do modelo XGBoost
e calcular estatísticas descritivas (Média, CV, Min, Max, SD)
"""
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Adiciona o diretório app ao path para importar os módulos necessários
sys.path.insert(0, str(Path(__file__).parent / 'app'))

from lesao_utils import load_training_data, create_dummy_variables_xgb, create_interactions

def calculate_cv(mean, std):
    """Calcula o Coeficiente de Variação (CV) em percentual"""
    if mean == 0:
        return 0
    return (std / mean) * 100

def analyze_variables():
    """Analisa as variáveis do modelo e calcula estatísticas"""

    print("=" * 80)
    print("ANÁLISE DAS VARIÁVEIS UTILIZADAS NO TREINAMENTO DO MODELO XGBOOST")
    print("=" * 80)
    print()

    # Carrega os dados
    print("1. Carregando dados de treinamento...")
    df = load_training_data()

    if df.empty:
        print("Erro: Não foi possível carregar os dados.")
        return

    print(f"   ✓ {len(df)} registros carregados")
    print()

    # Prepara os dados da mesma forma que o modelo
    print("2. Preparando variáveis (dummies e interações)...")
    df_dummy = create_dummy_variables_xgb(df)
    df_final = create_interactions(df_dummy)

    # Separa a variável target das features
    y = df_final['Tempo_afastamento']
    X = df_final.drop(columns=['Tempo_afastamento'])

    print(f"   ✓ {len(X.columns)} features geradas")
    print()

    # Lista as variáveis ORIGINAIS (antes de dummies)
    print("=" * 80)
    print("VARIÁVEIS ORIGINAIS (antes da criação de dummies)")
    print("=" * 80)
    print()

    original_vars = ['Tempo_afastamento', 'Idade', 'Sexo', 'IMC', 'Dor',
                     'Climber_Engagement', 'Modalidade', 'Diagnostico',
                     'Lesao_Diagnosticada', 'Local_Lesao', 'Profissional_Tratamento',
                     'Recidiva', 'Qtde_Lesao']

    print(f"Total de variáveis originais: {len(original_vars)}")
    print()
    for i, var in enumerate(original_vars, 1):
        print(f"{i:2d}. {var}")
    print()

    # Analisa a variável TARGET
    print("=" * 80)
    print("VARIÁVEL TARGET (Tempo_afastamento)")
    print("=" * 80)
    print()
    print("NOTA: Esta variável também está incluída na Tabela 1 de Variáveis Numéricas")
    print()
    
    mean = y.mean()
    std = y.std()
    cv = calculate_cv(mean, std)
    min_val = y.min()
    max_val = y.max()
    
    print(f"{'Estatística':<20} {'Valor':>15}")
    print("-" * 40)
    print(f"{'Média':<20} {mean:>15.2f}")
    print(f"{'Desvio Padrão (SD)':<20} {std:>15.2f}")
    print(f"{'Coef. Variação (CV)':<20} {cv:>14.2f}%")
    print(f"{'Mínimo':<20} {min_val:>15.2f}")
    print(f"{'Máximo':<20} {max_val:>15.2f}")
    print()

    # Analisa as FEATURES após criação de dummies e interações
    print("=" * 80)
    print("FEATURES UTILIZADAS NO MODELO (após dummies e interações)")
    print("=" * 80)
    print()
    print(f"Total de features: {len(X.columns)}")
    print()
    
    # Separa features numéricas de booleanas
    numeric_features = []
    boolean_features = []
    
    for col in X.columns:
        # Verifica se a coluna contém apenas valores 0 e 1 (dummy/booleana)
        unique_values = X[col].unique()
        is_boolean = len(unique_values) <= 2 and set(unique_values).issubset({0, 1, True, False})
        
        if is_boolean:
            boolean_features.append(col)
        else:
            numeric_features.append(col)
    
    print(f"Features numéricas: {len(numeric_features)}")
    print(f"Features booleanas (dummies): {len(boolean_features)}")
    print()
    
    # ========== TABELA 1: VARIÁVEIS NUMÉRICAS ==========
    print("=" * 80)
    print("TABELA 1: VARIÁVEIS NUMÉRICAS")
    print("=" * 80)
    print()
    
    numeric_stats = []
    
    # Adiciona o Tempo_afastamento (variável target) primeiro
    mean_target = y.mean()
    std_target = y.std()
    cv_target = calculate_cv(mean_target, std_target)
    min_target = y.min()
    max_target = y.max()
    
    numeric_stats.append({
        'Variável': 'Tempo_afastamento',
        'Média': round(float(mean_target), 2),
        'SD': round(float(std_target), 2),
        'CV (%)': round(float(cv_target), 2),
        'Min': round(float(min_target), 2),
        'Max': round(float(max_target), 2)
    })
    
    # Adiciona as features numéricas
    for col in numeric_features:
        mean = X[col].mean()
        std = X[col].std()
        cv = calculate_cv(mean, std)
        min_val = X[col].min()
        max_val = X[col].max()
        
        numeric_stats.append({
            'Variável': col,
            'Média': round(float(mean), 2),
            'SD': round(float(std), 2),
            'CV (%)': round(float(cv), 2),
            'Min': round(float(min_val), 2),
            'Max': round(float(max_val), 2)
        })
    
    df_numeric = pd.DataFrame(numeric_stats)
    # Não ordena para manter Tempo_afastamento primeiro
    
    print(f"{'#':<4} {'Variável':<45} {'Média':>10} {'SD':>10} {'CV (%)':>10} {'Min':>10} {'Max':>10}")
    print("-" * 110)
    
    for idx, row in df_numeric.iterrows():
        print(f"{idx+1:<4} {row['Variável']:<45} {row['Média']:>10.2f} {row['SD']:>10.2f} "
              f"{row['CV (%)']:>10.2f} {row['Min']:>10.2f} {row['Max']:>10.2f}")
    
    print()
    
    # ========== TABELA 2: VARIÁVEIS BOOLEANAS ==========
    print("=" * 80)
    print("TABELA 2: VARIÁVEIS BOOLEANAS (DUMMIES)")
    print("=" * 80)
    print()
    
    boolean_stats = []
    for col in boolean_features:
        total = len(X[col])
        count_false = (X[col] == 0).sum()
        count_true = (X[col] == 1).sum()
        prop_false = (count_false / total) * 100
        prop_true = (count_true / total) * 100
        
        boolean_stats.append({
            'Variável': col,
            'Total': total,
            'Qtd False (0)': int(count_false),
            'Qtd True (1)': int(count_true),
            'Prop False (%)': round(float(prop_false), 2),
            'Prop True (%)': round(float(prop_true), 2)
        })
    
    df_boolean = pd.DataFrame(boolean_stats)
    df_boolean = df_boolean.sort_values('Variável').reset_index(drop=True)
    
    print(f"{'#':<4} {'Variável':<45} {'Total':>8} {'False':>8} {'True':>8} {'% False':>10} {'% True':>10}")
    print("-" * 110)
    
    for idx, row in df_boolean.iterrows():
        print(f"{idx+1:<4} {row['Variável']:<45} {row['Total']:>8} {row['Qtd False (0)']:>8} "
              f"{row['Qtd True (1)']:>8} {row['Prop False (%)']:>9.2f}% {row['Prop True (%)']:>9.2f}%")
    
    print()
    print("=" * 80)
    
    # Salva em arquivos CSV separados
    output_path_numeric = Path(__file__).parent / "estatisticas_variaveis_numericas.csv"
    output_path_boolean = Path(__file__).parent / "estatisticas_variaveis_booleanas.csv"
    
    df_numeric.to_csv(output_path_numeric, index=False, encoding='utf-8-sig', decimal=',', sep=';')
    df_boolean.to_csv(output_path_boolean, index=False, encoding='utf-8-sig', decimal=',', sep=';')
    
    print(f"✓ Estatísticas numéricas salvas em: {output_path_numeric}")
    print(f"✓ Estatísticas booleanas salvas em: {output_path_boolean}")

    # Categoriza as features por tipo
    print()
    print("=" * 80)
    print("CATEGORIZAÇÃO DAS FEATURES")
    print("=" * 80)
    print()

    features_numericas = []
    features_dummy_sexo = []
    features_dummy_dor = []
    features_dummy_modalidade = []
    features_dummy_diagnostico = []
    features_dummy_lesao_diag = []
    features_dummy_local = []
    features_dummy_prof = []
    features_dummy_recidiva = []
    features_interacao = []

    for col in X.columns:
        if col in ['Idade', 'IMC', 'Climber_Engagement', 'Qtde_Lesao']:
            features_numericas.append(col)
        elif col.startswith('Sexo_'):
            features_dummy_sexo.append(col)
        elif col.startswith('Dor_'):
            features_dummy_dor.append(col)
        elif col.startswith('Modalidade_'):
            features_dummy_modalidade.append(col)
        elif col.startswith('Diagnostico_'):
            features_dummy_diagnostico.append(col)
        elif col.startswith('Lesao_Diagnosticada_'):
            features_dummy_lesao_diag.append(col)
        elif col.startswith('Local_Lesao_'):
            features_dummy_local.append(col)
        elif col.startswith('Profissional_Tratamento_'):
            features_dummy_prof.append(col)
        elif col.startswith('Recidiva_'):
            features_dummy_recidiva.append(col)
        elif '_' in col and any(x in col for x in ['Climber_Engagement_Qtde', 'Recidiva_sim_Diagnostico', 'Sexo_FEMININO_Diagnostico', 'Sexo_FEMININO_Recidiva']):
            features_interacao.append(col)

    print(f"Features Numéricas Contínuas ({len(features_numericas)}):")
    for f in features_numericas:
        print(f"  - {f}")
    print()

    print(f"Dummies - Sexo ({len(features_dummy_sexo)}):")
    for f in features_dummy_sexo:
        print(f"  - {f}")
    print()

    print(f"Dummies - Dor ({len(features_dummy_dor)}):")
    for f in features_dummy_dor:
        print(f"  - {f}")
    print()

    print(f"Dummies - Modalidade ({len(features_dummy_modalidade)}):")
    for f in features_dummy_modalidade:
        print(f"  - {f}")
    print()

    print(f"Dummies - Diagnóstico Médico ({len(features_dummy_diagnostico)}):")
    for f in features_dummy_diagnostico:
        print(f"  - {f}")
    print()

    print(f"Dummies - Lesão Diagnosticada ({len(features_dummy_lesao_diag)}):")
    for f in features_dummy_lesao_diag:
        print(f"  - {f}")
    print()

    print(f"Dummies - Local da Lesão ({len(features_dummy_local)}):")
    for f in features_dummy_local:
        print(f"  - {f}")
    print()

    print(f"Dummies - Profissional Tratamento ({len(features_dummy_prof)}):")
    for f in features_dummy_prof:
        print(f"  - {f}")
    print()

    print(f"Dummies - Recidiva ({len(features_dummy_recidiva)}):")
    for f in features_dummy_recidiva:
        print(f"  - {f}")
    print()

    print(f"Features de Interação ({len(features_interacao)}):")
    for f in features_interacao:
        print(f"  - {f}")
    print()

    print("=" * 80)
    print("RESUMO")
    print("=" * 80)
    print(f"Total de variáveis originais: {len(original_vars)}")
    print(f"Total de features no modelo final: {len(X.columns)}")
    print(f"  - Features numéricas: {len(numeric_features)}")
    print(f"  - Features booleanas (dummies): {len(boolean_features)}")
    print()
    print("Arquivos gerados:")
    print(f"  1. estatisticas_variaveis_numericas.csv ({len(numeric_features) + 1} variáveis - inclui Tempo_afastamento)")
    print(f"  2. estatisticas_variaveis_booleanas.csv ({len(boolean_features)} variáveis)")
    print("=" * 80)

if __name__ == "__main__":
    try:
        analyze_variables()
    except Exception as e:
        print(f"Erro na análise: {e}")
        import traceback
        traceback.print_exc()

