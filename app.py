import streamlit as st
import pandas as pd
import plotly.express as px

# 1. CONFIGURAÇÃO E ESTILO (Respeitando as cores do arquivo)
st.set_page_config(page_title="Dashboard Geral Mensal e Anual", layout="wide")

# CSS para forçar o zebrado (cinza e branco) e as cores das métricas
st.markdown("""
    <style>
    .stDataFrame div[data-testid="stTable"] tr:nth-child(even) { background-color: #F2F2F2; }
    .stMetric { border-left: 5px solid #007d90; background-color: white; padding: 10px; box-shadow: 2px 2px 5px #ddd; }
    </style>
    """, unsafe_allow_html=True)

COR_AZUL_STONE = '#007d90'
COR_VERDE_STONE = '#79ae2b'

@st.cache_data
def carregar_dados():
    # Carregamento rigoroso conforme a planilha original
    caminho = 'Baserelatoriofaturamentomensaleanual (3).xlsm'
    df = pd.read_excel(caminho, sheet_name='BASE', skiprows=2)
    df.columns = [str(c).strip() for c in df.columns]
    
    # Cálculos de Inteligência de Margem
    df['DATA_EMISSAO_NF'] = pd.to_datetime(df['DATA_EMISSAO_NF'])
    df['Mês/Ano'] = df['DATA_EMISSAO_NF'].dt.strftime('%m/%Y')
    df['MARGEM_BRUTA'] = df['FATURAMENTO'] - df['CUSTO_PRODUTO']
    df['%_MARGEM'] = (df['MARGEM_BRUTA'] / df['FATURAMENTO']).fillna(0)
    return df

try:
    df = carregar_dados()

    # --- FILTROS LATERAIS (Permitem a visão GERAL ou por DIVISÃO) ---
    st.sidebar.title("Filtros de Análise")
    divisoes = st.sidebar.multiselect("Divisões", options=df['DIVISAO'].unique(), default=df['DIVISAO'].unique())
    df_f = df.query("DIVISAO == @divisoes")

    st.title("📊 Relatório Geral Mensal e Anual")
    st.subheader("Análise de Margem e Performance Comercial")

    # 2. SUMÁRIO EXECUTIVO (MENSAL E ANUAL)
    m1, m2, m3 = st.columns(3)
    m1.metric("Faturamento Total", f"R$ {df_f['FATURAMENTO'].sum():,.2f}")
    m2.metric("Margem Bruta Acumulada", f"R$ {df_f['MARGEM_BRUTA'].sum():,.2f}")
    m3.metric("% Margem Média", f"{ (df_f['MARGEM_BRUTA'].sum() / df_f['FATURAMENTO'].sum() if df_f['FATURAMENTO'].sum() != 0 else 0):.1%}")

    st.markdown("---")

    # 3. AS 10 ANÁLISES TÉCNICAS (Organizadas em Abas Modernas)
    # Aqui respeitamos o modelo: MARGEM / ANALITIC CLIENT / ANALITIC PRODUT / SINTHETIC / ORIGEM / EXPORT / TOP
    tab_margem, tab_client, tab_prod, tab_origem, tab_top = st.tabs([
        "📉 Margem (Mensal/Anual)", "👥 Análise de Clientes", "📦 Análise de Produtos", "🌎 Origem e Export", "🏆 Top Rankings"
    ])

    with tab_margem:
        st.markdown("### 📈 Análise Geral de Margem (Mensal)")
        # Gráfico seguindo o azul oficial
        margem_mensal = df_f.groupby('Mês/Ano').agg({'FATURAMENTO':'sum', 'MARGEM_BRUTA':'sum'}).reset_index()
        fig_margem = px.bar(margem_mensal, x='Mês/Ano', y='FATURAMENTO', color_discrete_sequence=[COR_AZUL_STONE])
        st.plotly_chart(fig_margem, use_container_width=True)
        
        st.markdown("#### Tabela Sintética de Margem (Visual Zebrado)")
        st.dataframe(margem_mensal.style.format({'FATURAMENTO': 'R$ {:,.2f}', 'MARGEM_BRUTA': 'R$ {:,.2f}'}), use_container_width=True)

    with tab_client:
        st.markdown("### 👤 Analytic & Synthetic Client")
        # Agrupamento para Analytic Client
        an_client = df_f.groupby(['CLIENTE', 'DIVISAO']).agg({'FATURAMENTO':'sum', 'MARGEM_BRUTA':'sum', '%_MARGEM':'mean'}).reset_index()
        st.dataframe(an_client.sort_values('FATURAMENTO', ascending=False), use_container_width=True)

    with tab_prod:
        st.markdown("### 📦 Analytic & Synthetic Product")
        an_prod = df_f.groupby(['MATERIAL', 'DIVISAO']).agg({'FATURAMENTO':'sum', 'MARGEM_BRUTA':'sum', '%_MARGEM':'mean'}).reset_index()
        st.dataframe(an_prod.sort_values('FATURAMENTO', ascending=False), use_container_width=True)

    with tab_origem:
        st.markdown("### 🌍 Análise de Origem e Exportação")
        c_origem, c_export = st.columns(2)
        with c_origem:
            st.write("Distribuição por Operação (Origem)")
            origem_data = df_f.groupby('OPERACAO')['FATURAMENTO'].sum().reset_index()
            st.plotly_chart(px.pie(origem_data, values='FATURAMENTO', names='OPERACAO', hole=.3, color_discrete_sequence=[COR_AZUL_STONE, COR_VERDE_STONE]), use_container_width=True)
        with c_export:
            st.write("Análise de Exportação")
            # Filtrando pela coluna EX conforme o arquivo original
            export_data = df_f[df_f['EX'] == 'Sim'] if 'EX' in df_f.columns else df_f
            st.dataframe(export_data[['DATA_EMISSAO_NF', 'CLIENTE', 'FATURAMENTO']], use_container_width=True)

    with tab_top:
        st.markdown("### 🏆 Top 10 Performance")
        top_c = df_f.groupby('CLIENTE')['FATURAMENTO'].sum().nlargest(10).reset_index()
        fig_top_c = px.bar(top_c, x='FATURAMENTO', y='CLIENTE', orientation='h', title="Top 10 Clientes", color_discrete_sequence=[COR_VERDE_STONE])
        st.plotly_chart(fig_top_c, use_container_width=True)

except Exception as e:
    st.error(f"Erro ao carregar os dados respeitando o modelo: {e}")