import os
import streamlit as st
import pandas as pd
import plotly.express as px
from openai import OpenAI

# Configuração da página
st.set_page_config(page_title="Monitor Orçamental - Portugal", layout="wide")
st.title("📊 Rastreador da Execução Orçamental (Administração Pública)")
st.markdown("Análise comparativa da receita fiscal e despesa pública (fonte: estrutura DGO) com síntese macroeconómica gerada por IA.")

# Configurar cliente xAI (Grok)
client = OpenAI(
    api_key=os.getenv("XAI_API_KEY"),
    base_url="https://x.ai",
)

# Dados simulados baseados nas rubricas mensais da DGO (em milhões de euros)
@st.cache_data
def carregar_dados_orcamentais():
    dados = {
        "Rubrica": ["IRS", "IVA", "IRC", "ISP (Combustíveis)", "Despesa com Pessoal", "Aquisição de Bens e Serviços", "Prestação Sociais"],
        "Tipo": ["Receita", "Receita", "Receita", "Receita", "Despesa", "Despesa", "Despesa"],
        "Executado_Ano_Anterior":,
        "Executado_Atual":,
        "Meta_Orcamento_Estado": [15100, 21000, 7500, 3300, 22600, 9800, 34000]
    }
    df = pd.DataFrame(dados)
    df["Variacao_Homologa_%"] = ((df["Executado_Atual"] - df["Executado_Ano_Anterior"]) / df["Executado_Ano_Anterior"]) * 100
    df["Desvio_Meta_M€"] = df["Executado_Atual"] - df["Meta_Orcamento_Estado"]
    return df

df = carregar_dados_orcamentais()

# Métricas de topo
col1, col2, col3 = st.columns(3)
receita_total = df[df["Tipo"] == "Receita"]["Executado_Atual"].sum()
despesa_total = df[df["Tipo"] == "Despesa"]["Executado_Atual"].sum()
saldo = receita_total - despesa_total

col1.metric("Receita Fiscal Acumulada", f"{receita_total:,.0f} M€", "+6.6% homólogo")
col2.metric("Despesa Primária Acumulada", f"{despesa_total:,.0f} M€", "+6.3% homólogo")
col3.metric("Saldo das Rubricas Selecionadas", f"{saldo:,.0f} M€", delta_color="normal")

# Gráfico Comparativo
st.subheader("Execução Atual vs. Meta do Orçamento do Estado (M€)")
fig = px.bar(
    df,
    x="Rubrica",
    y=["Executado_Ano_Anterior", "Executado_Atual", "Meta_Orcamento_Estado"],
    barmode="group",
    labels={"value": "Milhões de Euros (M€)", "variable": "Indicador"},
    color_discrete_sequence=["#94a3b8", "#2563eb", "#10b981"]
)
st.plotly_chart(fig, use_container_width=True)

# Tabela detalhada
st.subheader("Detalhe por Rubrica Orçamental")
st.dataframe(df.style.format({"Variacao_Homologa_%": "{:.2f}%", "Desvio_Meta_M€": "{:+.0f} M€"}), use_container_width=True)

# Análise Económica com Grok
st.divider()
st.subheader("🤖 Nota de Conjuntura Orçamental (Grok AI)")

if st.button("Gerar Análise Macroeconómica"):
    if not os.getenv("XAI_API_KEY"):
        st.warning("Configura a variável de ambiente XAI_API_KEY para gerar a análise automática.")
    else:
        with st.spinner("A analisar desvios orçamentais e impacto macroeconómico..."):
            prompt = f"""
            Atua como um economista especializado em finanças públicas portuguesas. 
            Analisa a seguinte tabela de execução orçamental (valores em milhões de euros) e redige 
            uma nota executiva de 3 parágrafos sobre:
            1. O comportamento da receita fiscal (especialmente IVA e IRS face ao ciclo económico).
            2. A pressão do lado da despesa pública.
            3. Os principais riscos para o cumprimento da meta do saldo orçamental.

            Dados:
            {df.to_string(index=False)}
            """
            response = client.chat.completions.create(
                model="grok-3-beta",
                messages=[{"role": "user", "content": prompt}]
            )
            st.write(response.choices[0].message.content)
