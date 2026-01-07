"""
Relatorio completo das metricas do modelo XGBoost atual.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import pickle
import numpy as np

print("=" * 80)
print("RELATORIO DE METRICAS DO MODELO XGBOOST")
print("=" * 80)

# Carrega o modelo
model_path = Path(__file__).parent / "app" / "lesao_xgb_model.pkl"
if not model_path.exists():
    print("\n[ERRO] Modelo nao encontrado!")
    sys.exit(1)

with open(model_path, 'rb') as f:
    model_info = pickle.load(f)

print("\n[1] METRICAS NO CONJUNTO DE TESTE (20% dos dados)")
print("-" * 80)
print(f"MAE (Mean Absolute Error):        {model_info['mae']:.3f} meses")
print(f"MSE (Mean Squared Error):         {model_info['mse']:.3f}")
print(f"RMSE (Root Mean Squared Error):   {model_info['rmse']:.3f} meses")
print(f"MAPE (Mean Absolute Percentage Error): {model_info['mape']:.2f}%")

print("\n[2] VALIDACAO CRUZADA 10-FOLD (60% dos dados)")
print("-" * 80)
if 'cv_mae_mean' in model_info:
    print(f"MAE medio:                        {model_info['cv_mae_mean']:.3f} meses")
    print(f"Desvio padrao:                    {model_info['cv_mae_std']:.3f} meses")
    print(f"Intervalo de confianca (95%):     [{model_info['cv_mae_mean'] - 1.96*model_info['cv_mae_std']:.3f}, {model_info['cv_mae_mean'] + 1.96*model_info['cv_mae_std']:.3f}] meses")

    print(f"\nScores individuais dos 10 folds:")
    for i, score in enumerate(model_info['cv_mae_scores'], 1):
        print(f"  Fold {i:2d}: {score:.3f} meses")

    print(f"\nMelhor fold:  {min(model_info['cv_mae_scores']):.3f} meses")
    print(f"Pior fold:    {max(model_info['cv_mae_scores']):.3f} meses")

print("\n[3] ANALISE DAS PREVISOES NO TESTE")
print("-" * 80)
y_test = model_info['test_actual']
y_pred = model_info['test_predictions']

print(f"Numero de amostras no teste:      {len(y_test)}")
print(f"\nValores reais:")
print(f"  Min:     {y_test.min():.2f} meses")
print(f"  Max:     {y_test.max():.2f} meses")
print(f"  Media:   {y_test.mean():.2f} meses")
print(f"  Mediana: {np.median(y_test):.2f} meses")
print(f"  Desvio:  {y_test.std():.2f} meses")

print(f"\nPrevisoes do modelo:")
print(f"  Min:     {y_pred.min():.2f} meses")
print(f"  Max:     {y_pred.max():.2f} meses")
print(f"  Media:   {y_pred.mean():.2f} meses")
print(f"  Mediana: {np.median(y_pred):.2f} meses")
print(f"  Desvio:  {y_pred.std():.2f} meses")

# Distribuicao de erros
erros = np.abs(y_test - y_pred)
print(f"\nDistribuicao dos erros absolutos:")
print(f"  Erro minimo:    {erros.min():.2f} meses")
print(f"  Erro maximo:    {erros.max():.2f} meses")
print(f"  Erro mediano:   {np.median(erros):.2f} meses")
print(f"  25% dos erros < {np.percentile(erros, 25):.2f} meses")
print(f"  50% dos erros < {np.percentile(erros, 50):.2f} meses")
print(f"  75% dos erros < {np.percentile(erros, 75):.2f} meses")
print(f"  90% dos erros < {np.percentile(erros, 90):.2f} meses")

# Distribuicao por gravidade
print(f"\nDistribuicao das previsoes por gravidade:")
leves = len(y_pred[y_pred <= 2])
moderadas = len(y_pred[(y_pred > 2) & (y_pred <= 4)])
graves = len(y_pred[y_pred > 4])
print(f"  Leves (<=2 meses):    {leves:3d} ({leves/len(y_pred)*100:.1f}%)")
print(f"  Moderadas (2-4 meses): {moderadas:3d} ({moderadas/len(y_pred)*100:.1f}%)")
print(f"  Graves (>4 meses):     {graves:3d} ({graves/len(y_pred)*100:.1f}%)")

print(f"\nDistribuicao real por gravidade:")
leves_real = len(y_test[y_test <= 2])
moderadas_real = len(y_test[(y_test > 2) & (y_test <= 4)])
graves_real = len(y_test[y_test > 4])
print(f"  Leves (<=2 meses):    {leves_real:3d} ({leves_real/len(y_test)*100:.1f}%)")
print(f"  Moderadas (2-4 meses): {moderadas_real:3d} ({moderadas_real/len(y_test)*100:.1f}%)")
print(f"  Graves (>4 meses):     {graves_real:3d} ({graves_real/len(y_test)*100:.1f}%)")

print("\n[4] PARAMETROS DO MODELO")
print("-" * 80)
if 'params' in model_info:
    params = model_info['params']
    print(f"Objetivo:                         {params.get('objective', 'N/A')}")
    print(f"Metrica de avaliacao:             {params.get('eval_metric', 'N/A')}")
    print(f"Profundidade maxima:              {params.get('max_depth', 'N/A')}")
    print(f"Taxa de aprendizado (eta):        {params.get('eta', 'N/A')}")
    print(f"Gamma:                            {params.get('gamma', 'N/A')}")
    print(f"Colsample bytree:                 {params.get('colsample_bytree', 'N/A')}")
    print(f"Min child weight:                 {params.get('min_child_weight', 'N/A')}")
    print(f"Subsample:                        {params.get('subsample', 'N/A')}")

print(f"\nNumero de features:               {len(model_info['feature_names'])}")
print(f"Numero de arvores (boost rounds): ~2000 (com early stopping)")

print("\n[5] INTERPRETACAO DAS METRICAS")
print("-" * 80)
print("MAE (Mean Absolute Error):")
print(f"  {model_info['mae']:.3f} meses = erro medio de ~{model_info['mae']*30:.0f} dias")
print(f"  Interpretacao: Em media, o modelo erra por {model_info['mae']:.2f} meses")

print(f"\nRMSE (Root Mean Squared Error):")
print(f"  {model_info['rmse']:.3f} meses = ~{model_info['rmse']*30:.0f} dias")
print(f"  Interpretacao: Penaliza erros grandes. RMSE > MAE indica presenca de outliers")

print(f"\nMAPE (Mean Absolute Percentage Error):")
print(f"  {model_info['mape']:.2f}%")
print(f"  Interpretacao: Em media, o erro e {model_info['mape']:.1f}% do valor real")

print(f"\nValidacao cruzada:")
print(f"  MAE medio: {model_info['cv_mae_mean']:.3f} meses")
print(f"  Consistencia: Desvio padrao de {model_info['cv_mae_std']:.3f} meses")
print(f"  Interpretacao: Modelo consistente entre diferentes folds")

print("\n[6] COMPARACAO COM BASELINE")
print("-" * 80)
# Baseline: sempre prever a media
baseline_pred = np.full_like(y_test, y_test.mean())
baseline_mae = np.mean(np.abs(y_test - baseline_pred))
baseline_rmse = np.sqrt(np.mean((y_test - baseline_pred)**2))

print(f"Baseline (sempre prever a media = {y_test.mean():.2f} meses):")
print(f"  MAE baseline:    {baseline_mae:.3f} meses")
print(f"  RMSE baseline:   {baseline_rmse:.3f} meses")
print(f"\nMelhoria do modelo:")
print(f"  Reducao MAE:     {(1 - model_info['mae']/baseline_mae)*100:.1f}%")
print(f"  Reducao RMSE:    {(1 - model_info['rmse']/baseline_rmse)*100:.1f}%")

print("\n[7] QUALIDADE DO MODELO")
print("-" * 80)

# Calcula R²
ss_res = np.sum((y_test - y_pred)**2)
ss_tot = np.sum((y_test - np.mean(y_test))**2)
r2 = 1 - (ss_res / ss_tot)

print(f"R² Score: {r2:.3f}")
if r2 > 0.7:
    qualidade = "EXCELENTE"
elif r2 > 0.5:
    qualidade = "BOM"
elif r2 > 0.3:
    qualidade = "MODERADO"
else:
    qualidade = "FRACO"
print(f"Qualidade: {qualidade}")

print(f"\nMAE/Media: {model_info['mae']/y_test.mean():.2%}")
print(f"RMSE/Media: {model_info['rmse']/y_test.mean():.2%}")

# Resumo final
print("\n" + "=" * 80)
print("RESUMO EXECUTIVO")
print("=" * 80)
print(f"✓ MAE no teste: {model_info['mae']:.3f} meses ({model_info['mae']*30:.0f} dias)")
print(f"✓ MAE validacao cruzada: {model_info['cv_mae_mean']:.3f} ± {model_info['cv_mae_std']:.3f} meses")
print(f"✓ R² Score: {r2:.3f}")
print(f"✓ Melhoria sobre baseline: {(1 - model_info['mae']/baseline_mae)*100:.1f}%")
print(f"✓ Range de previsoes: {y_pred.min():.1f} - {y_pred.max():.1f} meses")
print(f"✓ Previsoes graves (>4 meses): {graves/len(y_pred)*100:.1f}%")
print("=" * 80)

