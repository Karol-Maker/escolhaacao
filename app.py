import numpy as np
import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)

# --- MODELAGEM MATEMÁTICA CONFORME DIRETRIZES DOCENTES ---
def calcular_metricas(lpa, vpa, preco_atual, dy):
    # 1. Fórmula Clássica de Graham (PJ_Graham)
    pj_graham = np.sqrt(22.5 * lpa * vpa) if (lpa > 0 and vpa > 0) else 0
    
    # 2. Modelo de Rendimentos de Dividendos - Método de Bazin (PJ_Div)
    d0 = preco_atual * dy
    pj_div = d0 / 0.06 if d0 > 0 else 0
    
    # 3. Preço Justo Final (PJ) - Média aritmética simples entre os dois modelos
    pj_final = (pj_graham + pj_div) / 2
    
    # 4. Fórmula da Margem de Desconto (D)
    margem = ((pj_final - preco_atual) / pj_final) * 100 if pj_final > 0 else 0
    return pj_final, margem

# BANCO DE DADOS EXPANDIDO: Inclui ativos Abaixo, Na Média e Acima do Preço Justo
dados = {
    "Ticker": [
        "ABCB4", "BRSR6", "FIQE3", "KEPL3", "RANI3",  # Originais (Abaixo do PJ)
        "EGIE3", "ITUB4",                             # Novos: Na Média (D próximo de 0%)
        "WEGE3", "MGLU3"                              # Novos: Acima do PJ (D negativo)
    ],
    "Nome": [
        "Banco ABC Brasil", "Banrisul PNA", "Faculdade Ideau", "Kepler Weber", "Irani Papel",
        "Engie Brasil", "Itaú Unibanco",
        "Weg S.A.", "Magazine Luiza"
    ],
    "Preco_Atual": [
        24.87, 14.94, 6.10, 6.64, 7.95,
        42.10, 34.50,
        51.20, 12.80
    ],
    "LPA": [
        3.86, 4.31, 0.56, 0.82, 0.88,
        3.45, 3.20,
        0.85, -0.10
    ],
    "VPA": [
        27.43, 28.50, 2.93, 4.41, 6.38,
        11.80, 19.10,
        4.20, 1.80
    ],
    "DY": [
        0.1053, 0.1062, 0.1274, 0.0652, 0.0601,
        0.0610, 0.0580,
        0.0150, 0.0000
    ]
}

# --- ESTILIZAÇÃO E BASE COMPARTILHADA (CSS) ---
ESTILOS_CSS = """
<style>
    body { background-color: #131313; color: #FFFFFF; font-family: 'Segoe UI', Arial, sans-serif; margin: 0; display: flex; }
    .sidebar { width: 280px; background-color: #0D0D0D; height: 100vh; padding: 30px 20px; border-right: 1px solid #222; box-sizing: border-box; position: fixed; display: flex; flex-direction: column; }
    .sidebar h2 { color: #FFB300; margin-bottom: 5px; font-size: 22px; }
    .sidebar p { color: #666; font-size: 11px; margin-top: 0; margin-bottom: 25px; }
    
    .nav-menu { list-style: none; padding: 0; margin: 0 0 25px 0; border-bottom: 1px solid #222; padding-bottom: 15px; }
    .nav-menu li { margin-bottom: 10px; }
    .nav-menu a { color: #9E9E9E; text-decoration: none; font-size: 14px; font-weight: 600; display: block; padding: 10px; border-radius: 4px; transition: 0.2s; }
    .nav-menu a:hover { background-color: #1A1A1A; color: #FFFFFF; }
    .nav-menu a.active { background-color: #FFB300; color: #000000; }

    .main-content { flex: 1; margin-left: 280px; padding: 40px 50px; background-color: #1A1A1A; min-height: 100vh; box-sizing: border-box; }
    h1 { font-size: 26px; margin-bottom: 5px; font-weight: 600; }
    .subtitle { color: #9E9E9E; margin-bottom: 35px; font-size: 14px; }
    
    .filter-card, .info-card { background-color: #131313; border: 1px solid #2D2D2D; padding: 18px; border-radius: 6px; margin-bottom: 18px; }
    .info-card { padding: 30px; margin-bottom: 30px; box-shadow: 0 4px 10px rgba(0,0,0,0.4); }
    .info-card h3 { color: #FFB300; margin-top: 0; font-size: 20px; font-weight: 600; border-bottom: 1px solid #262626; padding-bottom: 10px; }
    .info-card p { color: #CCCCCC; font-size: 14px; line-height: 1.6; }
    
    label { display: block; color: #9E9E9E; font-size: 11px; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600; }
    input[type="text"], select { width: 100%; background: #1A1A1A; border: 1px solid #444; padding: 10px; color: white; border-radius: 4px; box-sizing: border-box; font-size: 14px; }
    input:focus, select:focus { border-color: #FFB300; outline: none; }
    
    .btn-container { margin-top: 5px; margin-bottom: 20px; }
    button { background-color: #FFB300; color: #000; border: none; padding: 12px 20px; font-weight: bold; border-radius: 4px; cursor: pointer; width: 100%; font-size: 14px; text-transform: uppercase; letter-spacing: 0.5px; }
    button:hover { background-color: #FFA000; }
    
    .cards-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 25px; }
    .card { background-color: #131313; border: 1px solid #2D2D2D; border-radius: 6px; padding: 22px; box-shadow: 0 4px 10px rgba(0,0,0,0.4); }
    .badge { background-color: #222; color: #FFB300; padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 11px; }
    .card-title { margin: 15px 0 2px 0; font-size: 18px; font-weight: 600; }
    .card-subtitle { color: #757575; font-size: 12px; margin-bottom: 15px; }
    
    .metrics-table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    .metrics-table th { text-align: left; color: #757575; font-size: 11px; padding-bottom: 6px; font-weight: 500; text-transform: uppercase; }
    .metrics-table td { font-size: 16px; font-weight: 600; padding-top: 2px; }
    
    .status-badge { display: inline-block; padding: 2px 6px; border-radius: 3px; font-size: 11px; font-weight: bold; margin-top: 5px; }
    .status-abaixo { background-color: #1E3A1E; color: #00E676; }
    .status-media { background-color: #2A2A15; color: #FFD600; }
    .status-acima { background-color: #3A1E1E; color: #FF5252; }
    
    .divider { border: 0; height: 1px; background: #262626; margin: 12px 0; }
    .footer-text { color: #444; font-size: 11px; line-height: 1.4; padding: 10px 0; margin-top: auto; }
    .formula-box { background-color: #1A1A1A; border: 1px solid #333; padding: 15px; border-radius: 4px; font-family: 'Courier New', Courier, monospace; color: #FFB300; font-size: 15px; margin: 15px 0; font-weight: bold; }
</style>
"""

