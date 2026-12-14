import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

st.set_page_config(page_title="Lean-CuREV Dashboard", page_icon="⚡", layout="wide")

st.title("⚡ Lean-CuREV: Dashboard dei Risultati Sperimentali")
st.markdown(
    "Esplorazione interattiva del compromesso **efficienza / qualità** nella pulizia dei dataset di Code Review "
    "(campione di 500 commenti da `CuREV+` su GPU NVIDIA T4)."
)

st.divider()

# ==========================================
# 1. QUADRO INFORMATIVO FISSO (Benchmark 500 Commenti)
# ==========================================
st.subheader("📌 Quadro Sintetico dell'Esperimento (Benchmark Globale)")

# KPI Macro Fissi (dati della Relazione e delle Slide)
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Campione Analizzato", "500 commenti", "Dataset CuREV+")
kpi2.metric("Tempo Filtro (Fasi 1-2)", "12.45 s", "Screening istantaneo")
kpi3.metric("Preservati Originali", "71.2% (356)", "Stile umano intatto")
kpi4.metric("Riformulati (Qwen-3B)", "28.8% (144)", "1.98 s / commento")

# Grafici Macro Fissi dell'Esperimento
with st.expander("📊 Mostra Grafici Distribuzione Globale (500 commenti)", expanded=True):
    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown("**Distribuzione Filtro a Imbuto**")
        df_imbuto = pd.DataFrame({
            "Esito": ["Preservati Originali (71.2%)", "Selezionati per Riscrittura (28.8%)"],
            "Commenti": [356, 144]
        }).set_index("Esito")
        st.bar_chart(df_imbuto)
    with c_right:
        st.markdown("**Ripartizione per Pilastro Qualitativo**")
        df_pilastri = pd.DataFrame({
            "Pilastro": ["Concisione (Prolissità)", "Chiarezza (Domande vaghe)", "Educatezza (Tossicità)"],
            "Commenti": [86, 58, 0]
        }).set_index("Pilastro")
        st.bar_chart(df_pilastri)

st.divider()

# ==========================================
# 2. ISPETTORE INTERATTIVO DINAMICO (Esempi dal File Excel)
# ==========================================
st.subheader("🔍 Ispettore Interattivo & Confronto Qualitativo")
st.caption("Filtra ed esamina nel dettaglio gli esempi reali dal file Excel (`risultati_confronto_lean_curev_v2.xlsx`).")

try:
    df = pd.read_excel("risultati_confronto_lean_curev_v2.xlsx")

    col_sel1, col_sel2 = st.columns(2)
    with col_sel1:
        opzioni = ["Tutti"] + sorted(df["esito_filtro"].dropna().unique().tolist())
        scelta = st.selectbox("Filtra per criterio di intervento:", opzioni)

    df_filtrato = df if scelta == "Tutti" else df[df["esito_filtro"] == scelta]

    with col_sel2:
        n_elem = len(df_filtrato)
        indice = st.slider("Seleziona l'esempio da ispezionare:", 0, max(0, n_elem - 1), 0)

    if n_elem > 0:
        riga = df_filtrato.iloc[indice]

        st.info(f"**Motivo selezione (Fase 2):** {riga['esito_filtro']}  |  **Score Tossicità:** {riga['score_tossicita']:.4f}  |  **Esempio {indice + 1} di {n_elem}**")

        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.markdown("#### 🔴 Originale")
            st.warning(riga["comment"])
        with col_b:
            st.markdown("#### 🔵 Riferimento CuREV+ (70B)")
            st.info(riga["reformulated_comment"])
        with col_c:
            st.markdown("#### 🟢 Lean-CuREV (Qwen-3B)")
            st.success(riga["lean_curev_comment"])

    with st.expander("📋 Tabella Comparativa Completa dei Dati Excel"):
        st.dataframe(df_filtrato, use_container_width=True)

except FileNotFoundError:
    st.error("File `risultati_confronto_lean_curev_v2.xlsx` non trovato nella directory corrente.")

st.divider()

# ==========================================
# 3. PRESENTAZIONE SLIDE INCORPORATA
# ==========================================
st.subheader("📐 Presentazione di Progetto")
codice_iframe = """
<iframe
    src="https://docs.google.com/presentation/d/e/2PACX-1vTWk7uKlxE_ilLi47badl6I366K27TemsTZE2qPXHHn1X1UcgKZYbcSbKRsgQhIN9QPe0AEormF9vpR/pubembed?start=false&loop=false&delayms=3000"
    frameborder="0"
    width="100%"
    height="440"
    allowfullscreen="true">
</iframe>
"""

components.html(codice_iframe, height=480)
