import streamlit as st                        # Importa la libreria principale Streamlit
import streamlit.components.v1 as components  # Importa il modulo speciale per incorporare elementi HTML esterni 
import pandas as pd                           # Importa la libreria standard per caricare e manipolare tabelle

st.set_page_config(page_title="Lean-CuREV Dashboard", page_icon="⚡", layout="wide") # Configurazione pagina e titoli

st.title("⚡ Lean-CuREV: Dashboard dei Risultati Sperimentali")  # Crea intestazione principale
st.markdown(   # Inserisce sottotitolo descrittivo formattato
    "Esplorazione interattiva del compromesso **efficienza / qualità** nella pulizia dei dataset di Code Review "
    "(campione di 500 commenti da `CuREV+` su GPU NVIDIA T4)."
)

st.divider()   # Linea orizzontale (separatore) 

# =============================================================
# 1. OCCHIATA AL QUADRO GLOBALE (Benchmark Macro 500 Commenti)
# =============================================================
st.subheader("📌 Benchmark Globale dell'Esperimento (500 Commenti)")
st.caption("Dati generali dell'esperimento di riferimento esposti a prima vista.")

# KPI Macro Fissi di panoramica visiva immediata 
kpi1, kpi2, kpi3, kpi4 = st.columns(4)  # Divisione riga in più colonne uguali per larghezza 
kpi1.metric("Campione Globale", "500 commenti", "Dataset CuREV+")  # Popola ogni colonna con una scheda numerica 
kpi2.metric("Tempo Filtro (Fasi 1-2)", "12.45 s - 21.98 s", "~0.03 s / commento", help="Screening istantaneo")
kpi3.metric("Preservati Originali", "71.2% (356)", "Stile umano intatto")
kpi4.metric("Riformulati (Qwen-3B)", "28.8% (144)", "1.98 s / commento")

# Grafici Macro Globale
c1, c2 = st.columns(2)  # Crea due colonne affiancate per i grafici
with c1:                # Ciò che rientra nella colonna di sinistra
    st.markdown("**Distribuzione Filtro a Imbuto**")
    df_imbuto = pd.DataFrame({   # Crea una piccola tabella dati temporanea per il grafico
        "Esito": ["Preservati Originali (71.2%)", "Selezionati per Riscrittura (28.8%)"],
        "Commenti": [356, 144]
    }).set_index("Esito")        # Dice a Pandas quale colonna usare per le etichette
    st.bar_chart(df_imbuto)      # Disegna automaticamente un istogramma a barre interattivo

with c2:                         # Ciò che rientra nella colonna di destra
    st.markdown("**Ripartizione per Pilastro Qualitativo**")
    df_pilastri = pd.DataFrame({ # Crea una piccola tabella dati temporanea per il grafico
        "Pilastro": ["Concisione (Prolissità)", "Chiarezza (Domande vaghe)", "Educatezza (Tossicità)"],
        "Commenti": [86, 58, 0]
    }).set_index("Pilastro")     # Dice a Pandas quale colonna usare per le etichette
    st.bar_chart(df_pilastri)    # Disegna automaticamente un istogramma a barre interattivo

st.divider()

# =======================================================
# 2. ANALISI DINAMICA AD UN SOTTOINSIEME (es. 50 Record)
# =======================================================
st.subheader("🎛️ Analisi Dinamica del Sottoinsieme")
st.caption("Sposta il cursore per includere da 1 a N record (es. 50 commenti): grafici e percentuali sottostanti si aggiorneranno in tempo reale!")

