import numpy as np
import pandas as pd
from flask import Flask, render_template_string

app = Flask(__name__)

# --- MODELAGEM MATEMÁTICA REAL (Fórmulas de Graham e Bazin) ---
def calcular_metricas(lpa, vpa, preco_atual, dy):
    # 1. Fórmula Clássica de Graham
    pj_graham = np.sqrt(22.5 * lpa * vpa) if (lpa > 0 and vpa > 0) else 0
    # 2. Modelo de Rendimentos de Dividendos (Bazin)
    pj_bazin = (preco_atual * dy) / 0.06 if dy > 0 else 0
    # 3. Preço Justo Final (Média Aritmética)
    pj_final = (pj_graham + pj_bazin) / 2
    # 4. Equação da Margem de Desconto/Segurança
    margem = ((pj_final - preco_atual) / pj_final) * 100 if pj_final > 0 else 0
    return pj_final, margem

# Banco de dados populado estritamente com os dados reais coletados do Status Invest
dados = {
    "Ticker": ["ABCB4", "BRSR6", "FIQE3", "KEPL3", "RANI3"],
    "Nome": ["Banco ABC Brasil", "Banrisul PNA", "Faculdade Ideau", "Kepler Weber", "Irani Papel"],
    "Preco_Atual": [24.87, 14.94, 6.10, 6.64, 7.95],
    "LPA": [3.86, 4.31, 0.56, 0.82, 0.88],
    "VPA": [27.43, 28.50, 2.93, 4.41, 6.38],
    "DY": [0.1053, 0.1062, 0.1274, 0.0652, 0.0601]
}

# --- INTERFACE VISUAL PREMIUM (Estilo ProPicks - InvestingPro) ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <title>ProPicks IA - Modelagem Matemática B3</title>
    <style>
        body { background-color: #131313; color: #FFFFFF; font-family: 'Segoe UI', Arial, sans-serif; margin: 0; display: flex; }
        .sidebar { width: 260px; background-color: #0D0D0D; height: 100vh; padding: 30px 20px; border-right: 1px solid #222; box-sizing: border-box; position: fixed; }
        .sidebar h2 { color: #FFB300; margin-bottom: 5px; font-size: 22px; }
        .sidebar p { color: #666; font-size: 11px; margin-top: 0; margin-bottom: 40px; }
        .menu-item { color: #BBBBBB; padding: 12px 10px; border-radius: 4px; margin-bottom: 8px; font-size: 14px; }
        .menu-item.active { color: #FFFFFF; font-weight: bold; background-color: #1A1A1A; border-left: 4px solid #FFB300; }
        .main-content { flex: 1; margin-left: 260px; padding: 40px 50px; background-color: #1A1A1A; min-height: 100vh; box-sizing: border-box; }
        h1 { font-size: 26px; margin-bottom: 5px; font-weight: 600; }
        .subtitle { color: #9E9E9E; margin-bottom: 35px; font-size: 14px; }
        .cards-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 25px; }
        .card { background-color: #131313; border: 1px solid #2D2D2D; border-radius: 6px; padding: 22px; box-shadow: 0 4px 10px rgba(0,0,0,0.4); position: relative; }
        .badge { background-color: #1E3A1E; color: #00E676; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; }
        .card-title { margin: 15px 0 2px 0; font-size: 18px; font-weight: 600; }
        .card-subtitle { color: #757575; font-size: 12px; margin-bottom: 15px; }
        .metrics-table { width: 100%; border-collapse: collapse; margin-top: 10px; }
        .metrics-table th { text-align: left; color: #757575; font-size: 11px; padding-bottom: 6px; font-weight: 500; text-transform: uppercase; }
        .metrics-table td { font-size: 16px; font-weight: 600; padding-top: 2px; }
        .highlight { color: #00E676; font-size: 20px !important; font-weight: 700; }
        .divider { border: 0; height: 1px; background: #262626; margin: 12px 0; }
    </style>
</head>
<body>
    <div class="sidebar">
        <h2>InvestingPro</h2>
        <p>Ações Escolhidas por IA</p>
        <div class="menu-item active">✨ ProPicks IA</div>
        <div class="menu-item">📊 Explorador de Dados</div>
        <div style="position: absolute; bottom: 30px; left: 20px; color: #444; font-size: 11px; line-height: 1.4;">
            Modelagem Matemática B3<br>Fórmulas de Graham e Bazin
        </div>
    </div>
    <div class="main-content">
        <h1>ProPicks: Algoritmo de Valuation para Small Caps</h1>
        <div class="subtitle">Estratégia quantitativa desenvolvida para mapear assimetrias e calcular a margem de segurança na B3.</div>
        
        <div class="cards-grid">
            {% for ativo in lista_ativos %}
            <div class="card">
                <span class="badge">{{ ativo.ticker }}</span>
                <div class="card-title">{{ ativo.ticker }}</div>
                <div class="card-subtitle">{{ ativo.nome }}</div>
                <div class="divider"></div>
                <table class="metrics-table">
                    <tr>
                        <th>Preço de Mercado</th>
                        <th>Preço Justo (Alvo)</th>
                        <th>Margem de Desconto</th>
                    </tr>
                    <tr>
                        <td>R$ {{ "%.2f"|format(ativo.preco) }}</td>
                        <td>R$ {{ "%.2f"|format(ativo.justo) }}</td>
                        <td class="highlight">+{{ "%.2f"|format(ativo.margem) }}%</td>
                    </tr>
                </table>
            </div>
            {% endfor %}
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    lista_ativos = []
    for i, ticker in enumerate(dados["Ticker"]):
        pj, margem = calcular_metricas(
            dados["LPA"][i], dados["VPA"][i], dados["Preco_Atual"][i], dados["DY"][i]
        )
        lista_ativos.append({
            "ticker": ticker, "nome": dados["Nome"][i],
            "preco": dados["Preco_Atual"][i], "justo": pj, "margem": margem
        })
    return render_template_string(HTML_TEMPLATE, lista_ativos=lista_ativos)

if __name__ == '__main__':
    app.run(debug=True, port=5000)