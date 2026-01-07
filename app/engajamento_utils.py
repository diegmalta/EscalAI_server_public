import numpy as np
from typing import Dict, List
import topsispy as tp
import pandas as pd
from pathlib import Path

def converte_id_grau(grade_id: int) -> float:
    ID_TO_GRADE = {
        0: 3.0,   # TERCEIRO_GRAU
        1: 4.0,   # QUARTO_GRAU
        2: 5.0,   # QUINTO_GRAU
        3: 5.5,   # QUINTO_SUP
        4: 6.0,   # SEXTO_GRAU
        5: 6.5,   # SEXTO_SUP
        6: 7.0,   # SETIMO_GRAU
        7: 7.5,   # SETIMO_SUP
        8: 8.0,   # OITAVO_GRAU
        9: 8.5,   # OITAVO_SUP
        10: 9.0,  # NONO_GRAU
        11: 9.5,  # NONO_SUP
        12: 10.0, # DECIMO_GRAU
        13: 10.5, # DECIMO_SUP
        14: 11.0, # DECIMO_PRIMEIRO_GRAU
        15: 11.5, # DECIMO_PRIMEIRO_SUP
        16: 12.0  # DECIMO_SEGUNDO_GRAU
    }

    return ID_TO_GRADE.get(grade_id, 3.0)

def _carrega_dataset_engajamento() -> pd.DataFrame:
    data_dir = Path(__file__).parent.parent / "data_analysis"

    info_path = data_dir / "Info Geral Tratada.xlsx"
    freq_path = data_dir / "Frequencia Escalada Tratada.xlsx"
    horas_path = data_dir / "Horas Escalada Tratada.xlsx"
    grau_path = data_dir / "Grau Escalada Tratado.xlsx"

    def _read(path: Path) -> pd.DataFrame:
        try:
            return pd.read_excel(path)
        except Exception:
            return pd.DataFrame()

    info = _read(info_path)
    freq = _read(freq_path)
    horas = _read(horas_path)
    grau = _read(grau_path)

    for df in (info, freq, horas, grau):
        if not df.empty and "ID" not in df.columns:
            return pd.DataFrame()

    df = info.copy() if not info.empty else pd.DataFrame(columns=["ID"])
    if not freq.empty:
        df = pd.merge(df, freq, on="ID", how="outer") if not df.empty else freq.copy()
    if not horas.empty:
        df = pd.merge(df, horas, on="ID", how="outer") if not df.empty else horas.copy()
    if not grau.empty:
        df = pd.merge(df, grau, on="ID", how="outer") if not df.empty else grau.copy()

    df = df.dropna(axis=0, how="any") if not df.empty else df

    brasil_cols = [
        "FREQ ESCALADA TRADICIONAL BRASILEIRA",
        "HORAS ESCALADA TRADICIONAL BRASILEIRA",
        "GUIANDO REDPOINT (BRASILEIRA)",
        "GUIANDO ON SIGHT (BRASILEIRA)",
        "TEMPO DE ESCALADA",
    ]
    keep_cols = ["ID"] + [c for c in brasil_cols if c in df.columns]
    if len(keep_cols) <= 1:
        return pd.DataFrame()
    return df[keep_cols].copy()

def _computa_pesos_ie(matrix: np.ndarray, num_bins: int = 32) -> List[float]:
    """Calcula pesos por Information Entropy."""
    if matrix.size == 0:
        return []

    num_criteria = matrix.shape[1]
    entropies = []

    for j in range(num_criteria):
        col = matrix[:, j]
        try:
            hist, _ = np.histogram(col, bins=num_bins, density=False)
            total = hist.sum()
            if total == 0:
                entropies.append(0.0)
                continue
            p = hist.astype(float) / float(total)
            p = p[p > 0]
            H = float(-(p * np.log(p)).sum())
            entropies.append(H)
        except Exception:
            entropies.append(0.0)

    entropies = np.array(entropies, dtype=float)
    if entropies.sum() <= 0:
        return [1.0 / num_criteria for _ in range(num_criteria)]

    weights = entropies / entropies.sum()
    return weights.tolist()

def calcula_indice_engajamento(user_data: Dict) -> Dict:
    #calcula o índice de engajamento usando TOPSIS.
    df = _carrega_dataset_engajamento()

    excel_to_py = {
        "FREQ ESCALADA TRADICIONAL BRASILEIRA": "freq_escalada_tradicional_brasileira",
        "HORAS ESCALADA TRADICIONAL BRASILEIRA": "horas_escalada_tradicional_brasileira",
        "GUIANDO REDPOINT (BRASILEIRA)": "grau_escalada_brasileira_redpoint",
        "GUIANDO ON SIGHT (BRASILEIRA)": "grau_escalada_brasileira_on_sight",
        "TEMPO DE ESCALADA": "tempo_escalada_meses",
    }

    available_excel_cols = [c for c in excel_to_py.keys() if (not df.empty and c in df.columns)]

    dataset_matrix = None
    if not df.empty:
        dataset_matrix = df[available_excel_cols].to_numpy(dtype=float)
    else:
        dataset_matrix = np.zeros((0, 0), dtype=float)

    user_row: List[float] = []
    for col in available_excel_cols:
        key = excel_to_py[col]
        val = user_data.get(key)
        if val is None:
            user_row.append(0.0)
            continue
        if key in ("grau_escalada_brasileira_on_sight", "grau_escalada_brasileira_redpoint"):
            user_row.append(float(converte_id_grau(int(val))))
        else:
            user_row.append(float(val))

    user_row = np.array(user_row, dtype=float)

    if dataset_matrix.size == 0:
        a = [user_row.tolist()]
        num_criteria = len(user_row)
        if num_criteria == 0:
            return {
                "score_equal_weights": 0.5,
                "score_ie_weights": 0.5,
                "weights_ie": {},
            }
        w_eq = [1.0 / num_criteria for _ in range(num_criteria)]
        sign = [1 for _ in range(num_criteria)]
        try:
            _, scores_eq = tp.topsis(a, w_eq, sign)
            score_eq = float(scores_eq[0]) if len(scores_eq) > 0 else 0.5
        except Exception:
            score_eq = 0.5

        weights_dict = {excel_to_py[c]: float(w_eq[i]) for i, c in enumerate(available_excel_cols)}
        return {
            "score_equal_weights": score_eq,
            "score_ie_weights": score_eq,
            "weights_ie": weights_dict,
        }

    A = np.vstack([dataset_matrix, user_row.reshape(1, -1)])
    num_criteria = A.shape[1]
    sign = [1 for _ in range(num_criteria)]

    w_eq = [1.0 / num_criteria for _ in range(num_criteria)]
    try:
        _, scores_eq = tp.topsis(A.tolist(), w_eq, sign)
        score_eq = float(scores_eq[-1])
    except Exception:
        score_eq = np.nan

    w_ie = _computa_pesos_ie(A)
    try:
        _, scores_ie = tp.topsis(A.tolist(), w_ie, sign)
        score_ie = float(scores_ie[-1])
    except Exception:
        score_ie = np.nan

    weights_dict = {available_excel_cols[i]: float(w_ie[i]) for i in range(len(available_excel_cols))}

    return {
        "score_equal_weights": score_eq,
        "score_ie_weights": score_ie,
        "weights_ie": weights_dict,
    }