HTML_PRINCIPAL = f"""
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <title>ProPicks IA - Filtros e Modelagem B3</title>
    {ESTILOS_CSS}
</head>
<body>
    <div class="sidebar">
        <h2>InvestingPro</h2>
        <p>Ações Escolhidas por IA</p>
        <ul class="nav-menu">
            <li><a href="/" class="active">📊 Painel de Ativos</a></li>
            <li><a href="/sobre">💡 Sobre o Projeto</a></li>
        </ul>
        <form method="GET" action="/">
            <div class="filter-card">
                <div class="form-group">
                    <label for="busca">1. Nome ou Ticker:</label>
                    <input type="text" id="busca" name="busca" value="{{{{ busca_atual }}}}" placeholder="Ex: BRSR6 ou Banco">
                </div>
            </div>
            <div class="filter-card">
                <div class="form-group">
                    <label for="status_preco">2. Status do Preço (PJ):</label>
                    <select id="status_preco" name="status_preco">
                        <option value="TODOS" {{{{ 'selected' if status_atual == 'TODOS' }}}}>Todos os Ativos</option>
                        <option value="ABAIXO" {{{{ 'selected' if status_atual == 'ABAIXO' }}}}>Abaixo do Preço Justo (D > 3%)</option>
                        <option value="MEDIA" {{{{ 'selected' if status_atual == 'MEDIA' }}}}>Na Média (-3% ≤ D ≤ 3%)</option>
                        <option value="ACIMA" {{{{ 'selected' if status_atual == 'ACIMA' }}}}>Acima do Preço Justo (D < -3%)</option>
                    </select>
                </div>
            </div>
            <div class="btn-container">
                <button type="submit">Aplicar Filtros</button>
            </div>
        </form>
        <div class="footer-text">Modelagem Matemática B3<br>Fórmulas de Graham e Bazin</div>
    </div>
    <div class="main-content">
        <h1>Análise Avançada de Small Caps</h1>
        <div class="subtitle">Filtre os ativos em tempo real utilizando blocos modulares de busca e limites de Margem de Segurança (D).</div>
        <div class="cards-grid">
            {{% for ativo in lista_ativos %}}
            <div class="card">
                <span class="badge">{{{{ ativo.ticker }}}}</span>
                {{% if ativo.status_classe == 'ABAIXO' %}}
                    <span class="status-badge status-abaixo">Abaixo do PJ (Descontada)</span>
                {{% elif ativo.status_classe == 'MEDIA' %}}
                    <span class="status-badge status-media">Na Média (Preço Justo)</span>
                {{% else %}}
                    <span class="status-badge status-acima">Acima do PJ (Valorizada)</span>
                {{% endif %}}
                <div class="card-title">{{{{ ativo.ticker }}}}</div>
                <div class="card-subtitle">{{{{ ativo.nome }}}}</div>
                <div class="divider"></div>
                <table class="metrics-table">
                    <tr>
                        <th>Preço de Mercado (PV)</th>
                        <th>Preço Justo (PJ)</th>
                        <th>Margem Desconto (D)</th>
                    </tr>
                    <tr>
                        <td>R$ {{{{ "%.2f"|format(ativo.preco) }}}}</td>
                        <td>R$ {{{{ "%.2f"|format(ativo.justo) }}}}</td>
                        <td style="color: {{{{ '#00E676' if ativo.margem >= 0 else '#FF5252' }}}}; font-size: 20px; font-weight: 700;">
                            {{{{ '+' if ativo.margem >= 0 }}}}{{{{ "%.2f"|format(ativo.margem) }}}}%
                        </td>
                    </tr>
                </table>
            </div>
            {{% else %}}
            <p style="color: #9E9E9E;">Nenhum ativo corresponde aos filtros selecionados simultaneamente.</p>
            {{% endfor %}}
        </div>
    </div>
</body>
</html>
"""

