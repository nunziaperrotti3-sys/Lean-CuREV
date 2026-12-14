import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

st.set_page_config(page_title="Lean-CuREV Dashboard", page_icon="⚡", layout="wide")

st.title("⚡ Lean-CuREV: Dashboard dei Risultati Sperimentali")
st.markdown(
    "Esplorazione interattiva del compromesso **efficienza / qualità** nella pulizia dei dataset di Code Review "
    "(campione di commenti da `CuREV+` su GPU NVIDIA T4)."
)

st.divider()

# Caricamento Dataset Excel
try:
    df = pd.read_excel("risultati_confronto_lean_curev_v2.xlsx")
except FileNotFoundError:
    st.error("File `risultati_confronto_lean_curev_v2.xlsx` non trovato nella directory corrente.")
    st.stop()

# --- CONTROLLI INTERATTIVI DINAMICI ---
st.subheader("🎛️ Filtri e Selezione Dinamica")
col_sel1, col_sel2 = st.columns(2)

with col_sel1:
    opzioni = ["Tutti"] + sorted(df["esito_filtro"].dropna().unique().tolist())
    scelta = st.selectbox("Filtra per criterio di intervento:", opzioni)

df_filtrato = df if scelta == "Tutti" else df[df["esito_filtro"] == scelta]

with col_sel2:
    n_commenti = len(df_filtrato)
    max_val = max(1, n_commenti)
    # Cursore da 1 a N: determina quanti commenti includere nel ricalcolo dinamico
    num_selezionati = st.slider("Seleziona quanti commenti includere nell'analisi dinamica (da 1 a N):", 1, max_val, max_val)

# Dataset dinamico attivo (sub-set selezionato dal cursore)
df_dinamico = df_filtrato.head(num_selezionati)

st.divider()

# 1. KPI DINAMICI (Ricalcolati all'istante ogni volta che muovi lo slider!)
col1, col2, col3, col4 = st.columns(4)

tot = len(df_dinamico)
n_prolissi = (df_dinamico["esito_filtro"] == "Prolissità").sum()
n_vaghi = (df_dinamico["esito_filtro"].str.contains("chiaro|vaga", case=False, na=False)).sum()
pct_prolissi = (n_prolissi / tot * 100) if tot > 0 else 0
pct_vaghi = (n_vaghi / tot * 100) if tot > 0 else 0

col1.metric("Commenti in Analisi", f"{tot} / {len(df)}", f"Filtro: {scelta}")
col2.metric("Prolissità (Concisione)", f"{n_prolissi} ({pct_prolissi:.1f}%)", "Richiedono taglio")
col3.metric("Poco Chiari (Chiarezza)", f"{n_vaghi} ({pct_vaghi:.1f}%)", "Richiedono contesto")
col4.metric("Tossicità Media", f"{df_dinamico['score_tossicita'].mean():.4f}", "unitary/toxic-bert")

st.divider()

# 2. GRAFICI DINAMICI (Cambiano forma e valori in tempo reale con lo slider!)
c_left, c_right = st.columns(2)

with c_left:
    st.subheader("📊 Distribuzione Esiti nel Campione Selezionato")
    conteggio_esiti = df_dinamico["esito_filtro"].value_counts().to_frame("Conteggio")
    st.bar_chart(conteggio_esiti)

with c_right:
    st.subheader("📈 Score di Tossicità per Commento Selezionato")
    df_tossicita = df_dinamico[["score_tossicita"]].reset_index(drop=True)
    st.line_chart(df_tossicita)

st.divider()

# 3. ISPETTORE PRIMA VS DOPO DEL SINGOLO COMMENTO
st.subheader("🔍 Ispezione Dettagliata del Singolo Commento")
idx_singolo = st.slider("Scegli l'indice del singolo commento da leggere:", 0, max(0, tot - 1), 0)

if tot > 0:
    riga = df_dinamico.iloc[idx_singolo]

    st.info(f"**Motivo selezione (Fase 2):** {riga['esito_filtro']}  |  **Score Tossicità:** {riga['score_tossicita']:.4f}")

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

with st.expander("📋 Visualizza l'intera tabella comparativa selezionata"):
    st.dataframe(df_dinamico, use_container_width=True)

st.markdown("---")

# 4. Presentazione Slide adatta all'altezza 480px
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
