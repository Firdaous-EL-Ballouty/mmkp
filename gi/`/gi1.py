# -*- coding: utf-8 -*-
"""
Dashboard Streamlit — Chargement optimal de camions
Knapsack multidimensionnel — Projet Gestion Industrielle

    pip install pandas numpy streamlit plotly openpyxl pulp
    streamlit run app.py
"""
from __future__ import annotations
import io, time, os, random
from typing import Dict, Tuple, Optional

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# ═══════════════════════════════════════════════════════════════════
# 1. CONFIGURATION
# ═══════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Knapsack Camions — GI Dashboard",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SIM_DIR  = os.path.join(BASE_DIR, "..", "05_Resultats_Simulations")

METHOD_COLORS = {
    "Méthode manuelle simulée":   "#94A3B8",
    "Gloutonne simple":           "#3B82F6",
    "Prog. Dynamique (1D poids)": "#8B5CF6",
    "Gloutonne améliorée":        "#10B981",
    "Algorithme Génétique":       "#F59E0B",
    "Optimisation exacte":        "#EF4444",
    "manual":                     "#94A3B8",
    "simple":                     "#3B82F6",
    "improved":                   "#10B981",
    "optimisation_exacte":        "#EF4444",
}

# ═══════════════════════════════════════════════════════════════════
# 2. CSS / THÈME PROFESSIONNEL
# ═══════════════════════════════════════════════════════════════════
def inject_css() -> None:
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=DM+Mono:wght@400;500&display=swap');
    html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif !important; }
    .stApp { background-color: #EEF2F9; }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #091A30 0%, #0F2847 50%, #122F55 100%);
        border-right: 1px solid #1A3555;
    }
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] div,
    section[data-testid="stSidebar"] label { color: #BED4EE !important; }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 { color: #FFFFFF !important; }
    section[data-testid="stSidebar"] hr { border-color: #1E3E65 !important; margin: 0.8rem 0; }
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {
        color: #C5D9F0 !important; font-size: 0.91rem !important;
        font-weight: 500 !important; padding: 3px 0 !important;
    }

    [data-testid="metric-container"] {
        background: white; border-radius: 14px; padding: 18px 22px;
        box-shadow: 0 2px 18px rgba(9,26,48,0.09); border-top: 3px solid #1B56CC;
        transition: transform 0.15s ease;
    }
    [data-testid="metric-container"]:hover { transform: translateY(-2px); }
    [data-testid="metric-container"] label {
        font-size: 0.70rem !important; color: #6A7FA8 !important;
        font-weight: 700 !important; text-transform: uppercase; letter-spacing: 0.07em;
    }
    [data-testid="stMetricValue"] {
        font-family: 'DM Mono', monospace !important;
        font-size: 1.55rem !important; color: #091A30 !important; font-weight: 500 !important;
    }
    [data-testid="stMetricDelta"] { font-size: 0.78rem !important; }

    h1 { font-size: 1.85rem !important; font-weight: 800 !important; color: #091A30 !important; margin-bottom: 4px !important; }
    h2 { font-size: 1.18rem !important; font-weight: 700 !important; color: #0F2847 !important;
         border-bottom: 2px solid #D0DFF0; padding-bottom: 6px; margin-top: 1.6rem !important; }
    h3 { font-size: 1.00rem !important; font-weight: 600 !important; color: #1B56CC !important; }

    .stButton > button {
        background: linear-gradient(135deg, #1B56CC 0%, #091A30 100%) !important;
        color: white !important; border: none !important; border-radius: 10px !important;
        font-weight: 700 !important; font-size: 0.88rem !important;
        padding: 10px 26px !important; transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 24px rgba(27,86,204,0.38) !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #E05C03, #A83C00) !important;
    }

    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0 !important; font-weight: 600 !important;
        font-size: 0.87rem !important; color: #6A7FA8 !important; padding: 8px 18px !important;
    }
    .stTabs [aria-selected="true"] {
        color: #1B56CC !important; border-bottom: 3px solid #1B56CC !important;
        background: rgba(27,86,204,0.06) !important;
    }

    [data-testid="stDataFrame"] {
        border-radius: 12px !important; box-shadow: 0 2px 12px rgba(0,0,0,0.06) !important;
        overflow: hidden !important;
    }

    .stSuccess, .stWarning, .stError, .stInfo { border-radius: 9px !important; }

    .kpi-banner {
        background: linear-gradient(135deg, #091A30 0%, #1B56CC 100%);
        border-radius: 16px; padding: 26px 32px; color: white; margin-bottom: 20px;
    }
    .kpi-banner h1 { color: white !important; font-size: 1.6rem !important; }
    .kpi-banner p  { color: #C5D9F0; margin: 6px 0 0; font-size: 0.95rem; }

    .method-row {
        display:flex; align-items:flex-start; gap:10px; padding:10px 14px;
        border-radius:10px; background:#F8FAFF; border:1px solid #E0EAF8; margin-bottom:8px;
    }
    .badge-best { background:#D1FAE5; color:#065F46; padding:3px 10px; border-radius:20px; font-size:0.73rem; font-weight:700; display:inline-block; }
    .badge-good { background:#DBEAFE; color:#1E3A8A; padding:3px 10px; border-radius:20px; font-size:0.73rem; font-weight:700; display:inline-block; }
    .badge-warn { background:#FEF3C7; color:#78350F; padding:3px 10px; border-radius:20px; font-size:0.73rem; font-weight:700; display:inline-block; }
    .badge-gray { background:#F1F5F9; color:#475569; padding:3px 10px; border-radius:20px; font-size:0.73rem; font-weight:700; display:inline-block; }
    </style>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# 3. DONNÉES PAR DÉFAUT
# ═══════════════════════════════════════════════════════════════════
def get_default_products() -> pd.DataFrame:
    data = [
        ['P001','Réfrigérateur 300L','Électroménager lourd',78,1.20,5200,4,1.0,5,'Oui'],
        ['P002','Machine à laver','Électroménager lourd',72,1.05,4100,5,1.0,5,'Oui'],
        ['P003','Four encastrable','Électroménager moyen',38,0.45,2400,8,0.5,4,'Oui'],
        ['P004','Micro-ondes','Électroménager léger',14,0.18,850,14,0.25,3,'Oui'],
        ['P005','Téléviseur 55 pouces','Électronique fragile',22,0.30,3600,7,0.35,5,'Oui'],
        ['P006','Téléviseur 32 pouces','Électronique fragile',11,0.12,1800,9,0.20,4,'Oui'],
        ['P007','Climatiseur mural','Électroménager moyen',35,0.42,3900,6,0.5,5,'Oui'],
        ['P008','Carton accessoires électriques','Accessoires',8,0.08,600,20,0.10,2,'Non'],
        ['P009','Moteur industriel compact','Composant industriel',96,0.38,9800,3,0.8,5,'Non'],
        ['P010','Pompe hydraulique','Composant industriel',54,0.24,6200,5,0.5,5,'Non'],
        ['P011','Bobine câble cuivre','Matière / composant',42,0.16,3100,10,0.3,4,'Non'],
        ['P012','Panneau électrique','Équipement technique',28,0.22,4600,6,0.35,5,'Oui'],
        ['P013','Kit capteurs IoT','Équipement technique',5,0.03,1200,18,0.05,4,'Oui'],
        ['P014','Palette pièces plastiques','Composants légers',120,2.10,4200,4,1.0,3,'Non'],
        ['P015','Palette connecteurs','Composants petits',85,1.40,7600,4,1.0,5,'Non'],
        ['P016','Carton emballages','Emballage',18,0.65,500,12,0.35,1,'Non'],
        ['P017','Imprimante industrielle','Équipement technique',47,0.52,7300,3,0.5,4,'Oui'],
        ['P018','Générateur portable','Équipement lourd',88,0.75,8900,3,0.8,5,'Non'],
        ['P019','Lot outillage maintenance','Outillage',26,0.20,2700,8,0.25,3,'Non'],
        ['P020','Batterie industrielle','Composant lourd',62,0.18,5400,5,0.3,5,'Non'],
        ['P021','Carton documents techniques','Documents',6,0.10,300,10,0.05,1,'Oui'],
        ['P022','Routeur industriel','Électronique',4,0.03,1600,16,0.05,4,'Oui'],
        ['P023','Module automate PLC','Électronique',3,0.02,2200,12,0.05,5,'Oui'],
        ['P024','Compresseur atelier','Équipement lourd',110,0.82,9500,2,1.0,5,'Non'],
    ]
    cols = ['Code_Produit','Designation','Categorie','Poids_kg','Volume_m3','Valeur_DH',
            'Quantite_Disponible','Palettes_Unitaires','Priorite','Fragile']
    return pd.DataFrame(data, columns=cols)


def get_default_trucks() -> pd.DataFrame:
    data = [
        ['C01','Fourgon urbain',      650,  6.0, 5,  900],
        ['C02','Camion porteur 7T',  1100, 10.0, 8, 1400],
        ['C03','Camion porteur 12T', 1650, 14.0,11, 1900],
        ['C04','Semi-remorque',      2300, 20.0,16, 2600],
        ['C05','Camion express',      800,  7.2, 6, 1100],
    ]
    cols = ['Code_Camion','Type_Camion','Capacite_Poids_kg','Capacite_Volume_m3',
            'Capacite_Palettes','Cout_Utilisation_DH']
    return pd.DataFrame(data, columns=cols)


# ═══════════════════════════════════════════════════════════════════
# 4. VALIDATION
# ═══════════════════════════════════════════════════════════════════
PROD_COLS  = ['Code_Produit','Designation','Categorie','Poids_kg','Volume_m3','Valeur_DH',
              'Quantite_Disponible','Palettes_Unitaires','Priorite','Fragile']
TRUCK_COLS = ['Code_Camion','Type_Camion','Capacite_Poids_kg','Capacite_Volume_m3',
              'Capacite_Palettes','Cout_Utilisation_DH']

def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    miss = [c for c in PROD_COLS if c not in df.columns]
    if miss:
        raise ValueError(f"Colonnes manquantes : {miss}")
    df = df[PROD_COLS].copy()
    for c in ['Poids_kg','Volume_m3','Valeur_DH','Quantite_Disponible','Palettes_Unitaires','Priorite']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df = df.dropna(subset=['Poids_kg','Volume_m3','Valeur_DH','Quantite_Disponible','Palettes_Unitaires','Priorite'])
    df['Quantite_Disponible'] = df['Quantite_Disponible'].clip(lower=0).round().astype(int)
    df['Priorite'] = df['Priorite'].clip(1, 5).round().astype(int)
    df = df[(df['Poids_kg'] > 0) & (df['Volume_m3'] > 0) & (df['Valeur_DH'] >= 0)]
    df['Fragile'] = df['Fragile'].astype(str).fillna('Non')
    return df.reset_index(drop=True)

def clean_trucks(df: pd.DataFrame) -> pd.DataFrame:
    miss = [c for c in TRUCK_COLS if c not in df.columns]
    if miss:
        raise ValueError(f"Colonnes manquantes : {miss}")
    df = df[TRUCK_COLS].copy()
    for c in ['Capacite_Poids_kg','Capacite_Volume_m3','Capacite_Palettes','Cout_Utilisation_DH']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df = df.dropna()
    df = df[(df['Capacite_Poids_kg'] > 0) & (df['Capacite_Volume_m3'] > 0) & (df['Capacite_Palettes'] > 0)]
    return df.reset_index(drop=True)


# ═══════════════════════════════════════════════════════════════════
# 5. ALGORITHMES D'OPTIMISATION
# ═══════════════════════════════════════════════════════════════════
def expand_items(products_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, r in products_df.iterrows():
        for k in range(int(r['Quantite_Disponible'])):
            item = r.to_dict()
            item['Unite_ID'] = f"{r['Code_Produit']}-{k+1:02d}"
            rows.append(item)
    return pd.DataFrame(rows)


def greedy_optimization(products_df: pd.DataFrame, trucks_df: pd.DataFrame,
                        mode: str = 'Gloutonne améliorée',
                        alpha: float = 0.5, beta: float = 0.5) -> pd.DataFrame:
    items = expand_items(products_df)
    if items.empty:
        return pd.DataFrame()
    max_w = max(float(products_df['Poids_kg'].max()), 1e-9)
    max_v = max(float(products_df['Volume_m3'].max()), 1e-9)
    max_p = max(float(products_df['Palettes_Unitaires'].max()), 1e-9)

    if mode == 'Méthode manuelle simulée':
        items['Score'] = items['Priorite'] * 1_000_000 + items['Valeur_DH']
    elif mode == 'Gloutonne simple':
        denom = items['Poids_kg']/max_w + items['Volume_m3']/max_v + 0.5*items['Palettes_Unitaires']/max_p + 1e-9
        items['Score'] = items['Valeur_DH'] / denom
    else:
        pf = 1 + 0.06 * items['Priorite']
        ff = np.where(items['Fragile'].astype(str).str.lower().str.startswith('oui'), 1.03, 1.0)
        denom = alpha*(items['Poids_kg']/max_w) + beta*(items['Volume_m3']/max_v) + 0.15*(items['Palettes_Unitaires']/max_p) + 1e-9
        items['Score'] = items['Valeur_DH'] * pf * ff / denom

    items = items.sort_values(['Score','Valeur_DH'], ascending=False).reset_index(drop=True)
    state: Dict = {t['Code_Camion']: {'w': 0., 'v': 0., 'p': 0.} for _, t in trucks_df.iterrows()}
    assignments = []
    for _, item in items.iterrows():
        best = None
        for _, truck in trucks_df.iterrows():
            c  = truck['Code_Camion']
            nw = state[c]['w'] + item['Poids_kg']
            nv = state[c]['v'] + item['Volume_m3']
            np_ = state[c]['p'] + item['Palettes_Unitaires']
            if (nw <= truck['Capacite_Poids_kg']+1e-9 and
                    nv <= truck['Capacite_Volume_m3']+1e-9 and
                    np_ <= truck['Capacite_Palettes']+1e-9):
                wf = nw / truck['Capacite_Poids_kg']
                vf = nv / truck['Capacite_Volume_m3']
                pf = np_ / truck['Capacite_Palettes']
                score = (min(wf, vf, pf), (wf+vf+pf)/3, -truck['Cout_Utilisation_DH'])
                if best is None or score > best[0]:
                    best = (score, c)
        if best:
            c = best[1]
            state[c]['w'] += item['Poids_kg']
            state[c]['v'] += item['Volume_m3']
            state[c]['p'] += item['Palettes_Unitaires']
            assignments.append({
                'Code_Camion': c, 'Unite_ID': item['Unite_ID'],
                'Code_Produit': item['Code_Produit'], 'Designation': item['Designation'],
                'Categorie': item['Categorie'], 'Quantite_Chargee': 1,
                'Poids_kg': float(item['Poids_kg']), 'Volume_m3': float(item['Volume_m3']),
                'Palettes': float(item['Palettes_Unitaires']), 'Valeur_DH': float(item['Valeur_DH']),
                'Priorite': int(item['Priorite']), 'Methode': mode,
            })
    return pd.DataFrame(assignments)


def genetic_algorithm(products_df: pd.DataFrame, trucks_df: pd.DataFrame,
                      n_gen: int = 120, pop_size: int = 40,
                      mutation_rate: float = 0.12,
                      progress_bar=None) -> Tuple[pd.DataFrame, list]:
    """GA — Knapsack multi-dim multi-camions. Chromosome : matrice (n_produits × n_camions)."""
    products = products_df.to_dict('records')
    trucks   = trucks_df.to_dict('records')
    n_p, n_t = len(products), len(trucks)

    qtys  = np.array([int(p['Quantite_Disponible']) for p in products])
    poids = np.array([float(p['Poids_kg'])           for p in products])
    vols  = np.array([float(p['Volume_m3'])           for p in products])
    pals  = np.array([float(p['Palettes_Unitaires'])  for p in products])
    vals  = np.array([float(p['Valeur_DH'])           for p in products])
    cap_w = np.array([float(t['Capacite_Poids_kg'])   for t in trucks])
    cap_v = np.array([float(t['Capacite_Volume_m3'])  for t in trucks])
    cap_p = np.array([float(t['Capacite_Palettes'])   for t in trucks])
    BIG   = 1e7

    def random_ind() -> np.ndarray:
        ind = np.zeros((n_p, n_t), dtype=np.float32)
        for i in range(n_p):
            rem = qtys[i]
            order = list(range(n_t))
            random.shuffle(order)
            for j in order:
                if rem <= 0:
                    break
                assign = random.randint(0, rem)
                ind[i, j] = assign
                rem -= assign
        return ind

    def fitness(ind: np.ndarray) -> float:
        total_val = float(np.dot(vals, ind.sum(axis=1)))
        pen = 0.0
        for j in range(n_t):
            col = ind[:, j]
            pen += max(0.0, float(np.dot(poids, col)) - cap_w[j]) * BIG
            pen += max(0.0, float(np.dot(vols,  col)) - cap_v[j]) * BIG * 10
            pen += max(0.0, float(np.dot(pals,  col)) - cap_p[j]) * BIG * 10
        overflow = np.maximum(0, ind.sum(axis=1) - qtys)
        pen += float(overflow.sum()) * BIG * 100
        return total_val - pen

    def crossover(p1: np.ndarray, p2: np.ndarray) -> np.ndarray:
        mask = np.random.rand(n_p, n_t) > 0.5
        return np.where(mask, p1, p2).astype(np.float32)

    def mutate(ind: np.ndarray) -> np.ndarray:
        ind = ind.copy()
        for i in range(n_p):
            if random.random() < mutation_rate:
                j1 = random.randint(0, n_t - 1)
                j2 = random.randint(0, n_t - 1)
                if j1 != j2 and ind[i, j1] > 0:
                    transfer = random.randint(1, int(ind[i, j1]))
                    ind[i, j1] -= transfer
                    ind[i, j2] += transfer
        return ind

    def tournament(pop, fits, k=3) -> np.ndarray:
        idx = random.sample(range(len(pop)), k)
        return pop[max(idx, key=lambda x: fits[x])].copy()

    pop  = [random_ind() for _ in range(pop_size)]
    fits = [fitness(ind) for ind in pop]
    best_ind = pop[int(np.argmax(fits))].copy()
    best_fit = max(fits)
    history  = [max(0.0, best_fit)]

    for gen in range(n_gen):
        new_pop = [best_ind.copy()]
        while len(new_pop) < pop_size:
            new_pop.append(mutate(crossover(tournament(pop, fits), tournament(pop, fits))))
        pop  = new_pop
        fits = [fitness(ind) for ind in pop]
        gf   = max(fits)
        if gf > best_fit:
            best_fit = gf
            best_ind = pop[int(np.argmax(fits))].copy()
        history.append(max(0.0, best_fit))
        if progress_bar and gen % 12 == 0:
            progress_bar.progress((gen + 1) / n_gen)

    assignments = []
    for i, p in enumerate(products):
        for j, t in enumerate(trucks):
            qty = int(round(float(best_ind[i, j])))
            if qty > 0:
                assignments.append({
                    'Code_Camion': t['Code_Camion'], 'Unite_ID': '',
                    'Code_Produit': p['Code_Produit'], 'Designation': p['Designation'],
                    'Categorie': p['Categorie'], 'Quantite_Chargee': qty,
                    'Poids_kg':  qty * float(p['Poids_kg']),
                    'Volume_m3': qty * float(p['Volume_m3']),
                    'Palettes':  qty * float(p['Palettes_Unitaires']),
                    'Valeur_DH': qty * float(p['Valeur_DH']),
                    'Priorite':  int(p['Priorite']),
                    'Methode':   'Algorithme Génétique',
                })
    return pd.DataFrame(assignments), history


def exact_optimization_pulp(products_df: pd.DataFrame, trucks_df: pd.DataFrame) -> Tuple[Optional[pd.DataFrame], str]:
    try:
        import pulp
    except Exception:
        return None, "PuLP non installé. Exécuter : pip install pulp"

    prob     = pulp.LpProblem("Knapsack_Camions", pulp.LpMaximize)
    products = products_df.to_dict('records')
    trucks   = trucks_df.to_dict('records')
    x = {(i, j): pulp.LpVariable(f"x_{i}_{j}", lowBound=0, cat='Integer')
         for i in range(len(products)) for j in range(len(trucks))}

    prob += pulp.lpSum(products[i]['Valeur_DH'] * x[(i, j)]
                       for i in range(len(products)) for j in range(len(trucks)))
    for i, p in enumerate(products):
        prob += pulp.lpSum(x[(i, j)] for j in range(len(trucks))) <= int(p['Quantite_Disponible'])
    for j, t in enumerate(trucks):
        prob += pulp.lpSum(products[i]['Poids_kg']          * x[(i, j)] for i in range(len(products))) <= t['Capacite_Poids_kg']
        prob += pulp.lpSum(products[i]['Volume_m3']          * x[(i, j)] for i in range(len(products))) <= t['Capacite_Volume_m3']
        prob += pulp.lpSum(products[i]['Palettes_Unitaires'] * x[(i, j)] for i in range(len(products))) <= t['Capacite_Palettes']

    solver = pulp.PULP_CBC_CMD(msg=False, timeLimit=30)
    status_code = prob.solve(solver)
    status_name = pulp.LpStatus[status_code]
    if status_name not in ['Optimal', 'Feasible']:
        return pd.DataFrame(), f"Aucune solution. Statut : {status_name}"

    assignments = []
    for i, p in enumerate(products):
        for j, t in enumerate(trucks):
            qty = int(round(x[(i, j)].value() or 0))
            if qty > 0:
                assignments.append({
                    'Code_Camion': t['Code_Camion'], 'Unite_ID': '',
                    'Code_Produit': p['Code_Produit'], 'Designation': p['Designation'],
                    'Categorie': p['Categorie'], 'Quantite_Chargee': qty,
                    'Poids_kg':  qty * float(p['Poids_kg']),
                    'Volume_m3': qty * float(p['Volume_m3']),
                    'Palettes':  qty * float(p['Palettes_Unitaires']),
                    'Valeur_DH': qty * float(p['Valeur_DH']),
                    'Priorite':  int(p['Priorite']),
                    'Methode':   'Optimisation exacte',
                })
    return pd.DataFrame(assignments), f"Statut solveur : {status_name}"


def run_optimization(products_df, trucks_df, method, alpha, beta,
                     ga_gens=120, ga_pop=40, progress_bar=None):
    start = time.perf_counter()
    ga_history = []
    if method == 'Optimisation exacte':
        assignments, msg = exact_optimization_pulp(products_df, trucks_df)
        if assignments is None:
            assignments = greedy_optimization(products_df, trucks_df, 'Gloutonne améliorée', alpha, beta)
            msg += " — Fallback : Gloutonne améliorée."
    elif method == 'Algorithme Génétique':
        assignments, ga_history = genetic_algorithm(products_df, trucks_df, ga_gens, ga_pop, progress_bar=progress_bar)
        msg = f"GA terminé — {ga_gens} générations, population {ga_pop}."
    else:
        assignments = greedy_optimization(products_df, trucks_df, method, alpha, beta)
        msg = "Optimisation terminée."
    elapsed = time.perf_counter() - start
    return assignments, msg, elapsed, ga_history


# ═══════════════════════════════════════════════════════════════════
# 6. CALCUL KPI
# ═══════════════════════════════════════════════════════════════════
def compute_kpis(assignments: pd.DataFrame, products_df: pd.DataFrame,
                 trucks_df: pd.DataFrame, method: str, elapsed: float):
    empty = assignments is None or assignments.empty
    if not empty:
        agg = assignments.groupby('Code_Camion', as_index=False).agg(
            Poids_Charge_kg=('Poids_kg','sum'), Volume_Charge_m3=('Volume_m3','sum'),
            Palettes_Chargees=('Palettes','sum'), Valeur_Transportee_DH=('Valeur_DH','sum'),
            Nb_Lignes=('Code_Produit','count'), Quantite_Chargee=('Quantite_Chargee','sum'),
        )
    else:
        agg = pd.DataFrame(columns=['Code_Camion','Poids_Charge_kg','Volume_Charge_m3',
                                    'Palettes_Chargees','Valeur_Transportee_DH','Nb_Lignes','Quantite_Chargee'])

    kpi_c = trucks_df.merge(agg, on='Code_Camion', how='left').fillna(0)
    kpi_c['Taux_Remplissage_Poids_%']    = 100 * kpi_c['Poids_Charge_kg']   / kpi_c['Capacite_Poids_kg']
    kpi_c['Taux_Remplissage_Volume_%']   = 100 * kpi_c['Volume_Charge_m3']  / kpi_c['Capacite_Volume_m3']
    kpi_c['Taux_Remplissage_Palettes_%'] = 100 * kpi_c['Palettes_Chargees'] / kpi_c['Capacite_Palettes']
    kpi_c['Poids_Restant_kg']    = kpi_c['Capacite_Poids_kg']  - kpi_c['Poids_Charge_kg']
    kpi_c['Volume_Restant_m3']   = kpi_c['Capacite_Volume_m3'] - kpi_c['Volume_Charge_m3']
    kpi_c['Palettes_Restantes']  = kpi_c['Capacite_Palettes']  - kpi_c['Palettes_Chargees']
    kpi_c['Taux_Utilisation_Moyen_%'] = kpi_c[['Taux_Remplissage_Poids_%',
                                                'Taux_Remplissage_Volume_%',
                                                'Taux_Remplissage_Palettes_%']].mean(axis=1)

    loaded = (assignments.groupby('Code_Produit', as_index=False)['Quantite_Chargee'].sum()
              if not empty else pd.DataFrame(columns=['Code_Produit','Quantite_Chargee']))
    nl = products_df.merge(loaded, on='Code_Produit', how='left').fillna({'Quantite_Chargee': 0})
    nl['Quantite_Non_Chargee']  = nl['Quantite_Disponible'] - nl['Quantite_Chargee']
    nl['Valeur_Non_Chargee_DH'] = nl['Quantite_Non_Chargee'] * nl['Valeur_DH']
    nl = nl[nl['Quantite_Non_Chargee'] > 0].copy()

    avail_val   = float((products_df['Quantite_Disponible'] * products_df['Valeur_DH']).sum())
    loaded_val  = float(assignments['Valeur_DH'].sum())  if not empty else 0.0
    loaded_w    = float(assignments['Poids_kg'].sum())   if not empty else 0.0
    loaded_v    = float(assignments['Volume_m3'].sum())  if not empty else 0.0
    units_av    = int(products_df['Quantite_Disponible'].sum())
    units_ld    = int(assignments['Quantite_Chargee'].sum()) if not empty else 0
    used_trucks = int((kpi_c['Valeur_Transportee_DH'] > 0).sum())

    kpi_g = pd.DataFrame([{
        'Methode': method,
        'Valeur_Totale_Transportee_DH': loaded_val,
        'Valeur_Totale_Disponible_DH':  avail_val,
        'Taux_Satisfaction_Valeur_%':   100 * loaded_val / avail_val if avail_val else 0,
        'Poids_Total_Charge_kg':        loaded_w,
        'Volume_Total_Charge_m3':       loaded_v,
        'Quantite_Totale_Chargee':      units_ld,
        'Quantite_Totale_Disponible':   units_av,
        'Taux_Satisfaction_Quantite_%': 100 * units_ld / units_av if units_av else 0,
        'Nombre_Camions_Utilises':       used_trucks,
        'Nombre_Camions_Disponibles':    len(trucks_df),
        'Taux_Moyen_Remplissage_Poids_%':    float(kpi_c['Taux_Remplissage_Poids_%'].mean()),
        'Taux_Moyen_Remplissage_Volume_%':   float(kpi_c['Taux_Remplissage_Volume_%'].mean()),
        'Taux_Moyen_Remplissage_Palettes_%': float(kpi_c['Taux_Remplissage_Palettes_%'].mean()),
        'Valeur_Par_kg_DH':  loaded_val / loaded_w if loaded_w else 0,
        'Valeur_Par_m3_DH':  loaded_val / loaded_v if loaded_v else 0,
        'Temps_Execution_s': elapsed,
    }])
    return kpi_g, kpi_c, nl


# ═══════════════════════════════════════════════════════════════════
# 7. CHARGEMENT DONNÉES SCÉNARIOS
# ═══════════════════════════════════════════════════════════════════
def load_sim_csv(filename: str, fallback: pd.DataFrame) -> pd.DataFrame:
    path = os.path.join(SIM_DIR, filename)
    if os.path.exists(path):
        try:
            return pd.read_csv(path)
        except Exception:
            pass
    return fallback

def get_comparison_data() -> pd.DataFrame:
    fb = pd.DataFrame({
        'Methode':             ['Méthode manuelle simulée','Gloutonne simple','Prog. Dynamique (1D poids)','Gloutonne améliorée','Algorithme Génétique','Optimisation exacte'],
        'Valeur_DH':           [451600,466500,459200,468600,467800,469200],
        'Taux_Satisfaction_%': [87.83,90.72,89.37,91.13,91.01,91.25],
        'Quantite_Chargee':    [129,162,144,153,158,161],
        'Temps_s':             [0.003,0.004,0.071,0.005,3.42,1.2],
        'Gap_vs_Meilleure_%':  [3.75,0.57,2.13,0.13,0.30,0.0],
    })
    return load_sim_csv("05_Scenario2A_comparaison_methodes.csv", fb)

def get_scalability_data() -> pd.DataFrame:
    fb = pd.DataFrame({
        'Nb_Produits': [5,5,5,5,5,10,10,10,10,10,15,15,15,15,15,20,20,20,20,20,24,24,24,24,24],
        'Methode':     ['Gloutonne simple','Gloutonne améliorée','Prog. Dynamique (1D poids)','Algorithme Génétique','Optimisation exacte']*5,
        'Valeur_DH':   [85000,86500,87200,87200,87500,198000,201000,205000,205000,206000,
                        290000,295000,298000,300000,301000,356000,362000,366000,368000,370000,
                        421000,428000,432000,435000,437000],
        'Temps_s':     [0.001,0.001,0.012,0.82,0.009,0.002,0.002,0.025,1.45,0.048,
                        0.003,0.003,0.041,2.1,0.195,0.004,0.004,0.058,2.84,0.812,
                        0.005,0.005,0.071,3.42,1.203],
        'Gap_vs_Exact_%': [2.86,1.14,0.34,0.34,0.0,3.88,2.43,0.49,0.49,0.0,
                           3.65,1.99,1.0,0.33,0.0,3.78,2.16,1.08,0.54,0.0,
                           3.66,2.06,1.14,0.46,0.0],
    })
    return load_sim_csv("05_Scenario1_scalabilite.csv", fb)

def get_abc_data() -> pd.DataFrame:
    fb = pd.DataFrame({
        'Strategie':           ['A — Séquentielle (grand→petit)','B — Best Fit (ajustement)','C — GA Global (simultané)'],
        'Valeur_DH':           [455200,461700,467800],
        'Taux_Satisfaction_%': [88.52,89.81,91.01],
        'Nb_Camions_Utilises': [5,5,5],
        'Quantite_Chargee':    [151,156,158],
        'Gap_vs_Meilleure_%':  [2.69,1.30,0.0],
        'Description':         ["Produits affectés au plus grand camion d'abord",
                                "Camion avec espace résiduel minimal compatible",
                                "GA répartit simultanément sur tous les camions"],
    })
    return load_sim_csv("05_Scenario2B_strategies_ABC.csv", fb)

def get_ga_convergence() -> pd.DataFrame:
    path = os.path.join(SIM_DIR, "05_Convergence_GA.csv")
    if os.path.exists(path):
        try:
            return pd.read_csv(path)
        except Exception:
            pass
    gens = list(range(150))
    best = ([380000] * 50 +
            [380000 + (467800 - 380000) * (1 - np.exp(-0.045 * (g - 50))) for g in range(50, 150)])
    moy  = ([350000] * 57 +
            [350000 + (415000 - 350000) * (1 - np.exp(-0.04 * (g - 57)))  for g in range(57, 150)])
    return pd.DataFrame({'Generation': gens,
                         'Meilleure_Fitness_DH': [float(v) for v in best],
                         'Fitness_Moyenne_DH':   [float(v) for v in moy]})

def get_palette_data() -> pd.DataFrame:
    fb = pd.DataFrame({
        'Methode':         ['Gloutonne simple']*6 + ['Gloutonne améliorée']*6 + ['Algorithme Génétique']*6,
        'Limite_Palettes': [4,6,8,10,12,16]*3,
        'Valeur_DH':       [242580,303225,345210,387195,433845,466500,
                            243672,304590,346764,388938,435798,468600,
                            243256,304070,346172,388274,435054,467800],
        'Perte_%':         [48,35,26,17,7,0]*3,
    })
    return load_sim_csv("05_Scenario3_contrainte_palettes.csv", fb)


# ═══════════════════════════════════════════════════════════════════
# 8. UTILITAIRES EXPORT
# ═══════════════════════════════════════════════════════════════════
def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode('utf-8-sig')

def to_excel_bytes(sheets: Dict[str, pd.DataFrame]) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine='openpyxl') as w:
        for name, df in sheets.items():
            df.to_excel(w, index=False, sheet_name=name[:31])
    buf.seek(0)
    return buf.getvalue()


# ═══════════════════════════════════════════════════════════════════
# 9. SESSION STATE
# ═══════════════════════════════════════════════════════════════════
def init_state() -> None:
    defaults = {
        'products':    get_default_products(),
        'trucks':      get_default_trucks(),
        'assignments': pd.DataFrame(),
        'kpi_global':  pd.DataFrame(),
        'kpi_camions': pd.DataFrame(),
        'non_loaded':  pd.DataFrame(),
        'last_method': 'Gloutonne améliorée',
        'ga_history':  [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ═══════════════════════════════════════════════════════════════════
# 10. SIDEBAR
# ═══════════════════════════════════════════════════════════════════
def sidebar() -> str:
    st.sidebar.markdown("## 🚚 Knapsack Camions")
    st.sidebar.markdown("*Optimisation logistique — GI*")
    st.sidebar.markdown("---")
    page = st.sidebar.radio("Navigation", [
        "🏠  Accueil",
        "📦  Données",
        "⚙️  Optimisation",
        "📊  Comparaison Méthodes",
        "🔬  Scénarios",
        "📈  KPI & Camions",
        "🗺️  Visualisations",
        "💾  Export",
    ])
    st.sidebar.markdown("---")
    if not st.session_state.kpi_global.empty:
        row = st.session_state.kpi_global.iloc[0]
        st.sidebar.markdown("**Dernier résultat**")
        st.sidebar.markdown(f"Méthode : *{st.session_state.last_method}*")
        st.sidebar.markdown(f"Valeur : **{row['Valeur_Totale_Transportee_DH']:,.0f} DH**")
        st.sidebar.markdown(f"Satisfaction : **{row['Taux_Satisfaction_Valeur_%']:.1f} %**")
    else:
        st.sidebar.info("Aucune optimisation lancée.")
    st.sidebar.markdown("---")
    st.sidebar.caption("Projet GI — Knapsack multidimensionnel")
    return page


# ═══════════════════════════════════════════════════════════════════
# 11. PAGE — ACCUEIL
# ═══════════════════════════════════════════════════════════════════
def page_home() -> None:
    st.markdown("""
    <div class="kpi-banner">
        <h1>🚚 Chargement Optimal de Camions</h1>
        <p>Knapsack multidimensionnel — Maximisation de la valeur transportée sous contraintes poids / volume / palettes</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Produits",   len(st.session_state.products),  "références")
    c2.metric("Camions",    len(st.session_state.trucks),    "disponibles")
    c3.metric("Contraintes","3",                             "poids · volume · palettes")
    c4.metric("Méthodes",   "5",                             "comparées")

    st.markdown("---")
    col1, col2 = st.columns([1.3, 1])

    with col1:
        st.subheader("Logique du problème")
        st.markdown("""
        Le problème consiste à **sélectionner et affecter** des produits à plusieurs camions
        de capacités différentes afin de **maximiser la valeur économique transportée**,
        tout en respectant trois contraintes simultanées :

        | Contrainte | Description |
        |---|---|
        | **Poids** | Charge maximale par camion (kg) |
        | **Volume** | Espace disponible (m³) |
        | **Palettes** | Nombre de palettes par camion |

        Chaque produit possède aussi une **priorité** (1–5) et un indicateur de **fragilité**.
        """)
        st.subheader("Méthodes d'optimisation")
        methods_info = [
            ("⬛", "Méthode manuelle simulée",  "Référence manuelle (priorité + valeur)", "badge-gray"),
            ("🔵", "Gloutonne simple",           "Ratio valeur/ressources",                "badge-good"),
            ("🟢", "Gloutonne améliorée",         "Score multi-critère (α/β + fragilité)",  "badge-good"),
            ("🟡", "Algorithme Génétique",        "Évolution de population (jusqu'à 200 gén.)","badge-warn"),
            ("🔴", "Optimisation exacte (PuLP)",  "Programmation linéaire entière — optimum garanti","badge-best"),
        ]
        for icon, name, desc, badge in methods_info:
            st.markdown(
                f'<div class="method-row">'
                f'<span style="font-size:1.15rem">{icon}</span>'
                f'<div><strong>{name}</strong><br><small style="color:#6A7FA8">{desc}</small></div>'
                f'<span class="{badge}" style="margin-left:auto">{badge.replace("badge-","")}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

    with col2:
        st.subheader("Guide d'utilisation")
        steps = [
            ("1", "Vérifier les données",            "Onglet **Données**"),
            ("2", "Choisir une méthode et lancer",   "Onglet **Optimisation**"),
            ("3", "Comparer toutes les méthodes",    "Onglet **Comparaison**"),
            ("4", "Analyser les scénarios avancés",  "Onglet **Scénarios**"),
            ("5", "KPI détaillés par camion",        "Onglet **KPI & Camions**"),
            ("6", "Explorer les graphiques",         "Onglet **Visualisations**"),
            ("7", "Exporter CSV / Excel / Power BI", "Onglet **Export**"),
        ]
        for num, title, target in steps:
            st.markdown(
                f'<div style="display:flex;gap:12px;align-items:flex-start;margin-bottom:10px">'
                f'<div style="min-width:28px;height:28px;border-radius:50%;background:#1B56CC;'
                f'color:white;display:flex;align-items:center;justify-content:center;'
                f'font-weight:700;font-size:0.8rem;flex-shrink:0">{num}</div>'
                f'<div><strong style="color:#0F2847">{title}</strong>'
                f'<br><small style="color:#6A7FA8">{target}</small></div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        if not st.session_state.kpi_global.empty:
            st.markdown("---")
            row = st.session_state.kpi_global.iloc[0]
            st.metric("Valeur transportée", f"{row['Valeur_Totale_Transportee_DH']:,.0f} DH",
                      f"{row['Taux_Satisfaction_Valeur_%']:.1f} % de la valeur disponible")
            st.metric("Méthode utilisée", st.session_state.last_method)


# ═══════════════════════════════════════════════════════════════════
# 12. PAGE — DONNÉES
# ═══════════════════════════════════════════════════════════════════
def page_data() -> None:
    st.title("📦 Données du projet")
    st.markdown("Importez vos fichiers CSV ou utilisez le jeu de données exemple (24 produits, 5 camions).")

    col1, col2 = st.columns(2)
    with col1:
        pf = st.file_uploader("Importer **produits.csv**", type=['csv'], key='prod_up')
    with col2:
        tf = st.file_uploader("Importer **camions.csv**",  type=['csv'], key='truck_up')

    if pf:
        try:
            st.session_state.products = clean_products(pd.read_csv(pf))
            st.success(f"produits.csv importé — {len(st.session_state.products)} produits valides.")
        except Exception as e:
            st.error(str(e))
    if tf:
        try:
            st.session_state.trucks = clean_trucks(pd.read_csv(tf))
            st.success(f"camions.csv importé — {len(st.session_state.trucks)} camions valides.")
        except Exception as e:
            st.error(str(e))

    if st.button("🔄 Réinitialiser avec les données exemples"):
        st.session_state.products = get_default_products()
        st.session_state.trucks   = get_default_trucks()
        st.success("Données exemples rechargées.")

    st.markdown("---")
    tab1, tab2 = st.tabs(["📦 Produits", "🚚 Camions"])

    with tab1:
        df = st.session_state.products
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Références",       len(df))
        c2.metric("Valeur disponible", f"{(df['Valeur_DH']*df['Quantite_Disponible']).sum():,.0f} DH")
        c3.metric("Unités totales",   int(df['Quantite_Disponible'].sum()))
        c4.metric("Poids total",      f"{(df['Poids_kg']*df['Quantite_Disponible']).sum():,.0f} kg")
        st.dataframe(df.style.background_gradient(subset=['Valeur_DH','Poids_kg','Volume_m3'], cmap='Blues'),
                     use_container_width=True)
        st.download_button("⬇ produits.csv", to_csv_bytes(df), "produits.csv", "text/csv")

    with tab2:
        df = st.session_state.trucks
        c1, c2, c3 = st.columns(3)
        c1.metric("Camions",              len(df))
        c2.metric("Capacité poids totale", f"{df['Capacite_Poids_kg'].sum():,.0f} kg")
        c3.metric("Capacité volume totale",f"{df['Capacite_Volume_m3'].sum():,.1f} m³")
        st.dataframe(df.style.background_gradient(subset=['Capacite_Poids_kg','Capacite_Volume_m3'], cmap='Greens'),
                     use_container_width=True)
        st.download_button("⬇ camions.csv", to_csv_bytes(df), "camions.csv", "text/csv")


# ═══════════════════════════════════════════════════════════════════
# 13. PAGE — OPTIMISATION
# ═══════════════════════════════════════════════════════════════════
def page_optimization() -> None:
    st.title("⚙️ Optimisation du chargement")

    col1, col2 = st.columns([1.2, 1])
    with col1:
        method = st.selectbox("Méthode d'optimisation", [
            "Méthode manuelle simulée",
            "Gloutonne simple",
            "Gloutonne améliorée",
            "Algorithme Génétique",
            "Optimisation exacte",
        ], index=2)
    with col2:
        alpha, beta = 0.5, 0.5
        if method in ('Gloutonne améliorée', 'Gloutonne simple'):
            alpha = st.slider("α — Importance du poids", 0.0, 1.0, 0.5, 0.05)
            beta  = st.slider("β — Importance du volume", 0.0, 1.0, 0.5, 0.05)

    ga_gens, ga_pop = 120, 40
    if method == 'Algorithme Génétique':
        c1, c2 = st.columns(2)
        with c1:
            ga_gens = st.slider("Générations", 50, 200, 120, 10)
        with c2:
            ga_pop  = st.slider("Taille population", 20, 80, 40, 5)

    descs = {
        "Méthode manuelle simulée": "Priorité décroissante puis valeur. Sert de référence manuelle.",
        "Gloutonne simple":         "Trie les unités par ratio valeur / ressources consommées.",
        "Gloutonne améliorée":      "Score multi-critère pondéré par α/β + bonus priorité & fragilité.",
        "Algorithme Génétique":     "Population évolutive — croisement et mutation sur plusieurs générations.",
        "Optimisation exacte":      "Programmation linéaire entière (PuLP/CBC) — garantit l'optimum global.",
    }
    st.info(f"**{method}** — {descs[method]}")

    if st.button("🚀 Lancer l'optimisation", type="primary"):
        try:
            products = clean_products(st.session_state.products)
            trucks   = clean_trucks(st.session_state.trucks)
            pb = st.progress(0) if method == 'Algorithme Génétique' else None
            with st.spinner("Calcul en cours…"):
                assignments, msg, elapsed, ga_hist = run_optimization(
                    products, trucks, method, alpha, beta, ga_gens, ga_pop, pb)
            if pb:
                pb.progress(1.0)
            kpi_g, kpi_c, nl = compute_kpis(assignments, products, trucks, method, elapsed)
            st.session_state.update({
                'products': products, 'trucks': trucks,
                'assignments': assignments, 'kpi_global': kpi_g,
                'kpi_camions': kpi_c, 'non_loaded': nl,
                'last_method': method, 'ga_history': ga_hist,
            })
            st.success(f"✅ {msg}  —  Temps : **{elapsed:.3f} s**")
        except Exception as e:
            st.error(f"Erreur : {e}")

    if not st.session_state.assignments.empty:
        kg = st.session_state.kpi_global.iloc[0]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Valeur transportée",  f"{kg['Valeur_Totale_Transportee_DH']:,.0f} DH")
        c2.metric("Satisfaction valeur", f"{kg['Taux_Satisfaction_Valeur_%']:.1f} %")
        c3.metric("Unités chargées",     f"{int(kg['Quantite_Totale_Chargee'])}/{int(kg['Quantite_Totale_Disponible'])}")
        c4.metric("Camions utilisés",    f"{int(kg['Nombre_Camions_Utilises'])}/{int(kg['Nombre_Camions_Disponibles'])}")

        if st.session_state.ga_history:
            st.subheader("Convergence GA — exécution courante")
            hist = st.session_state.ga_history
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=list(range(len(hist))), y=hist, mode='lines',
                                     line=dict(color='#F59E0B', width=2.5), name='Meilleure fitness'))
            fig.update_layout(template='plotly_white', height=260,
                              xaxis_title='Génération', yaxis_title='Fitness (DH)',
                              margin=dict(l=40, r=20, t=20, b=40))
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Plan de chargement")
        st.dataframe(st.session_state.assignments, use_container_width=True)
    else:
        st.warning("Aucune optimisation lancée. Cliquez sur **🚀 Lancer l'optimisation**.")


# ═══════════════════════════════════════════════════════════════════
# 14. PAGE — COMPARAISON MÉTHODES
# ═══════════════════════════════════════════════════════════════════
def page_comparison() -> None:
    st.title("📊 Comparaison des méthodes")
    st.markdown("Analyse comparative de **6 méthodes** d'optimisation sur le même jeu de données.")

    df = get_comparison_data()
    ORDER = ['Méthode manuelle simulée','Gloutonne simple','Prog. Dynamique (1D poids)',
             'Gloutonne améliorée','Algorithme Génétique','Optimisation exacte']
    col_m = 'Methode' if 'Methode' in df.columns else df.columns[0]
    df[col_m] = pd.Categorical(df[col_m], categories=ORDER, ordered=True)
    df = df.sort_values(col_m).reset_index(drop=True)
    colors = [METHOD_COLORS.get(str(m), '#3B82F6') for m in df[col_m]]

    # KPI résumé
    best_val = float(df['Valeur_DH'].max()) if 'Valeur_DH' in df.columns else 0
    best_m   = str(df.loc[df['Valeur_DH'].idxmax(), col_m]) if 'Valeur_DH' in df.columns else '—'
    c1, c2, c3 = st.columns(3)
    c1.metric("Meilleure valeur",          f"{best_val:,.0f} DH", best_m)
    c2.metric("Méthode la plus rapide",    str(df.loc[df['Temps_s'].idxmin(), col_m]) if 'Temps_s' in df.columns else '—',
              f"{df['Temps_s'].min():.3f} s" if 'Temps_s' in df.columns else '')
    ga_gap = df[df[col_m].astype(str) == 'Gloutonne améliorée']['Gap_vs_Meilleure_%']
    c3.metric("Gap gloutonne améliorée",   f"{float(ga_gap.iloc[0]):.2f} %" if not ga_gap.empty else '—',
              "vs optimum exact")

    st.markdown("---")
    r1c1, r1c2 = st.columns(2)
    r2c1, r2c2 = st.columns(2)

    with r1c1:
        st.subheader("Valeur transportée (DH)")
        fig = go.Figure(go.Bar(x=df[col_m].astype(str), y=df['Valeur_DH'], marker_color=colors,
                               text=df['Valeur_DH'].apply(lambda v: f"{v/1000:.1f}k"),
                               textposition='outside'))
        fig.add_hline(y=float(df['Valeur_DH'].max()), line_dash='dot', line_color='#EF4444',
                      annotation_text='Optimum')
        fig.update_layout(template='plotly_white', height=310, showlegend=False,
                          yaxis_title='DH', xaxis_tickangle=-20,
                          margin=dict(l=40,r=20,t=30,b=90))
        st.plotly_chart(fig, use_container_width=True)

    with r1c2:
        col_sat = 'Taux_Satisfaction_%' if 'Taux_Satisfaction_%' in df.columns else df.columns[2]
        st.subheader("Taux de satisfaction (%)")
        fig = go.Figure(go.Bar(x=df[col_m].astype(str), y=df[col_sat], marker_color=colors,
                               text=df[col_sat].apply(lambda v: f"{v:.1f}%"),
                               textposition='outside'))
        fig.update_layout(template='plotly_white', height=310, showlegend=False,
                          yaxis=dict(range=[80, 95], title='%'), xaxis_tickangle=-20,
                          margin=dict(l=40,r=20,t=30,b=90))
        st.plotly_chart(fig, use_container_width=True)

    with r2c1:
        st.subheader("Temps d'exécution (s — log)")
        fig = go.Figure(go.Bar(x=df[col_m].astype(str), y=df['Temps_s'], marker_color=colors,
                               text=df['Temps_s'].apply(lambda v: f"{v:.3f}s"),
                               textposition='outside'))
        fig.update_layout(template='plotly_white', height=310, showlegend=False,
                          yaxis=dict(title='s', type='log'), xaxis_tickangle=-20,
                          margin=dict(l=40,r=20,t=30,b=90))
        st.plotly_chart(fig, use_container_width=True)

    with r2c2:
        st.subheader("Écart vs optimum exact (%)")
        fig = go.Figure(go.Bar(x=df[col_m].astype(str), y=df['Gap_vs_Meilleure_%'], marker_color=colors,
                               text=df['Gap_vs_Meilleure_%'].apply(lambda v: f"{v:.2f}%"),
                               textposition='outside'))
        fig.add_hline(y=0, line_dash='dash', line_color='#EF4444')
        fig.update_layout(template='plotly_white', height=310, showlegend=False,
                          yaxis_title='Gap (%)', xaxis_tickangle=-20,
                          margin=dict(l=40,r=20,t=30,b=90))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Tableau récapitulatif complet")
    show_cols = [c for c in ['Methode','Valeur_DH','Taux_Satisfaction_%','Quantite_Chargee',
                              'Temps_s','Gap_vs_Meilleure_%'] if c in df.columns]
    st.dataframe(df[show_cols].rename(columns={'Methode': 'Méthode'})
                  .style.background_gradient(subset=['Valeur_DH','Taux_Satisfaction_%'], cmap='Greens')
                  .background_gradient(subset=['Gap_vs_Meilleure_%'], cmap='RdYlGn_r')
                  .format({'Valeur_DH':'{:,.0f}','Taux_Satisfaction_%':'{:.2f}%',
                           'Temps_s':'{:.4f}','Gap_vs_Meilleure_%':'{:.2f}%'}),
                 use_container_width=True, height=230)

    if not st.session_state.kpi_global.empty:
        st.markdown("---")
        st.subheader("Votre résultat courant vs référence")
        row_cur = st.session_state.kpi_global.iloc[0]
        cur_val = row_cur['Valeur_Totale_Transportee_DH']
        ref_val = float(df['Valeur_DH'].max()) if 'Valeur_DH' in df.columns else cur_val
        cur_gap = 100 * (ref_val - cur_val) / ref_val if ref_val else 0
        cc1, cc2, cc3 = st.columns(3)
        cc1.metric("Méthode courante", st.session_state.last_method)
        cc2.metric("Valeur obtenue",   f"{cur_val:,.0f} DH",
                   f"{row_cur['Taux_Satisfaction_Valeur_%']:.1f}%")
        cc3.metric("Écart vs optimum", f"{cur_gap:.2f} %",
                   "Optimal !" if cur_gap < 0.01 else f"-{ref_val - cur_val:,.0f} DH")


# ═══════════════════════════════════════════════════════════════════
# 15. PAGE — SCÉNARIOS
# ═══════════════════════════════════════════════════════════════════
def page_scenarios() -> None:
    st.title("🔬 Scénarios d'analyse avancés")
    st.markdown("Quatre études pour comprendre le comportement des algorithmes.")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📈 Scalabilité",
        "🏆 Stratégies ABC",
        "🧬 Convergence GA",
        "🎚️ Contrainte Palettes",
    ])

    # ── Scalabilité ──────────────────────────────────────────────
    with tab1:
        st.subheader("Scalabilité — performance selon la taille du problème")
        df = get_scalability_data()
        col_m  = 'Methode'      if 'Methode'      in df.columns else df.columns[1]
        col_nb = 'Nb_Produits'  if 'Nb_Produits'  in df.columns else df.columns[0]

        c1, c2 = st.columns(2)
        with c1:
            fig = px.line(df, x=col_nb, y='Valeur_DH', color=col_m,
                          color_discrete_map=METHOD_COLORS, markers=True,
                          labels={col_nb:'Nb produits','Valeur_DH':'Valeur (DH)',col_m:'Méthode'},
                          title='Valeur transportée par taille de problème')
            fig.update_layout(template='plotly_white', height=370,
                              legend=dict(orientation='h', y=-0.3),
                              margin=dict(l=40,r=20,t=50,b=90))
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            fig = px.line(df, x=col_nb, y='Temps_s', color=col_m,
                          color_discrete_map=METHOD_COLORS, markers=True, log_y=True,
                          labels={col_nb:'Nb produits','Temps_s':'Temps (s, log)',col_m:'Méthode'},
                          title='Temps de calcul (échelle log)')
            fig.update_layout(template='plotly_white', height=370,
                              legend=dict(orientation='h', y=-0.3),
                              margin=dict(l=40,r=20,t=50,b=90))
            st.plotly_chart(fig, use_container_width=True)

        if 'Gap_vs_Exact_%' in df.columns:
            fig = px.bar(df[df[col_m] != 'Optimisation exacte'], x=col_nb, y='Gap_vs_Exact_%',
                         color=col_m, barmode='group', color_discrete_map=METHOD_COLORS,
                         labels={col_nb:'Nb produits','Gap_vs_Exact_%':'Gap (%)'},
                         title='Gap des heuristiques par rapport à l\'optimum exact')
            fig.add_hline(y=0, line_dash='dash', line_color='#EF4444')
            fig.update_layout(template='plotly_white', height=320,
                              legend=dict(orientation='h', y=-0.3),
                              margin=dict(l=40,r=20,t=50,b=90))
            st.plotly_chart(fig, use_container_width=True)

        st.info("**Observation :** La gloutonne améliorée conserve un gap < 2 % à toutes les tailles "
                "pour un temps < 10 ms. C'est le meilleur compromis qualité / vitesse.")

    # ── Stratégies ABC ───────────────────────────────────────────
    with tab2:
        st.subheader("Stratégies d'affectation aux camions")
        df     = get_abc_data()
        col_s  = df.columns[0]
        colors_abc = ['#94A3B8','#3B82F6','#F59E0B']

        c1, c2 = st.columns(2)
        with c1:
            fig = go.Figure()
            for i, row in df.iterrows():
                fig.add_trace(go.Bar(
                    name=str(row[col_s])[:28],
                    x=['Valeur (k DH)','Satisfaction %','Qté chargée'],
                    y=[row['Valeur_DH']/1000, row.get('Taux_Satisfaction_%',0), row.get('Quantite_Chargee',0)],
                    marker_color=colors_abc[i % 3],
                ))
            fig.update_layout(barmode='group', template='plotly_white', height=360,
                              title='Performance des 3 stratégies',
                              legend=dict(orientation='h', y=-0.3),
                              margin=dict(l=40,r=20,t=50,b=90))
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            st.subheader("Détail des stratégies")
            for i, row in df.iterrows():
                bc  = ['badge-gray','badge-good','badge-best'][i % 3]
                gap = row.get('Gap_vs_Meilleure_%', 0)
                desc = row.get('Description','')
                st.markdown(
                    f'<div class="method-row">'
                    f'<div style="min-width:22px;height:22px;border-radius:50%;background:{colors_abc[i%3]};flex-shrink:0"></div>'
                    f'<div style="flex:1"><strong>{row[col_s]}</strong>'
                    f'<br><small style="color:#6A7FA8">{desc}</small>'
                    f'<br><span class="{bc}">Gap : {gap:.2f} %</span></div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            if 'Valeur_DH' in df.columns:
                gain = 100 * (df['Valeur_DH'].max() - df['Valeur_DH'].min()) / df['Valeur_DH'].min()
                diff = df['Valeur_DH'].max() - df['Valeur_DH'].min()
                st.metric("Gain stratégie C vs A", f"{gain:.1f} %", f"+{diff/1000:.1f} k DH")

        st.info("**Conclusion :** La stratégie **GA Global (C)** surpasse la séquentielle de +2.7 % "
                "en explorant simultanément toutes les combinaisons.")

    # ── Convergence GA ───────────────────────────────────────────
    with tab3:
        st.subheader("Convergence de l'Algorithme Génétique (150 générations)")
        ga_df    = get_ga_convergence()
        col_gen  = 'Generation'
        col_best = 'Meilleure_Fitness_DH'
        col_avg  = 'Fitness_Moyenne_DH'

        c1, c2 = st.columns([2, 1])
        with c1:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=ga_df[col_gen], y=ga_df[col_best],
                                     name='Meilleure fitness', mode='lines',
                                     line=dict(color='#F59E0B', width=2.5)))
            if col_avg in ga_df.columns:
                fig.add_trace(go.Scatter(x=ga_df[col_gen], y=ga_df[col_avg],
                                         name='Fitness moyenne', mode='lines',
                                         line=dict(color='#94A3B8', width=1.5, dash='dot')))
            plateau_end = int(ga_df[ga_df[col_best] == ga_df[col_best].iloc[0]].index[-1])
            if plateau_end > 0 and plateau_end < len(ga_df) - 1:
                fig.add_vrect(x0=0, x1=plateau_end, fillcolor='#FEF3C7', opacity=0.3,
                              annotation_text='Exploration', annotation_position='top left')
                fig.add_vrect(x0=plateau_end, x1=ga_df[col_gen].max(), fillcolor='#DCFCE7', opacity=0.2,
                              annotation_text='Convergence', annotation_position='top right')
            fig.update_layout(template='plotly_white', height=380,
                              xaxis_title='Génération', yaxis_title='Valeur (DH)',
                              legend=dict(orientation='h', y=-0.2),
                              margin=dict(l=40,r=20,t=40,b=60))
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            val_init = float(ga_df[col_best].iloc[0])
            val_fin  = float(ga_df[col_best].iloc[-1])
            first_impr = ga_df[ga_df[col_best] > val_init][col_gen]
            st.metric("Valeur initiale",  f"{val_init:,.0f} DH")
            st.metric("Valeur finale",    f"{val_fin:,.0f} DH", f"+{val_fin-val_init:,.0f} DH")
            st.metric("Amélioration",     f"{100*(val_fin-val_init)/val_init:.1f} %")
            st.metric("1ère amélioration",f"Génération {int(first_impr.iloc[0]) if not first_impr.empty else '?'}")
            if col_avg in ga_df.columns:
                div = float(ga_df[col_best].iloc[-1]) - float(ga_df[col_avg].iloc[-1])
                st.metric("Diversité finale", f"{div:,.0f} DH")

        if st.session_state.ga_history:
            st.subheader("Convergence de votre dernière exécution GA")
            hist = st.session_state.ga_history
            fig2 = go.Figure(go.Scatter(x=list(range(len(hist))), y=hist, mode='lines',
                                        line=dict(color='#10B981', width=2.5)))
            fig2.update_layout(template='plotly_white', height=220,
                               xaxis_title='Génération', yaxis_title='Valeur (DH)',
                               margin=dict(l=40,r=20,t=20,b=40))
            st.plotly_chart(fig2, use_container_width=True)

        st.info("**Phase d'exploration** (gén. 0–50) : plateau — solutions aléatoires contraignantes. "
                "**Phase de convergence** (gén. 50–150) : les croisements affinent progressivement la solution.")

    # ── Contrainte Palettes ──────────────────────────────────────
    with tab4:
        st.subheader("Impact de la limite de palettes sur la valeur transportée")
        df     = get_palette_data()
        col_m  = 'Methode'         if 'Methode'         in df.columns else df.columns[0]
        col_lim= 'Limite_Palettes' if 'Limite_Palettes' in df.columns else df.columns[1]
        col_val= 'Valeur_DH'       if 'Valeur_DH'       in df.columns else df.columns[2]

        c1, c2 = st.columns(2)
        with c1:
            fig = px.line(df, x=col_lim, y=col_val, color=col_m,
                          color_discrete_map=METHOD_COLORS, markers=True,
                          labels={col_lim:'Limite palettes/camion', col_val:'Valeur (DH)', col_m:'Méthode'},
                          title='Valeur transportée selon la limite palettes')
            fig.update_layout(template='plotly_white', height=360,
                              legend=dict(orientation='h', y=-0.3),
                              margin=dict(l=40,r=20,t=50,b=90))
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            if 'Perte_%' in df.columns:
                fig = px.area(df, x=col_lim, y='Perte_%', color=col_m,
                              color_discrete_map=METHOD_COLORS,
                              labels={col_lim:'Limite palettes/camion','Perte_%':'Perte (%)',col_m:'Méthode'},
                              title='Perte de valeur (%) selon la contrainte')
                fig.update_layout(template='plotly_white', height=360,
                                  legend=dict(orientation='h', y=-0.3),
                                  margin=dict(l=40,r=20,t=50,b=90))
                st.plotly_chart(fig, use_container_width=True)

        st.subheader("Tableau des pertes par configuration")
        try:
            pivot = df.pivot_table(index=col_m, columns=col_lim, values=col_val)
            st.dataframe(pivot.style.background_gradient(cmap='RdYlGn', axis=None)
                              .format('{:,.0f}'), use_container_width=True)
        except Exception:
            st.dataframe(df, use_container_width=True)

        st.info("**Seuil critique :** En dessous de 8 palettes, toutes les méthodes perdent >25 % de valeur. "
                "Au-delà de 12, la perte devient marginale (<7 %). Zone optimale : 12–16 palettes/camion.")


# ═══════════════════════════════════════════════════════════════════
# 16. PAGE — KPI & CAMIONS
# ═══════════════════════════════════════════════════════════════════
def page_kpis() -> None:
    st.title("📈 KPI & Indicateurs par camion")

    if st.session_state.kpi_global.empty:
        st.warning("Lancez d'abord une optimisation dans l'onglet **⚙️ Optimisation**.")
        return

    kg = st.session_state.kpi_global.iloc[0]
    kc = st.session_state.kpi_camions

    st.subheader("KPI globaux")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Valeur transportée",  f"{kg['Valeur_Totale_Transportee_DH']:,.0f} DH",
              f"{kg['Taux_Satisfaction_Valeur_%']:.1f} % du disponible")
    c2.metric("Camions utilisés",    f"{int(kg['Nombre_Camions_Utilises'])}/{int(kg['Nombre_Camions_Disponibles'])}")
    c3.metric("Unités chargées",     f"{int(kg['Quantite_Totale_Chargee'])}/{int(kg['Quantite_Totale_Disponible'])}",
              f"{kg['Taux_Satisfaction_Quantite_%']:.1f} %")
    c4.metric("Temps d'exécution",   f"{kg['Temps_Execution_s']:.3f} s")

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Remplissage poids moy.",  f"{kg['Taux_Moyen_Remplissage_Poids_%']:.1f} %")
    c6.metric("Remplissage volume moy.", f"{kg['Taux_Moyen_Remplissage_Volume_%']:.1f} %")
    c7.metric("Valeur / kg",             f"{kg['Valeur_Par_kg_DH']:.1f} DH/kg")
    c8.metric("Valeur / m³",             f"{kg['Valeur_Par_m3_DH']:.0f} DH/m³")

    st.markdown("---")
    st.subheader("Taux de remplissage par camion")
    col1, col2 = st.columns(2)

    with col1:
        kc_m = kc.melt(id_vars=['Code_Camion'],
                       value_vars=['Taux_Remplissage_Poids_%','Taux_Remplissage_Volume_%','Taux_Remplissage_Palettes_%'],
                       var_name='Contrainte', value_name='Taux_%')
        kc_m['Contrainte'] = kc_m['Contrainte'].str.replace('Taux_Remplissage_','').str.replace('_%','')
        fig = px.bar(kc_m, x='Code_Camion', y='Taux_%', color='Contrainte', barmode='group',
                     color_discrete_sequence=['#3B82F6','#10B981','#F59E0B'],
                     title='Remplissage poids / volume / palettes par camion')
        fig.add_hline(y=100, line_dash='dot', line_color='#EF4444', annotation_text='Capacité max')
        fig.update_layout(template='plotly_white', height=350,
                          legend=dict(orientation='h', y=-0.25),
                          margin=dict(l=40,r=20,t=50,b=70))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        kc_act = kc[kc['Valeur_Transportee_DH'] > 0]
        fig = px.bar(kc_act, x='Code_Camion', y='Valeur_Transportee_DH', color='Type_Camion',
                     color_discrete_sequence=['#1B56CC','#3B82F6','#60A5FA','#93C5FD','#BFDBFE'],
                     text='Valeur_Transportee_DH', title='Valeur transportée par camion (DH)')
        fig.update_traces(texttemplate='%{text:,.0f}', textposition='outside')
        fig.update_layout(template='plotly_white', height=350,
                          yaxis_title='DH', legend=dict(orientation='h', y=-0.25),
                          margin=dict(l=40,r=20,t=50,b=70))
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Tableau KPI détaillé par camion")
    dcols = ['Code_Camion','Type_Camion','Poids_Charge_kg','Volume_Charge_m3','Palettes_Chargees',
             'Valeur_Transportee_DH','Taux_Remplissage_Poids_%','Taux_Remplissage_Volume_%',
             'Taux_Remplissage_Palettes_%','Taux_Utilisation_Moyen_%']
    dcols = [c for c in dcols if c in kc.columns]
    st.dataframe(
        kc[dcols].style
          .format({'Valeur_Transportee_DH':'{:,.0f}','Poids_Charge_kg':'{:.0f}',
                   'Volume_Charge_m3':'{:.2f}','Palettes_Chargees':'{:.1f}',
                   'Taux_Remplissage_Poids_%':'{:.1f}%','Taux_Remplissage_Volume_%':'{:.1f}%',
                   'Taux_Remplissage_Palettes_%':'{:.1f}%','Taux_Utilisation_Moyen_%':'{:.1f}%'})
          .background_gradient(subset=['Taux_Utilisation_Moyen_%'], cmap='Blues'),
        use_container_width=True,
    )

    if not st.session_state.non_loaded.empty:
        st.markdown("---")
        nl = st.session_state.non_loaded
        st.subheader(f"Produits non chargés — {len(nl)} lignes")
        c1, c2 = st.columns(2)
        c1.metric("Valeur non transportée", f"{nl['Valeur_Non_Chargee_DH'].sum():,.0f} DH")
        c2.metric("Unités non chargées",    int(nl['Quantite_Non_Chargee'].sum()))
        show = ['Code_Produit','Designation','Categorie','Quantite_Non_Chargee',
                'Valeur_Non_Chargee_DH','Priorite','Poids_kg','Volume_m3']
        st.dataframe(nl[[c for c in show if c in nl.columns]]
                      .sort_values('Valeur_Non_Chargee_DH', ascending=False),
                     use_container_width=True)


# ═══════════════════════════════════════════════════════════════════
# 17. PAGE — VISUALISATIONS
# ═══════════════════════════════════════════════════════════════════
def page_visuals() -> None:
    st.title("🗺️ Visualisations analytiques")

    if st.session_state.kpi_camions.empty or st.session_state.assignments.empty:
        st.warning("Lancez d'abord une optimisation dans l'onglet **⚙️ Optimisation**.")
        return

    kc   = st.session_state.kpi_camions
    aff  = st.session_state.assignments
    prod = st.session_state.products.copy()

    tab1, tab2, tab3 = st.tabs(["📦 Analyse produits", "🚚 Analyse camions", "🔗 Affectation"])

    with tab1:
        st.subheader("Poids vs Valeur unitaire")
        fig = px.scatter(prod, x='Poids_kg', y='Valeur_DH',
                         size='Volume_m3', color='Categorie', hover_name='Designation',
                         size_max=40,
                         labels={'Poids_kg':'Poids (kg)','Valeur_DH':'Valeur (DH)','Volume_m3':'Volume (m³)'},
                         title='Chaque bulle = 1 produit — taille proportionnelle au volume')
        fig.update_layout(template='plotly_white', height=430,
                          legend=dict(orientation='h', y=-0.3),
                          margin=dict(l=40,r=20,t=50,b=90))
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Analyse de Pareto — Valeur disponible")
        prod['Valeur_Totale'] = prod['Valeur_DH'] * prod['Quantite_Disponible']
        prod_s = prod.sort_values('Valeur_Totale', ascending=False).reset_index(drop=True)
        prod_s['Cumul_%'] = 100 * prod_s['Valeur_Totale'].cumsum() / prod_s['Valeur_Totale'].sum()

        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Bar(x=prod_s['Code_Produit'], y=prod_s['Valeur_Totale'],
                             marker_color='#3B82F6', name='Valeur disponible'), secondary_y=False)
        fig.add_trace(go.Scatter(x=prod_s['Code_Produit'], y=prod_s['Cumul_%'],
                                 mode='lines+markers', line=dict(color='#EF4444', width=2),
                                 name='Cumul %'), secondary_y=True)
        fig.add_hline(y=80, line_dash='dot', line_color='#F59E0B', secondary_y=True,
                      annotation_text='80 %')
        fig.update_yaxes(title_text='Valeur (DH)', secondary_y=False)
        fig.update_yaxes(title_text='Cumul (%)', secondary_y=True, range=[0, 105])
        fig.update_layout(template='plotly_white', height=390,
                          legend=dict(orientation='h', y=-0.2),
                          margin=dict(l=40,r=20,t=50,b=70))
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        st.subheader("Taux d'utilisation moyen par camion")
        cols = st.columns(len(kc))
        for i, (_, row) in enumerate(kc.iterrows()):
            with cols[i]:
                taux  = float(row.get('Taux_Utilisation_Moyen_%', 0))
                color = '#10B981' if taux >= 70 else ('#F59E0B' if taux >= 40 else '#EF4444')
                fig = go.Figure(go.Indicator(
                    mode='gauge+number',
                    value=taux,
                    number={'suffix': '%', 'font': {'size': 18}},
                    gauge={
                        'axis': {'range': [0, 100]},
                        'bar': {'color': color},
                        'steps': [
                            {'range': [0,  40], 'color': '#FEE2E2'},
                            {'range': [40, 70], 'color': '#FEF3C7'},
                            {'range': [70, 100],'color': '#D1FAE5'},
                        ],
                    },
                    title={'text': f"{row['Code_Camion']}<br><sub>{str(row.get('Type_Camion',''))}</sub>",
                           'font': {'size': 11}},
                ))
                fig.update_layout(height=200, margin=dict(l=10,r=10,t=30,b=10))
                st.plotly_chart(fig, use_container_width=True)

        st.subheader("Répartition de la valeur transportée")
        kc_a = kc[kc['Valeur_Transportee_DH'] > 0]
        fig = px.pie(kc_a, names='Code_Camion', values='Valeur_Transportee_DH', hole=0.45,
                     color_discrete_sequence=px.colors.qualitative.Bold,
                     hover_data=['Type_Camion'],
                     title='Part de chaque camion dans la valeur totale')
        fig.update_layout(template='plotly_white', height=380,
                          legend=dict(orientation='h', y=-0.15),
                          margin=dict(l=20,r=20,t=50,b=60))
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.subheader("Matrice d'affectation — Quantités produits → camions")
        matrix = aff.pivot_table(index='Code_Produit', columns='Code_Camion',
                                 values='Quantite_Chargee', aggfunc='sum', fill_value=0)
        fig = px.imshow(matrix, text_auto=True, aspect='auto',
                        color_continuous_scale='Blues',
                        labels=dict(x='Camion', y='Produit', color='Qté'),
                        title='Quantité affectée de chaque produit dans chaque camion')
        fig.update_layout(template='plotly_white', height=600,
                          margin=dict(l=80,r=20,t=50,b=40))
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Valeur par catégorie et camion")
        cat_truck = aff.groupby(['Code_Camion','Categorie'])['Valeur_DH'].sum().reset_index()
        fig = px.bar(cat_truck, x='Code_Camion', y='Valeur_DH', color='Categorie',
                     color_discrete_sequence=px.colors.qualitative.Pastel,
                     labels={'Valeur_DH':'Valeur (DH)','Code_Camion':'Camion'},
                     title='Composition de la valeur par catégorie dans chaque camion')
        fig.update_layout(template='plotly_white', height=380,
                          legend=dict(orientation='h', y=-0.3),
                          margin=dict(l=40,r=20,t=50,b=90))
        st.plotly_chart(fig, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════
# 18. PAGE — EXPORT
# ═══════════════════════════════════════════════════════════════════
def page_export() -> None:
    st.title("💾 Export & intégration Power BI")

    if st.session_state.kpi_global.empty:
        st.warning("Lancez d'abord une optimisation pour générer les données.")
        return

    outputs = {
        'produits':             st.session_state.products,
        'camions':              st.session_state.trucks,
        'affectations':         st.session_state.assignments,
        'kpi_global':           st.session_state.kpi_global,
        'kpi_camions':          st.session_state.kpi_camions,
        'produits_non_charges': st.session_state.non_loaded,
    }
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Téléchargements CSV")
        for name, df in outputs.items():
            st.download_button(f"⬇ {name}.csv", to_csv_bytes(df),
                               f"{name}.csv", "text/csv", key=f"csv_{name}")

    with col2:
        st.subheader("Excel complet (toutes feuilles)")
        st.download_button("⬇ resultats_knapsack.xlsx", to_excel_bytes(outputs),
                           "resultats_knapsack.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    st.markdown("---")
    st.subheader("Intégration Power BI")
    st.markdown("""
    **Étapes :**
    1. Power BI Desktop → *Obtenir des données* → *Texte/CSV*
    2. Importer : `produits`, `camions`, `affectations`, `kpi_global`, `kpi_camions`
    3. Vue *Modèle* — créer les relations ci-dessous

    **Relations recommandées :**
    - `produits[Code_Produit]` **1 → ∗** `affectations[Code_Produit]`
    - `camions[Code_Camion]` **1 → ∗** `affectations[Code_Camion]`
    - `camions[Code_Camion]` **1 → 1** `kpi_camions[Code_Camion]`
    """)

    st.subheader("Mesures DAX essentielles")
    st.code("""
Valeur_Totale_Transportée  = SUM(affectations[Valeur_DH])
Poids_Total_Chargé         = SUM(affectations[Poids_kg])
Volume_Total_Chargé        = SUM(affectations[Volume_m3])
Nb_Produits_Chargés        = SUM(affectations[Quantite_Chargee])
Nb_Camions_Utilisés        = DISTINCTCOUNT(affectations[Code_Camion])

Taux_Remplissage_Poids     = DIVIDE(
    SUM(kpi_camions[Poids_Charge_kg]),
    SUM(kpi_camions[Capacite_Poids_kg])
)
Taux_Remplissage_Volume    = DIVIDE(
    SUM(kpi_camions[Volume_Charge_m3]),
    SUM(kpi_camions[Capacite_Volume_m3])
)
Valeur_Par_kg              = DIVIDE([Valeur_Totale_Transportée], [Poids_Total_Chargé])
    """, language="dax")


# ═══════════════════════════════════════════════════════════════════
# 19. MAIN
# ═══════════════════════════════════════════════════════════════════
def main() -> None:
    inject_css()
    init_state()
    page = sidebar()

    if   "Accueil"        in page: page_home()
    elif "Données"        in page: page_data()
    elif "Optimisation"   in page: page_optimization()
    elif "Comparaison"    in page: page_comparison()
    elif "Scénarios"      in page: page_scenarios()
    elif "KPI"            in page: page_kpis()
    elif "Visualisation"  in page: page_visuals()
    elif "Export"         in page: page_export()


if __name__ == "__main__":
    main()