HTML_SOBRE = f"""
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <title>ProPicks IA - Fundamentos do Projeto</title>
    {ESTILOS_CSS}
</head>
<body>
    <div class="sidebar">
        <h2>InvestingPro</h2>
        <p>Ações Escolhidas por IA</p>
        <ul class="nav-menu">
            <li><a href="/">📊 Painel de Ativos</a></li>
            <li><a href="/sobre" class="active">💡 Sobre o Projeto</a></li>
        </ul>
        <div class="footer-text">Modelagem Matemática B3<br>Fórmulas de Graham e Bazin</div>
    </div>
    <div class="main-content">
        <h1>Metodologia Científica e Apresentação</h1>
        <div class="subtitle">Entenda os fundamentos e a modelagem quantitativa aplicada no desenvolvimento deste algoritmo.</div>
        <div class="info-card">
            <h3>💡 Ideia Geral do Projeto e Contexto de Mercado</h3>
            <p>As <strong>Small Caps</strong> enfrentam severas barreiras para atrair investidores devido à baixa liquidez, escassez de cobertura por analistas e alta volatilidade.</p>
            <p>Este projeto foi concebido para automatizar a análise fundamentalista quantitativa, eliminando os cálculos manuais lentos e gerando alertas imediatos.</p>
        </div>
        <div class="info-card">
            <h3>🧮 Modelagem Matemática e Memorial de Cálculo</h3>
            <p><strong>1. Fórmula Clássica de Graham:</strong></p>
            <div class="formula-box">PJ_Graham = √(22,5 × LPA × VPA)</div>
            <p><strong>2. Modelo de Rendimentos (Bazin):</strong></p>
            <div class="formula-box">PJ_Div = D0 / 0,06</div>
            <p><strong>3. Preço Justo Adotado (PJ) & Margem (D):</strong></p>
            <div class="formula-box">PJ = (PJ_Graham + PJ_Div) / 2</div>
            <div class="formula-box">D = ((PJ - PV) / PJ) × 100</div>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    busca = request.args.get('busca', '').strip().upper()
    status_preco = request.args.get('status_preco', 'TODOS')
    lista_ativos = []
    
    for i, ticker in enumerate(dados["Ticker"]):
        nome = dados["Nome"][i]
        if busca and (busca not in ticker and busca not in nome.upper()):
            continue
            
        preco = dados["Preco_Atual"][i]
        pj, margem = calcular_metricas(dados["LPA"][i], dados["VPA"][i], preco, dados["DY"][i])
        
        # Margem de tolerância de 3% para classificar como "Na Média"
        if margem > 3:
            classe = "ABAIXO"
        elif -3 <= margem <= 3:
            classe = "MEDIA"
        else:
            classe = "ACIMA"
            
        if status_preco != "TODOS" and status_preco != classe:
            continue
            
        lista_ativos.append({
            "ticker": ticker, "nome": nome, "preco": preco, 
            "justo": pj, "margem": margem, "status_classe": classe
        })

    return render_template_string(HTML_PRINCIPAL, lista_ativos=lista_ativos, busca_atual=busca, status_atual=status_preco)

@app.route('/sobre')
def sobre():
    return render_template_string(HTML_SOBRE)

if __name__ == '__main__':
    app.run(debug=True, port=5000)