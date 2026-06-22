import numpy as np
import pandas as pd
from flask import Flask, render_template_string

app = Flask(__name__)

# --- MODELAGEM MATEMÁTICA ---
def calcular_metricas(lpa, vpa, preco_atual, dy):
    # Fórmula de Graham
    pj_graham = np.sqrt(22.5 * lpa * vpa) if (lpa > 0 and vpa > 0) else 0
    # Modelo de Bazin
    pj_bazin = (preco_atual * dy) / 0.06 if dy > 0 else 0
    # Preço Justo Híbrido (Média)
    pj_final = (pj_graham + pj_bazin) / 2
    # Margem de Desconto
    margem = ((pj_final - preco_atual) / pj_final) * 100 if pj_final > 0 else 0
    return pj_final, margem

# Dados do estudo real de Small Caps
dados = {
    "Ticker": ["BRSR6", "FIQE3", "KEPL3", "RANI3"],
    "Nome": ["Banrisul PNA", "Faculdade Ideau", "Kepler Weber", "Irani Papel"],
    "Preco_Atual": [14.94, 6.10, 6.64, 7.95],
    "LPA": [4.31, 0.56, 0.82, 0.88],
    "VPA": [28.50, 2.93, 4.41, 6.38],
    "DY": [0.1062, 0.1274, 0.0652, 0.0601]
}

# --- INTERFACE VISUAL (DARK THEME) ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <title>InvestingPro IA - Small Caps</title>
    <style>
        body { background-color: #131313; color: #FFFFFF; font-family: 'Segoe UI', Arial, sans-serif; margin: 0; display: flex; }
        .sidebar { width: 260px; background-color: #0D0D0D; height: 100vh; padding: 30px 20px; border-right: 1px solid #222; box-sizing: border-box; position: fixed; }
        .sidebar h2 { color: #FFB300; margin-bottom: 40px; }
        .menu-item { color: #BBBBBB; padding: 12px 10px; border-radius: 4px; margin-bottom: 8px; }
        .menu-item.active { color: #FFFFFF; font-weight: bold; background-color: #1A1A1A; border-left: 4px solid #FFB300; }
        .main-content { flex: 1; margin-left: 260px; padding: 40px 50px; }
        .cards-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(400px, 1fr)); gap: 25px; }
        .card { background-color: #1E1E1E; border: 1px solid #2D2D2D; border-radius: 8px; padding: 24px; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
        .badge { background-color: #2E7D32; color: white; padding: 4px 10px; border-radius: 4px; font-weight: bold; font-size: 12px; }
        .metrics-table { width: 100%; border-collapse: collapse; margin-top: 15px; }
        .metrics-table th { text-align: left; color: #9E9E9E; font-size: 12px; padding-bottom: 8px; }
        .metrics-table td { font-size: 18px; }
        .highlight { color: #00E676; font-size: 24px; font-weight: bold; }
    </style>
</head>
<body>
    <div class="sidebar">
        <h2>InvestingPro ⚡</h2>
        <div class="menu-item active">🎯 ProPicks IA</div>
        <div style="margin-top:100px; color:#444; font-size:12px;">Modelagem Matemática B3<br>Análise de Margem de Segurança</div>
    </div>
    <div class="main-content">
        <h1>ProPicks: Mapeamento de Small Caps</h1>
        <p style="color:#9E9E9E; margin-bottom:40px;">Algoritmo de precificação baseado nas fórmulas clássicas de Graham e Bazin.</p>
        <div class="cards-grid">
            {% for ativo in lista_ativos %}
            <div class="card">
                <span class="badge">{{ ativo.ticker }}</span>
                <h3 style="margin: 15px 0 5px 0;">{{ ativo.nome }}</h3>
                <hr style="border:0; height:1px; background:#333;">
                <table class="metrics-table">
                    <tr>
                        <th>Preço Atual</th>
                        <th>Preço Justo</th>
                        <th>Margem Desconto</th>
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