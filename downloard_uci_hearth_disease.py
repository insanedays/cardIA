#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Extrai o Heart Disease Dataset do UCI e salva em CSV + codebook.json.

Requisitos:
  pip install -U ucimlrepo pandas
"""

from pathlib import Path
import json
import pandas as pd
from ucimlrepo import fetch_ucirepo

# justificativas clínicas resumidas
CLINICAL_JUST = {
    "age": "Idade em anos. Fator de risco não modificável, associado à prevalência de doenças cardiovasculares.",
    "sex": "1 masculino, 0 feminino. Diferenças epidemiológicas entre sexos.",
    "trestbps": "Pressão arterial em repouso (mmHg). Diagnóstico de hipertensão, risco de IAM/AVC.",
    "chol": "Colesterol sérico (mg/dL). Níveis elevados indicam risco aterosclerótico.",
    "fbs": "Glicemia em jejum >120 mg/dL (1 sim, 0 não). Indica diabetes, fator de risco cardiovascular.",
    "restecg": "Resultados do ECG de repouso. Alterações elétricas cardíacas.",
    "thalach": "Frequência cardíaca máxima alcançada. Resposta cardiovascular ao esforço.",
    "exang": "Angina induzida por exercício (1 sim, 0 não). Indicador típico de doença coronariana.",
    "oldpeak": "Depressão do segmento ST induzida por exercício. Marcador de isquemia.",
    "slope": "Inclinação do segmento ST no pico do exercício. Relacionado a distúrbios isquêmicos.",
    "ca": "Número de vasos principais corados por fluoroscopia (0–3). Gravidade anatômica.",
    "thal": "Talassemia: 3 normal, 6 defeito fixo, 7 defeito reversível.",
    "cp": "Tipo de dor no peito (0–3). Associada a angina e doença coronariana.",
    "target": "Variável alvo binária: 1 = presença, 0 = ausência de doença cardíaca.",
}

def main(outdir="."):
    # baixando dataset e salvando em csv
    base = Path(outdir).resolve()
    num_dir = base / "data" / "uci_hearth_disease"
    num_dir.mkdir(parents=True, exist_ok=True)

    ds = fetch_ucirepo(id=45)  # numero do heart disease dataset
    vars_df: pd.DataFrame = ds.variables

    if hasattr(ds.data, "original") and isinstance(ds.data.original, pd.DataFrame):
        df = ds.data.original.copy()
    else:
        parts = []
        for attr in ("ids", "features", "targets"):
            part = getattr(ds.data, attr, None)
            if isinstance(part, pd.DataFrame) and not part.empty:
                parts.append(part)
        df = pd.concat(parts, axis=1)

    csv_path = num_dir / "pacientes.csv"
    df.to_csv(csv_path, index=False)

    # codebook em json
    codebook = []
    for _, row in vars_df.iterrows():
        vname = str(row.get("name"))
        codebook.append({
            "name": vname,
            "role": row.get("role"),
            "type": row.get("type"),
            "description": row.get("description"),
            "units": row.get("units"),
            "missing_values": bool(row.get("missing_values")) if pd.notna(row.get("missing_values")) else None,
            "nota_clinica": CLINICAL_JUST.get(vname)
        })

    (num_dir / "codebook.json").write_text(json.dumps(codebook, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"CSV salvo em: {csv_path}")
    print(f"Codebook salvo em: {num_dir / 'codebook.json'}")

if __name__ == "__main__":
    main()
