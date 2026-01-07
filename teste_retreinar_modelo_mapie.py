"""
Script de teste para retreinar o modelo com MAPIE CQR e exibir métricas completas.
"""

import sys
sys.path.append('.')

from app.lesao_utils import (
    load_combined_data,
    create_dummy_variables_xgb,
    create_interactions,
    train_xgboost_model
)
import pickle
from pathlib import Path

def main():
    print("="*80)
    print(" RETREINAMENTO DO MODELO COM MAPIE CQR + K-FOLD")
    print("="*80)
    
    # 1. Carrega dados
    print("\n[1/4] Carregando dados...")
    df_combined = load_combined_data()
    
    if df_combined.empty:
        print("[ERRO] Nao foi possivel carregar dados")
        return False
    
    print(f"[OK] Dados carregados: {len(df_combined)} registros")
    print(f"  Colunas: {list(df_combined.columns)}")
    
    # 2. Prepara dados
    print("\n[2/4] Preparando dados (dummies + interacoes)...")
    df_dummy = create_dummy_variables_xgb(df_combined)
    df_with_interactions = create_interactions(df_dummy)
    
    print(f"[OK] Features criadas: {len(df_with_interactions.columns)} colunas")
    print(f"  Features: {list(df_with_interactions.columns)[:10]}... (mostrando 10 primeiras)")
    
    # 3. Treina modelo
    print("\n[3/4] Treinando modelo XGBoost + MAPIE CQR...")
    print("-"*80)
    
    model_info = train_xgboost_model(df_with_interactions)
    
    if not model_info:
        print("[ERRO] Falha no treinamento do modelo")
        return False
    
    print("-"*80)
    print("[OK] Treinamento concluido!")
    
    # 4. Salva modelo
    print("\n[4/4] Salvando modelo...")
    model_path = Path(__file__).parent / "app" / "lesao_xgb_model.pkl"
    
    with open(model_path, 'wb') as f:
        pickle.dump(model_info, f)
    
    print(f"[OK] Modelo salvo em: {model_path}")
    
    # 5. Resumo das métricas
    print("\n" + "="*80)
    print(" RESUMO DAS MÉTRICAS")
    print("="*80)
    
    print("\n[VALIDACAO CRUZADA] K-Fold 10-fold com predicoes OOF:")
    print(f"  MAE medio por fold: {model_info['cv_mae_mean']:.3f} +/- {model_info['cv_mae_std']:.3f} meses")
    print(f"  Scores MAE individuais: {[f'{s:.3f}' for s in model_info['cv_mae_scores']]}")
    
    print(f"\n  Metricas OOF agregadas (sobre {len(df_with_interactions)*0.8:.0f} predicoes):")
    print(f"    MAE (OOF):  {model_info['cv_oof_mae']:.3f} meses")
    print(f"    RMSE (OOF): {model_info['cv_oof_rmse']:.3f} meses")
    print(f"    MSE (OOF):  {model_info['cv_oof_mse']:.3f} meses²")
    print(f"    MAPE (OOF): {model_info['cv_oof_mape']:.2f}%")
    
    print("\n[TESTE FINAL] Desempenho no conjunto de teste (20% virgem):")
    print(f"  MAE:  {model_info['mae']:.3f} meses")
    print(f"  RMSE: {model_info['rmse']:.3f} meses")
    print(f"  MSE:  {model_info['mse']:.3f} meses²")
    print(f"  MAPE: {model_info['mape']:.2f}%")
    
    print("\n[INTERVALOS CQR] MAPIE com K-Fold:")
    print(f"  Cobertura empirica: {model_info['cqr_coverage']*100:.1f}% (nominal: {model_info['confidence_level']*100:.0f}%)")
    print(f"  Largura media:      {model_info['cqr_interval_width']:.2f} meses")
    
    # Analise da cobertura
    coverage = model_info['cqr_coverage'] * 100
    expected = model_info['confidence_level'] * 100
    
    print("\n[ANALISE DA COBERTURA]:")
    if abs(coverage - expected) <= 2:
        print(f"  [EXCELENTE] Cobertura {coverage:.1f}% esta muito proxima do nominal {expected:.0f}%")
    elif abs(coverage - expected) <= 5:
        print(f"  [BOM] Cobertura {coverage:.1f}% esta dentro do esperado (+/-5% do nominal)")
    else:
        print(f"  [ATENCAO] Cobertura {coverage:.1f}% desviou {abs(coverage-expected):.1f}% do nominal")
    
    print("\n" + "="*80)
    print(" TESTE COM DADOS DO BANCO")
    print("="*80)
    
    # Teste com dados de exemplo
    print("\n[Teste] Criando predição de exemplo...")
    
    from app.lesao_utils import predict_afastamento_time
    
    # Dados de teste (exemplo)
    user_data_exemplo = {
        'idade': 30,
        'sexo': 'MASCULINO',
        'imc': 24.5,
        'climber_engagement': 0.6,
        'modalidade': 'muro indoor',
        'diagnostico_medico': 'sim',
        'lesao_diagnosticada': 'tendinopatias',
        'local_lesao': 'Membros Superiores',
        'profissional_tratamento': 'sim',
        'recidiva': 'não',
        'qtde_lesao': 1,
        'dor': 'sim'
    }
    
    print("\nDados de entrada:")
    for key, value in user_data_exemplo.items():
        print(f"  {key}: {value}")
    
    resultado = predict_afastamento_time(user_data_exemplo)
    
    print("\n[PREDICAO]:")
    print(f"  Tempo de afastamento: {resultado['tempo_afastamento_meses']:.1f} meses")
    print(f"  Intervalo de confianca ({int(resultado['confianca']*100)}%): [{resultado['intervalo_confianca_min']:.1f}, {resultado['intervalo_confianca_max']:.1f}] meses")
    print(f"  Mensagem: {resultado['message']}")
    
    print("\n" + "="*80)
    print("[OK] TESTE COMPLETO - Modelo treinado, salvo e validado com sucesso!")
    print("="*80)
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n[ERRO] ERRO DURANTE O TESTE: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

