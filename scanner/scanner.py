import numpy as np
import pandas as pd


def calcular_preco_justo_graham(lpa, vpa):
    """Calcula o Preço Justo usando a Fórmula de Graham."""
    if lpa <= 0 or vpa <= 0:
        return 0.0
    # Fórmula: PJ = sqrt(22.5 * LPA * VPA)
    return np.sqrt(22.5 * lpa * vpa)


def calcular_preco_justo_bazin(pv, dy):
    """Calcula o Preço Justo usando o Método de Bazin (Perpetuidade a 6% a.a.)."""
    # d0 = PV * DY (onde DY é a taxa em decimal, ex: 0.1062 para 10.62%)
    d0 = pv * dy
    # PJ = d1 / 0.06 (simplificado assumindo d1 aprox d0)
    return d0 / 0.06


def calcular_margem_desconto(preco_atual, preco_justo):
    """Calcula a porcentagem de desconto em relação ao Preço Justo."""
    if preco_justo <= 0:
        return 0.0
    return ((preco_justo - preco_atual) / preco_justo) * 100


# 1. Base de Dados de Exemplo (Extraída do relatório em anexo)
dados_acoes = {
    "Ticker": ["ABCB4", "BRSR6", "KEPL3", "RANI3", "FIQE3"],
    "Preco_Atual": [24.87, 14.94, 6.64, 7.95, 6.10],
    "LPA": [3.86, 4.31, 0.82, 0.88, 0.56],
    "VPA": [27.43, 28.50, 4.41, 6.38, 2.93],
    "Dividend_Yield": [
        0.1053,
        0.1062,
        0.0652,
        0.0601,
        0.1274,
    ],  # Formato decimal (ex: 10.53%)
}

# Criando o DataFrame do Pandas
df = pd.DataFrame(dados_acoes)

# 2. Processamento Algorítmico (Modelagem Matemática)
df["PJ_Graham"] = df.apply(
    lambda r: calcular_preco_justo_graham(r["LPA"], r["VPA"]), axis=1
)
df["PJ_Bazin"] = df.apply(
    lambda r: calcular_preco_justo_bazin(r["Preco_Atual"], r["Dividend_Yield"]),
    axis=1,
)

# Preço Justo Final é a média aritmética simples entre os dois modelos
df["Preco_Justo_Final"] = (df["PJ_Graham"] + df["PJ_Bazin"]) / 2

# Cálculo da Margem de Desconto / Segurança (D)
df["Margem_Desconto_%"] = df.apply(
    lambda r: calcular_margem_desconto(
        r["Preco_Atual"], r["Preco_Justo_Final"]
    ),
    axis=1,
)

# 3. Filtragem Inteligente (Ações Atrativas: Desconto acima de 20%)
# De acordo com os critérios definidos no relatório
margem_minima = 20.0
df_atrativas = df[df["Margem_Desconto_%"] >= margem_minima].sort_values(
    by="Margem_Desconto_%", ascending=False
)

# --- Exibição dos Resultados ---
print("=== TODAS AS SMALL CAPS AVALIADAS ===")
print(
    df[
        [
            "Ticker",
            "Preco_Atual",
            "Preco_Justo_Final",
            "Margem_Desconto_%",
        ]
    ].to_string(index=False, float_format=lambda x: f"{x:.2f}")
)

print(f"\n=== PRO-PICKS: SMALL CAPS ATRATIVAS (Margem > {margem_minima}%) ===")
if not df_atrativas.empty:
    print(
        df_atrativas[
            ["Ticker", "Preco_Atual", "Preco_Justo_Final", "Margem_Desconto_%"]
        ].to_string(index=False, float_format=lambda x: f"{x:.2f}")
    )
else:
    print("Nenhuma ação atingiu a margem de segurança estipulada.")