try:  # Inizia un blocco 
    df = pd.read_excel("risultati_confronto_lean_curev_v2.xlsx")  # Apre e legge il file Excel generato

    # Controlli di selezione sottoinsieme
    col_sel1, col_sel2 = st.columns(2)
    with col_sel1:
        opzioni = ["Tutti"] + sorted(df["esito_filtro"].dropna().unique().tolist())  # Estrae valori unici in tabella, rimuove quelli vuoti e li riordina alfabeticamente
        scelta = st.selectbox("Filtra per criterio:", opzioni)  # Crea menu a tendina che consente all'utente di filtrare la tabella.

    df_filtrato = df if scelta == "Tutti" else df[df["esito_filtro"] == scelta]  # Sezionamento mirato del dataset
    total_records = len(df_filtrato)

    with col_sel2:
        # Cursore dinamico per selezionare da 1 a N record (default: 50 o max disponibile)
        max_rec = max(1, total_records)
        val_default = min(50, max_rec)
        n_dinamico = st.slider("Numero di record da analizzare dinamicamente:", 1, max_rec, val_default)

    # Dataset estratto per il sottoinsieme selezionato
    df_sub = df_filtrato.head(n_dinamico)

    # --- METRICHE DINAMICHE DEL SOTTOINSIEME ---
    st.markdown(f"#### 📊 Metriche e Grafici Reattivi ({len(df_sub)} Record Selezionati)")

    m1, m2, m3, m4 = st.columns(4)
    n_prol = (df_sub["esito_filtro"] == "Prolissità").sum()
    n_vag = (df_sub["esito_filtro"].str.contains("chiaro|vaga", case=False, na=False)).sum()
    pct_p = (n_prol / len(df_sub) * 100) if len(df_sub) > 0 else 0
    pct_v = (n_vag / len(df_sub) * 100) if len(df_sub) > 0 else 0

    m1.metric("Record in Analisi", f"{len(df_sub)} / {len(df)}", f"Filtro: {scelta}")
    m2.metric("Prolissità nel Sottoinsieme", f"{n_prol} ({pct_p:.1f}%)")
    m3.metric("Chiarezza nel Sottoinsieme", f"{n_vag} ({pct_v:.1f}%)")
    m4.metric("Tossicità Media", f"{df_sub['score_tossicita'].mean():.4f}")

    # --- GRAFICI DINAMICI DEL SOTTOINSIEME ---
    g1, g2 = st.columns(2)
    with g1:
        st.markdown("**Distribuzione Esiti nel Sottoinsieme**")
        st.bar_chart(df_sub["esito_filtro"].value_counts())
    with g2:
        st.markdown("**Andamento Tossicità nei Record Selezionati**")
        st.line_chart(df_sub[["score_tossicita"]].reset_index(drop=True))

    st.markdown("---")

    # --- ISPETTORE SINGOLO RECORD NEL SOTTOINSIEME ---
    st.markdown("#### 🔍 Ispezione del Singolo Commento")
    idx_singolo = st.slider("Seleziona l'indice dell'esempio da visualizzare:", 0, max(0, len(df_sub) - 1), 0)

    if len(df_sub) > 0:
        riga = df_sub.iloc[idx_singolo]
        st.info(f"**Motivo selezione:** {riga['esito_filtro']} | **Score Tossicità:** {riga['score_tossicita']:.4f} | **Record {idx_singolo + 1} di {len(df_sub)}**")

        ca, cb, cc = st.columns(3)
        with ca:
            st.markdown("#### 🔴 Originale")
            st.warning(riga["comment"])
        with cb:
            st.markdown("#### 🔵 CuREV+ (70B)")
            st.info(riga["reformulated_comment"])
        with cc:
            st.markdown("#### 🟢 Lean-CuREV (Qwen-3B)")
            st.success(riga["lean_curev_comment"])

    with st.expander("📋 Tabella Dati del Sottoinsieme Selezionato"):
        st.dataframe(df_sub, use_container_width=True)

except FileNotFoundError:
    st.error("File `risultati_confronto_lean_curev_v2.xlsx` non trovato nella directory corrente.")

st.divider()

# ==================================
# 3. PRESENTAZIONE SLIDE VISIVE
# ==================================
st.subheader("📐 Presentazione del Progetto")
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
