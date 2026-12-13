import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Simulatore Tempi di Vendita",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------
# Modello di stima
# ----------------------------
LIQUIDITA = {
    "Alta — grande città / zona centrale": 60,
    "Media — provincia / semicentro": 110,
    "Bassa — piccolo comune / periferia": 180,
}
CLASSI = {
    "A–B — alta efficienza": 0.85,
    "C–E — efficienza intermedia": 1.00,
    "F–G — da riqualificare": 1.25,
}
GIORNI_MASSIMI = 1095


def stima_giorni(prezzo: float, valore_mercato: float,
                 liquidita: str, classe: str) -> int:
    """Stima euristica dei giorni di permanenza sul mercato."""
    if valore_mercato <= 0:
        raise ValueError("Il valore di mercato deve essere maggiore di zero.")

    giorni_base = LIQUIDITA[liquidita]
    moltiplicatore_classe = CLASSI[classe]
    scostamento = (prezzo - valore_mercato) / valore_mercato

    if scostamento <= 0:
        fattore_prezzo = max(0.4, 1 + scostamento * 1.5)
    else:
        fattore_prezzo = np.exp(scostamento * 4.2)

    giorni = int(round(giorni_base * moltiplicatore_classe * fattore_prezzo))
    return min(max(giorni, 1), GIORNI_MASSIMI)


def euro(valore: float) -> str:
    return f"€ {valore:,.0f}".replace(",", ".")


# ----------------------------
# Interfaccia
# ----------------------------
st.title("🏠 Simulatore dei tempi di vendita immobiliare")
st.caption(
    "Strumento orientativo per analizzare come il prezzo richiesto "
    "può incidere sui tempi di permanenza sul mercato."
)

with st.sidebar:
    st.header("Dati dell'immobile")
    valore_mercato = st.number_input(
        "Valore di mercato stimato (€)",
        min_value=30_000,
        max_value=5_000_000,
        value=200_000,
        step=5_000,
    )
    prezzo_richiesto = st.number_input(
        "Prezzo richiesto (€)",
        min_value=30_000,
        max_value=5_000_000,
        value=230_000,
        step=5_000,
    )
    st.divider()
    st.header("Fattori di liquidità")
    liquidita = st.selectbox("Liquidità della zona", list(LIQUIDITA), index=1)
    classe = st.selectbox("Classe energetica", list(CLASSI), index=2)
    st.caption("Modifica i parametri per aggiornare immediatamente la simulazione.")

giorni = stima_giorni(prezzo_richiesto, valore_mercato, liquidita, classe)
mesi = giorni / 30.4375
scostamento = (prezzo_richiesto - valore_mercato) / valore_mercato * 100
giorni_a_mercato = stima_giorni(valore_mercato, valore_mercato, liquidita, classe)

st.subheader("Risultato della simulazione")
k1, k2, k3 = st.columns(3)
k1.metric(
    "Scostamento dal mercato",
    f"{scostamento:+.1f}%",
    delta=f"{euro(prezzo_richiesto - valore_mercato)} rispetto al valore stimato",
    delta_color="inverse",
)
k2.metric("Tempo stimato", f"{giorni:,} giorni".replace(",", "."))
k3.metric("Equivalente in mesi", f"{mesi:.1f} mesi")

if scostamento > 15:
    st.error(
        "**Prezzo sensibilmente sopra il mercato.** "
        "Nel modello questo scenario comporta un allungamento significativo "
        "dei tempi di permanenza dell'annuncio."
    )
elif scostamento > 5:
    st.warning(
        "**Prezzo sopra il valore di mercato.** "
        "Potrebbe essere necessario un margine di trattativa o una revisione "
        "del prezzo per favorire l'interesse degli acquirenti."
    )
elif scostamento < -5:
    st.info(
        "**Prezzo sensibilmente sotto il valore stimato.** "
        "Il modello indica tempi più brevi, ma è opportuno valutare "
        "attentamente il possibile ricavo a cui si rinuncia."
    )
else:
    st.success(
        "**Prezzo vicino al valore di mercato.** "
        "Secondo il modello, il prezzo è relativamente allineato alla stima inserita."
    )

st.caption(
    f"Come riferimento, al valore di mercato inserito il modello stima "
    f"circa {giorni_a_mercato} giorni ({giorni_a_mercato / 30.4375:.1f} mesi)."
)

st.divider()
st.subheader("Curva prezzo / tempo di vendita")

prezzi = np.linspace(valore_mercato * 0.90, valore_mercato * 1.35, 60)
tempi = [
    stima_giorni(float(p), valore_mercato, liquidita, classe) / 30.4375
    for p in prezzi
]
df = pd.DataFrame({
    "Prezzo richiesto (€)": prezzi,
    "Mesi stimati": tempi,
})

fig = px.line(
    df,
    x="Prezzo richiesto (€)",
    y="Mesi stimati",
    markers=True,
    labels={
        "Prezzo richiesto (€)": "Prezzo richiesto (€)",
        "Mesi stimati": "Mesi stimati sul mercato",
    },
)
fig.add_scatter(
    x=[prezzo_richiesto],
    y=[mesi],
    mode="markers+text",
    marker={"color": "#D62728", "size": 13},
    text=["Prezzo attuale"],
    textposition="top left",
    name="Prezzo attuale",
)
fig.add_scatter(
    x=[valore_mercato],
    y=[giorni_a_mercato / 30.4375],
    mode="markers+text",
    marker={"color": "#2CA02C", "size": 13},
    text=["Valore di mercato"],
    textposition="bottom right",
    name="Valore di mercato",
)
fig.update_layout(
    hovermode="x unified",
    margin={"l": 10, "r": 10, "t": 25, "b": 10},
    legend={"orientation": "h", "y": -0.2},
)
fig.update_xaxes(tickformat=",.0f")
st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Confronto tra strategie di prezzo")

strategie = [
    ("Prezzo competitivo", valore_mercato * 0.95),
    ("Valore di mercato", valore_mercato),
    ("Prezzo richiesto", float(prezzo_richiesto)),
    ("Prezzo ambizioso", valore_mercato * 1.10),
]
righe = []
for nome, prezzo in strategie:
    gg = stima_giorni(prezzo, valore_mercato, liquidita, classe)
    righe.append({
        "Strategia": nome,
        "Prezzo": euro(prezzo),
        "Scostamento": f"{(prezzo / valore_mercato - 1) * 100:+.1f}%",
        "Giorni stimati": gg,
        "Mesi stimati": round(gg / 30.4375, 1),
    })
st.dataframe(pd.DataFrame(righe), hide_index=True, use_container_width=True)

st.info(
    "**Nota metodologica:** le tempistiche sono generate da un modello "
    "matematico euristico basato sui parametri selezionati. Non costituiscono "
    "una previsione statistica validata né una garanzia di vendita. "
    "Per stime attendibili occorre calibrare il modello con dati storici "
    "di compravendite comparabili e informazioni locali aggiornate."
)

st.caption("Simulatore Tempi di Vendita Immobiliare · Versione 1.0")
