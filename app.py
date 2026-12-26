import os
import streamlit as st
import pandas as pd
import plotly.express as px
from openai import OpenAI

# Configuração da página
st.set_page_config(page_title="Monitor Orçamental - Portugal", layout="wide")
st.title("📊 Rastreador da Execução Orçamental (Administração Pública)")
st.markdown("Análise comparativa da receita fiscal, elasticidade tributária e despesa pública com síntese macroeconómica gerada por IA.")

# Configurar cliente xAI (Grok)
client = OpenAI(
    api_key=os.getenv("XAI_API_KEY"),
    base_url="https://x.ai",
)

# Parâmetro macroeconómico de referência (crescimento nominal do PIB em %)
st.sidebar.header("⚙️ Parâmetros Macroeconómicos")
crescimento_pib_nominal = st.sidebar.slider("Crescimento Nominal do PIB (%)", min_value=-2.0, max_value=10.0, value=4.5, step=0.1)

@st.cache_data
def carregar_dados_orcamentais(pib_nom: float):
        dados = {
        "Rubrica": [
            "IRS", "IVA", "IRC", "ISP (Combustíveis)", 
            "Despesa com Pessoal", "Aquisição de Bens e Serviços", "Prestações Sociais"
        ],
        "Tipo": ["Receita", "Receita", "Receita", "Receita", "Despesa", "Despesa", "Despesa"],
        "Executado_Ano_Anterior": list((14200, 19800, 6900, 3150, 21100, 9100, 31800)),
        "Executado_Atual": list((15350, 21200, 7450, 3250, 22450, 9750, 33900)),
        "Meta_Orcamento_Estado": list((15100, 21000, 7500, 3300, 22600, 9800, 34000))
    }

    df = pd.DataFrame(dados)
    df["Variacao_Homologa_%"] = ((df["Executado_Atual"] - df["Executado_Ano_Anterior"]) / df["Executado_Ano_Anterior"]) * 100
    df["Desvio_Meta_M€"] = df["Executado_Atual"] - df["Meta_Orcamento_Estado"]
    
    # Cálculo de Elasticidade Fiscal (Variação % da Receita / Variação % do PIB Nominal)
    df["Elasticidade_PIB"] = df.apply(
        lambda row: round(row["Variacao_Homologa_%"] / pib_nom, 2) if row["Tipo"] == "Receita" and pib_nom != 0 else None,
        axis=1
    )
    return df

df = carregar_dados_orcamentais(crescimento_pib_nominal)

# Métricas de topo
col1, col2, col3 = st.columns(3)
receita_total = df[df["Tipo"] == "Receita"]["Executado_Atual"].sum()
despesa_total = df[df["Tipo"] == "Despesa"]["Executado_Atual"].sum()
saldo = receita_total - despesa_total

col1.metric("Receita Fiscal Acumulada", f"{receita_total:,.0f} M€", "+6.6% homólogo")
col2.metric("Despesa Primária Acumulada", f"{despesa_total:,.0f} M€", "+6.4% homólogo")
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

# Tabela detalhada com Elasticidade Fiscal
st.subheader("Detalhe por Rubrica e Elasticidade Fiscal")
st.dataframe(
    df.style.format({
        "Variacao_Homologa_%": "{:.2f}%",
        "Desvio_Meta_M€": "{:+.0f} M€",
        "Elasticidade_PIB": "{:.2f}"
    }, na_rep="-"),
    use_container_width=True
)

# Análise Económica com Grok e Botão de Exportação
st.divider()
st.subheader("🤖 Nota de Conjuntura Orçamental (Grok AI)")

if st.button("Gerar Análise Macroeconómica"):
    if not os.getenv("XAI_API_KEY"):
        st.warning("Configura a variável de ambiente XAI_API_KEY para gerar a análise automática.")
    else:
        with st.spinner("A calcular elasticidades e a redigir nota de conjuntura..."):
            prompt = f"""
            Atua como um economista especializado em finanças públicas portuguesas. 
            Considerando um crescimento nominal do PIB de {crescimento_pib_nominal}%, analisa a seguinte tabela 
            de execução orçamental (valores em milhões de euros) e redige uma nota executiva de 3 parágrafos sobre:
            1. A elasticidade da receita fiscal (IRS, IVA, IRC) face ao crescimento económico.
            2. A pressão do lado da despesa pública e desvios face à meta.
            3. Os principais riscos para o saldo orçamental no final do ano.

            Dados:
            {df.to_string(index=False)}
            """
            response = client.chat.completions.create(
                model="grok-3-beta",
                messages=[{"role": "user", "content": prompt}]
            )
            relatorio_texto = response.choices[0].message.content
            st.write(relatorio_texto)
            
            # Botão para descarregar o relatório em formato Markdown/Texto
            st.download_button(
                label="📥 Descarregar Nota de Conjuntura (.md)",
                data=relatorio_texto,
                file_name="nota_conjuntura_orcamental.md",
                mime="text/markdown"
            )
