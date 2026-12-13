# Simulatore Tempi di Vendita Immobiliare

Applicazione Streamlit per simulare in modo indicativo l'impatto del prezzo richiesto sui tempi di vendita.

## Avvio in locale

Richiede Python 3.10 o superiore.

```bash
python -m venv .venv
```

Attivazione ambiente:

- Windows PowerShell: `.venv\\Scripts\\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Installazione e avvio:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Pubblicazione su Streamlit Community Cloud

1. Crea un repository GitHub e carica tutti i file di questa cartella.
2. Accedi a https://share.streamlit.io/ con GitHub.
3. Seleziona **Create app**.
4. Scegli repository, branch e file principale `app.py`.
5. Premi **Deploy**.

Non sono necessarie chiavi API o variabili segrete per questa versione.

## Struttura

```text
simulatore-immobiliare/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── .streamlit/
    └── config.toml
```

## Nota sul modello

Le stime sono prodotte da una formula euristica dimostrativa, non da un modello statistico addestrato su transazioni reali. Prima di usare i risultati in valutazioni professionali, calibrare e validare il modello su dati locali e comparabili.
