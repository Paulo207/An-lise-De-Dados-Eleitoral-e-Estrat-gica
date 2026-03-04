"""
Dashboard Eleitoral 2016 - Análise de Candidaturas a Vereador
Autor: Paulo Andre | Analista de Dados
Fonte: TSE - Municípios com mais de 50.000 eleitores

Como rodar:
    pip install streamlit plotly pandas
    streamlit run dashboard_eleitoral.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# ─────────────────────────────────────────────
# CONFIGURAÇÃO DA PÁGINA
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard Eleitoral 2016",
    page_icon="🗳️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CORES E ESTILO
# ─────────────────────────────────────────────
COR_MASCULINO = "#1A3C6E"
COR_FEMININO  = "#C0392B"
COR_APTO      = "#1B6B3A"
COR_INAPTO    = "#E74C3C"
COR_FUNDO     = "#F0F4F8"
PALETTE       = [COR_MASCULINO, COR_FEMININO, "#F39C12", "#8E44AD", "#16A085"]

st.markdown("""
<style>
    .main { background-color: #F0F4F8; }
    .block-container { padding-top: 1.5rem; padding-bottom: 1rem; }
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border-left: 5px solid #1A3C6E;
        margin-bottom: 10px;
    }
    .metric-card h2 { color: #1A3C6E; font-size: 2rem; margin: 0; }
    .metric-card p  { color: #555; font-size: 0.9rem; margin: 4px 0 0 0; }
    .section-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: #1A3C6E;
        border-bottom: 3px solid #1A3C6E;
        padding-bottom: 6px;
        margin-bottom: 16px;
    }
    .stSelectbox label, .stMultiSelect label { font-weight: 600; color: #1A3C6E; }
    div[data-testid="stMetricValue"] { font-size: 2rem; color: #1A3C6E; }
    .sidebar .sidebar-content { background-color: #1A3C6E; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# CARREGAMENTO DE DADOS
# ─────────────────────────────────────────────
@st.cache_data
def carregar_dados(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, sep=';', encoding='utf-8-sig')
    df.columns = [c.strip() for c in df.columns]
    df = df.rename(columns={
        'ano_eleicao':                    'ano',
        'sigla_regiao_agreg':             'regiao',
        'descricao_ue':                   'municipio',
        'descricao_ocupacao_agreg':       'ocupacao',
        'descricao_ocupacao_agreg1':      'carreira',
        'incumb.xdesaf.':                 'incumbente',
        'descricao_sexo':                 'sexo',
        'descricao_grau_instrucao_agreg': 'escolaridade',
        'candidato_apto':                 'apto',
        'receitas_corrig_IPCA_acum.':     'receita',
        'total_votos_turno_1':            'votos',
    })
    df['apto_label']  = df['apto'].map({'S': 'Apto', 'N': 'Inapto'})
    df['eleito']      = (df['votos'] > 0) & (df['apto'] == 'S')
    return df

# ─── Caminho do arquivo ───────────────────────
DATA_PATH = "2016_441 municipios_aptos_inaptos.csv"

try:
    df = carregar_dados(DATA_PATH)
except FileNotFoundError:
    st.error(f"❌ Arquivo '{DATA_PATH}' não encontrado. Coloque-o na mesma pasta do script.")
    st.stop()

# ─────────────────────────────────────────────
# SIDEBAR - FILTROS
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🗳️ Dashboard Eleitoral")
    st.markdown("**Eleições Municipais 2016**")
    st.markdown("Vereadores · Municípios > 50k eleitores")
    st.markdown("---")

    st.markdown("### 🔍 Filtros")

    regioes = sorted(df['regiao'].unique())
    regiao_sel = st.multiselect("Região", regioes, default=regioes, key="regiao")

    sexos = sorted(df['sexo'].unique())
    sexo_sel = st.multiselect("Sexo", sexos, default=sexos, key="sexo")

    esc_opts = sorted(df['escolaridade'].unique())
    esc_sel = st.multiselect("Escolaridade", esc_opts, default=esc_opts, key="esc")

    apto_opts = ['Apto', 'Inapto']
    apto_sel = st.multiselect("Situação da Candidatura", apto_opts, default=apto_opts, key="apto")

    incumbente_opts = sorted(df['incumbente'].unique())
    incumbente_sel = st.multiselect("Incumbente / Desafiante", incumbente_opts, default=incumbente_opts, key="inc")

    st.markdown("---")
    st.caption("Fonte: TSE · Elaborado por Paulo Andre")

# ─────────────────────────────────────────────
# APLICAR FILTROS
# ─────────────────────────────────────────────
mask = (
    df['regiao'].isin(regiao_sel) &
    df['sexo'].isin(sexo_sel) &
    df['escolaridade'].isin(esc_sel) &
    df['apto_label'].isin(apto_sel) &
    df['incumbente'].isin(incumbente_sel)
)
dff = df[mask].copy()

if dff.empty:
    st.warning("⚠️ Nenhum dado com os filtros selecionados.")
    st.stop()

# ─────────────────────────────────────────────
# CABEÇALHO
# ─────────────────────────────────────────────
st.markdown("# 🗳️ Dashboard Eleitoral 2016")
st.markdown("**Análise de Candidaturas a Vereador · Municípios com mais de 50.000 eleitores · TSE**")
st.markdown("---")

# ─────────────────────────────────────────────
# KPIs - LINHA 1
# ─────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)

total_cand     = len(dff)
total_aptos    = (dff['apto'] == 'S').sum()
pct_aptos      = total_aptos / total_cand * 100
pct_feminino   = (dff['sexo'] == 'FEMININO').sum() / total_cand * 100
receita_total  = dff['receita'].sum()
receita_media  = dff['receita'].mean()
votos_media    = dff['votos'].mean()

k1.metric("Total de Candidaturas", f"{total_cand:,}".replace(',', '.'))
k2.metric("Candidaturas Aptas", f"{total_aptos:,}".replace(',', '.'), f"{pct_aptos:.1f}%")
k3.metric("Participação Feminina", f"{pct_feminino:.1f}%")
k4.metric("Receita Total (R$)", f"{receita_total/1e6:.1f}M")
k5.metric("Receita Média (R$)", f"{receita_media:,.0f}".replace(',', '.'))

st.markdown("---")

# ─────────────────────────────────────────────
# SEÇÃO 1 — PERFIL DAS CANDIDATURAS
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">📊 Perfil das Candidaturas</div>', unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

# Gráfico 1 — Aptos vs Inaptos por Sexo
with col1:
    apto_sexo = dff.groupby(['sexo', 'apto_label']).size().reset_index(name='n')
    fig = px.bar(
        apto_sexo, x='sexo', y='n', color='apto_label',
        color_discrete_map={'Apto': COR_APTO, 'Inapto': COR_INAPTO},
        barmode='group', title='Aptos vs Inaptos por Sexo',
        labels={'sexo': 'Sexo', 'n': 'Candidaturas', 'apto_label': 'Situação'},
        text_auto=True
    )
    fig.update_layout(height=340, plot_bgcolor='white', paper_bgcolor='white',
                      title_font_size=14, legend_title_text='')
    st.plotly_chart(fig, use_container_width=True)

# Gráfico 2 — Escolaridade por Sexo
with col2:
    esc_sex = dff.groupby(['escolaridade', 'sexo']).size().reset_index(name='n')
    esc_order = ['FUNDAMENTAL', 'MÉDIO', 'SUPERIOR']
    fig2 = px.bar(
        esc_sex, x='escolaridade', y='n', color='sexo',
        color_discrete_map={'MASCULINO': COR_MASCULINO, 'FEMININO': COR_FEMININO},
        barmode='group', title='Escolaridade por Sexo',
        category_orders={'escolaridade': esc_order},
        labels={'escolaridade': 'Grau de Instrução', 'n': 'Candidaturas', 'sexo': 'Sexo'}
    )
    fig2.update_layout(height=340, plot_bgcolor='white', paper_bgcolor='white',
                       title_font_size=14, legend_title_text='')
    st.plotly_chart(fig2, use_container_width=True)

# Gráfico 3 — Distribuição por Região
with col3:
    reg = dff.groupby('regiao').size().reset_index(name='n').sort_values('n', ascending=True)
    fig3 = px.bar(
        reg, x='n', y='regiao', orientation='h',
        title='Candidaturas por Região',
        color='n', color_continuous_scale='Blues',
        labels={'n': 'Candidaturas', 'regiao': 'Região'}
    )
    fig3.update_layout(height=340, plot_bgcolor='white', paper_bgcolor='white',
                       title_font_size=14, coloraxis_showscale=False)
    st.plotly_chart(fig3, use_container_width=True)

# ─────────────────────────────────────────────
# SEÇÃO 2 — RECEITAS DE CAMPANHA
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">💰 Receitas de Campanha</div>', unsafe_allow_html=True)

col4, col5, col6 = st.columns(3)

# Receita média por sexo
with col4:
    rec_sex = dff.groupby('sexo')['receita'].mean().reset_index()
    rec_sex.columns = ['sexo', 'receita_media']
    fig4 = px.bar(
        rec_sex, x='sexo', y='receita_media', color='sexo',
        color_discrete_map={'MASCULINO': COR_MASCULINO, 'FEMININO': COR_FEMININO},
        title='Receita Média por Sexo (R$)',
        labels={'sexo': 'Sexo', 'receita_media': 'Receita Média (R$)'},
        text_auto='.2s'
    )
    fig4.update_layout(height=340, plot_bgcolor='white', paper_bgcolor='white',
                       title_font_size=14, showlegend=False)
    st.plotly_chart(fig4, use_container_width=True)

# Receita por escolaridade
with col5:
    rec_esc = dff.groupby('escolaridade')['receita'].mean().reset_index()
    rec_esc.columns = ['escolaridade', 'receita_media']
    esc_order = ['FUNDAMENTAL', 'MÉDIO', 'SUPERIOR']
    rec_esc['escolaridade'] = pd.Categorical(rec_esc['escolaridade'], categories=esc_order, ordered=True)
    rec_esc = rec_esc.sort_values('escolaridade')
    fig5 = px.bar(
        rec_esc, x='escolaridade', y='receita_media',
        color='receita_media', color_continuous_scale='Blues',
        title='Receita Média por Escolaridade (R$)',
        labels={'escolaridade': 'Grau de Instrução', 'receita_media': 'Receita Média (R$)'},
        text_auto='.2s'
    )
    fig5.update_layout(height=340, plot_bgcolor='white', paper_bgcolor='white',
                       title_font_size=14, coloraxis_showscale=False)
    st.plotly_chart(fig5, use_container_width=True)

# Receita: Incumbente vs Desafiante
with col6:
    rec_inc = dff.groupby('incumbente')['receita'].mean().reset_index()
    rec_inc.columns = ['incumbente', 'receita_media']
    fig6 = px.bar(
        rec_inc, x='incumbente', y='receita_media', color='incumbente',
        color_discrete_sequence=[COR_MASCULINO, '#F39C12'],
        title='Receita Média: Incumbente vs Desafiante (R$)',
        labels={'incumbente': '', 'receita_media': 'Receita Média (R$)'},
        text_auto='.2s'
    )
    fig6.update_layout(height=340, plot_bgcolor='white', paper_bgcolor='white',
                       title_font_size=14, showlegend=False)
    st.plotly_chart(fig6, use_container_width=True)

# ─────────────────────────────────────────────
# SEÇÃO 3 — VOTOS
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">🗳️ Distribuição de Votos</div>', unsafe_allow_html=True)

col7, col8, col9 = st.columns(3)

# Votos médios por sexo
with col7:
    vot_sex = dff.groupby('sexo')['votos'].mean().reset_index()
    vot_sex.columns = ['sexo', 'votos_medio']
    fig7 = px.bar(
        vot_sex, x='sexo', y='votos_medio', color='sexo',
        color_discrete_map={'MASCULINO': COR_MASCULINO, 'FEMININO': COR_FEMININO},
        title='Votos Médios por Sexo',
        labels={'sexo': 'Sexo', 'votos_medio': 'Média de Votos'},
        text_auto='.0f'
    )
    fig7.update_layout(height=320, plot_bgcolor='white', paper_bgcolor='white',
                       title_font_size=14, showlegend=False)
    st.plotly_chart(fig7, use_container_width=True)

# Votos por carreira política
with col8:
    vot_carr = dff.groupby('carreira')['votos'].mean().reset_index()
    vot_carr.columns = ['carreira', 'votos_medio']
    fig8 = px.bar(
        vot_carr, x='carreira', y='votos_medio', color='carreira',
        color_discrete_sequence=[COR_MASCULINO, COR_FEMININO],
        title='Votos Médios por Carreira Política',
        labels={'carreira': '', 'votos_medio': 'Média de Votos'},
        text_auto='.0f'
    )
    fig8.update_layout(height=320, plot_bgcolor='white', paper_bgcolor='white',
                       title_font_size=14, showlegend=False)
    st.plotly_chart(fig8, use_container_width=True)

# Dispersão Receita x Votos
with col9:
    sample = dff[dff['receita'] > 0].sample(min(3000, len(dff[dff['receita'] > 0])), random_state=42)
    fig9 = px.scatter(
        sample, x='receita', y='votos', color='sexo',
        color_discrete_map={'MASCULINO': COR_MASCULINO, 'FEMININO': COR_FEMININO},
        title='Receita vs Votos (amostra)',
        labels={'receita': 'Receita (R$)', 'votos': 'Votos', 'sexo': 'Sexo'},
        opacity=0.5, trendline='ols',
        log_x=True, log_y=True
    )
    fig9.update_layout(height=320, plot_bgcolor='white', paper_bgcolor='white',
                       title_font_size=14, legend_title_text='')
    st.plotly_chart(fig9, use_container_width=True)

# ─────────────────────────────────────────────
# SEÇÃO 4 — TOP MUNICÍPIOS
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">🏙️ Ranking de Municípios</div>', unsafe_allow_html=True)

col10, col11 = st.columns([1.3, 1])

with col10:
    n_mun = st.slider("Número de municípios no ranking", 5, 30, 15)
    top_mun = (
        dff.groupby('municipio')
           .agg(total_receita=('receita', 'sum'),
                total_votos=('votos', 'sum'),
                candidatos=('receita', 'count'))
           .sort_values('total_receita', ascending=False)
           .head(n_mun)
           .reset_index()
           .sort_values('total_receita', ascending=True)
    )
    top_mun['receita_M'] = top_mun['total_receita'] / 1e6

    fig10 = px.bar(
        top_mun, x='receita_M', y='municipio', orientation='h',
        color='receita_M', color_continuous_scale='Blues',
        title=f'Top {n_mun} Municípios — Receita Total (R$ Milhões)',
        labels={'receita_M': 'Receita Total (R$ Mi)', 'municipio': 'Município'},
        text_auto='.1f'
    )
    fig10.update_layout(height=max(380, n_mun * 22), plot_bgcolor='white',
                        paper_bgcolor='white', title_font_size=14,
                        coloraxis_showscale=False)
    st.plotly_chart(fig10, use_container_width=True)

with col11:
    st.markdown("**Tabela — Top Municípios por Receita**")
    display = top_mun[['municipio', 'candidatos', 'total_votos', 'receita_M']].copy()
    display.columns = ['Município', 'Candidatos', 'Total Votos', 'Receita (R$ Mi)']
    display = display.sort_values('Receita (R$ Mi)', ascending=False).reset_index(drop=True)
    display.index += 1
    display['Receita (R$ Mi)'] = display['Receita (R$ Mi)'].map('{:.2f}'.format)
    display['Total Votos'] = display['Total Votos'].map('{:,}'.format).str.replace(',', '.')
    st.dataframe(display, use_container_width=True, height=440)

# ─────────────────────────────────────────────
# SEÇÃO 5 — ANÁLISE DE GÊNERO AVANÇADA
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">⚖️ Comparativo de Gênero por Região</div>', unsafe_allow_html=True)

col12, col13 = st.columns(2)

with col12:
    gen_reg = dff.groupby(['regiao', 'sexo']).agg(
        receita_media=('receita', 'mean'),
        votos_medio=('votos', 'mean')
    ).reset_index()

    fig11 = px.bar(
        gen_reg, x='regiao', y='receita_media', color='sexo',
        color_discrete_map={'MASCULINO': COR_MASCULINO, 'FEMININO': COR_FEMININO},
        barmode='group',
        title='Receita Média por Região e Sexo (R$)',
        labels={'regiao': 'Região', 'receita_media': 'Receita Média (R$)', 'sexo': 'Sexo'}
    )
    fig11.update_layout(height=350, plot_bgcolor='white', paper_bgcolor='white',
                        title_font_size=14, legend_title_text='')
    st.plotly_chart(fig11, use_container_width=True)

with col13:
    fig12 = px.bar(
        gen_reg, x='regiao', y='votos_medio', color='sexo',
        color_discrete_map={'MASCULINO': COR_MASCULINO, 'FEMININO': COR_FEMININO},
        barmode='group',
        title='Votos Médios por Região e Sexo',
        labels={'regiao': 'Região', 'votos_medio': 'Média de Votos', 'sexo': 'Sexo'}
    )
    fig12.update_layout(height=350, plot_bgcolor='white', paper_bgcolor='white',
                        title_font_size=14, legend_title_text='')
    st.plotly_chart(fig12, use_container_width=True)

# ─────────────────────────────────────────────
# SEÇÃO 6 — HEATMAP RECEITA x ESCOLARIDADE x SEXO
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">🔥 Heatmap — Receita Média por Escolaridade e Região</div>', unsafe_allow_html=True)

pivot = dff.pivot_table(
    values='receita', index='escolaridade', columns='regiao', aggfunc='mean'
)
esc_order_idx = [e for e in ['FUNDAMENTAL', 'MÉDIO', 'SUPERIOR'] if e in pivot.index]
pivot = pivot.reindex(esc_order_idx)

fig_heat = go.Figure(data=go.Heatmap(
    z=pivot.values,
    x=pivot.columns.tolist(),
    y=pivot.index.tolist(),
    colorscale='Blues',
    text=np.round(pivot.values, 0).astype(int),
    texttemplate='R$ %{text:,}',
    colorbar=dict(title='Receita Média (R$)')
))
fig_heat.update_layout(
    title='Receita Média (R$) por Escolaridade e Região',
    height=280,
    plot_bgcolor='white',
    paper_bgcolor='white',
    title_font_size=14
)
st.plotly_chart(fig_heat, use_container_width=True)

# ─────────────────────────────────────────────
# SEÇÃO 7 — DISTRIBUIÇÃO DE RECEITAS (BOXPLOT)
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">📦 Distribuição de Receitas por Grupo</div>', unsafe_allow_html=True)

col14, col15 = st.columns(2)

with col14:
    df_box1 = dff[dff['receita'] > 0]
    fig13 = px.box(
        df_box1, x='escolaridade', y='receita', color='sexo',
        color_discrete_map={'MASCULINO': COR_MASCULINO, 'FEMININO': COR_FEMININO},
        category_orders={'escolaridade': ['FUNDAMENTAL', 'MÉDIO', 'SUPERIOR']},
        title='Receita por Escolaridade e Sexo',
        labels={'escolaridade': 'Escolaridade', 'receita': 'Receita (R$)', 'sexo': 'Sexo'},
        log_y=True,
        points=False
    )
    fig13.update_layout(height=360, plot_bgcolor='white', paper_bgcolor='white',
                        title_font_size=14, legend_title_text='')
    st.plotly_chart(fig13, use_container_width=True)

with col15:
    fig14 = px.box(
        df_box1, x='incumbente', y='receita', color='sexo',
        color_discrete_map={'MASCULINO': COR_MASCULINO, 'FEMININO': COR_FEMININO},
        title='Receita por Incumbência e Sexo',
        labels={'incumbente': '', 'receita': 'Receita (R$)', 'sexo': 'Sexo'},
        log_y=True,
        points=False
    )
    fig14.update_layout(height=360, plot_bgcolor='white', paper_bgcolor='white',
                        title_font_size=14, legend_title_text='')
    st.plotly_chart(fig14, use_container_width=True)

# ─────────────────────────────────────────────
# RODAPÉ
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<center><small>📊 Dashboard Eleitoral 2016 · Desenvolvido por <b>Paulo Andre</b> · "
    "Analista de Dados | Ciência da Computação · "
    "Fonte: TSE – Candidaturas a Vereador em Municípios com +50.000 eleitores</small></center>",
    unsafe_allow_html=True
)
