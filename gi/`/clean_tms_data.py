"""
Script de nettoyage et d'audit des donnees TMS
Projet : Chargement optimal de camions - Knapsack multidimensionnel

Objectifs :
- Nettoyer les fichiers produits, camions, affectations et KPI.
- Recalculer les totaux metiers a partir des donnees source.
- Generer des fichiers *_clean.csv compatibles Python, Streamlit et Power BI.
- Produire un rapport d'audit des corrections et incoherences.

Execution :
    python clean_tms_data.py --input_dir . --output_dir clean_output

Dependances :
    pip install pandas numpy
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd


# -----------------------------------------------------------------------------
# Configuration metier
# -----------------------------------------------------------------------------
PRODUCT_FILE = "produits.csv"
TRUCK_FILE = "camions.csv"
ASSIGNMENT_FILE = "affectations_exemple.csv"
KPI_TRUCK_FILE = "kpi_camions_exemple.csv"
KPI_GLOBAL_FILE = "kpi_global_exemple.csv"
UNLOADED_PRODUCTS_FILE = "produits_non_charges_exemple.csv"
COMPARISON_FILE = "comparaison_methodes_exemple.csv"

OUTPUT_ENCODING = "utf-8-sig"
FLOAT_TOLERANCE = 1e-6


# -----------------------------------------------------------------------------
# Outils generiques
# -----------------------------------------------------------------------------
def read_csv_safe(path: Path, dtype: Dict[str, str] | None = None) -> pd.DataFrame:
    """Lit un CSV de maniere robuste en gardant les codes comme du texte."""
    if not path.exists():
        return pd.DataFrame()
    try:
        df = pd.read_csv(path, dtype=dtype, encoding="utf-8-sig")
    except UnicodeDecodeError:
        df = pd.read_csv(path, dtype=dtype, encoding="latin1")
    df.columns = [str(c).strip() for c in df.columns]
    return df


def clean_text_series(series: pd.Series) -> pd.Series:
    """Nettoie les textes : espaces invisibles, doubles espaces, blancs debut/fin."""
    return (
        series.astype("string")
        .fillna("")
        .str.replace("\u00a0", " ", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def to_numeric(series: pd.Series, default: float = 0.0) -> pd.Series:
    """Convertit une colonne en numerique en acceptant les virgules decimales."""
    cleaned = (
        series.astype("string")
        .fillna("")
        .str.replace("\u00a0", " ", regex=False)
        .str.replace(" ", "", regex=False)
        .str.replace(",", ".", regex=False)
    )
    return pd.to_numeric(cleaned, errors="coerce").fillna(default)


def to_int_series(series: pd.Series, default: int = 0) -> pd.Series:
    """Convertit une colonne en entiers pandas Int64."""
    return to_numeric(series, default=default).round(0).astype("Int64")


def save_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding=OUTPUT_ENCODING)


def count_changed(old: pd.Series, new: pd.Series, tol: float = FLOAT_TOLERANCE) -> int:
    """Compte le nombre de lignes modifiees entre deux series."""
    if len(old) == 0:
        return 0
    old_num = pd.to_numeric(old, errors="coerce")
    new_num = pd.to_numeric(new, errors="coerce")
    if old_num.notna().any() or new_num.notna().any():
        diff = (old_num.fillna(np.nan) - new_num.fillna(np.nan)).abs()
        return int((diff > tol).fillna(old.astype("string") != new.astype("string")).sum())
    return int((old.astype("string").fillna("") != new.astype("string").fillna("")).sum())


def add_audit(audit_rows: List[Dict], fichier: str, controle: str, lignes: int, details: str) -> None:
    audit_rows.append(
        {
            "Fichier": fichier,
            "Controle": controle,
            "Nombre_Lignes_Concernees": int(lignes),
            "Details": details,
        }
    )


# -----------------------------------------------------------------------------
# Nettoyage des tables source
# -----------------------------------------------------------------------------
def clean_camions(df: pd.DataFrame, audit_rows: List[Dict]) -> pd.DataFrame:
    fichier = "camions"
    expected = [
        "Code_Camion",
        "Type_Camion",
        "Capacite_Poids_kg",
        "Capacite_Volume_m3",
        "Capacite_Palettes",
        "Cout_Utilisation_DH",
    ]
    missing = [c for c in expected if c not in df.columns]
    if missing:
        raise ValueError(f"Colonnes manquantes dans camions.csv : {missing}")

    out = pd.DataFrame()
    out["Code_Camion"] = clean_text_series(df["Code_Camion"]).str.upper()
    out["Type_Camion"] = clean_text_series(df["Type_Camion"])

    for col in ["Capacite_Poids_kg", "Capacite_Volume_m3", "Capacite_Palettes"]:
        old = df[col].copy()
        out[col] = to_numeric(df[col]).round(2)
        add_audit(audit_rows, fichier, f"Conversion numerique {col}", count_changed(old, out[col]), "Capacites converties en nombres decimaux propres.")

    old_cost = df["Cout_Utilisation_DH"].copy()
    out["Cout_Utilisation_DH"] = to_int_series(df["Cout_Utilisation_DH"])
    add_audit(audit_rows, fichier, "Conversion Cout_Utilisation_DH en entier", count_changed(old_cost, out["Cout_Utilisation_DH"]), "Cout d'utilisation force en entier.")

    duplicated = int(out["Code_Camion"].duplicated().sum())
    add_audit(audit_rows, fichier, "Codes camions dupliques", duplicated, "Chaque Code_Camion doit etre unique.")
    out = out.drop_duplicates(subset=["Code_Camion"], keep="first").reset_index(drop=True)

    invalid_capacity = int(((out["Capacite_Poids_kg"] <= 0) | (out["Capacite_Volume_m3"] <= 0) | (out["Capacite_Palettes"] <= 0)).sum())
    add_audit(audit_rows, fichier, "Capacites non positives", invalid_capacity, "Une capacite doit etre strictement positive.")
    return out


def clean_fragile(value) -> str:
    val = str(value).strip().lower()
    val = val.replace("é", "e").replace("è", "e").replace("ê", "e").replace("à", "a")
    yes = {"oui", "o", "yes", "y", "true", "vrai", "1"}
    no = {"non", "n", "no", "false", "faux", "0"}
    if val in yes:
        return "Oui"
    if val in no:
        return "Non"
    return "Invalide"


def clean_produits(df: pd.DataFrame, audit_rows: List[Dict]) -> pd.DataFrame:
    fichier = "produits"
    expected = [
        "Code_Produit",
        "Designation",
        "Categorie",
        "Poids_kg",
        "Volume_m3",
        "Valeur_DH",
        "Quantite_Disponible",
        "Palettes_Unitaires",
        "Priorite",
        "Fragile",
    ]
    missing = [c for c in expected if c not in df.columns]
    if missing:
        raise ValueError(f"Colonnes manquantes dans produits.csv : {missing}")

    out = pd.DataFrame()
    out["Code_Produit"] = clean_text_series(df["Code_Produit"]).str.upper()

    old_designation = df["Designation"].astype("string").fillna("")
    out["Designation"] = clean_text_series(df["Designation"])
    add_audit(audit_rows, fichier, "Nettoyage Designation", int((old_designation != out["Designation"]).sum()), "Espaces inutiles supprimes.")

    out["Categorie"] = clean_text_series(df["Categorie"])
    out["Poids_kg"] = to_numeric(df["Poids_kg"]).round(2)
    out["Volume_m3"] = to_numeric(df["Volume_m3"]).round(3)
    out["Valeur_DH"] = to_int_series(df["Valeur_DH"])
    out["Quantite_Disponible"] = to_int_series(df["Quantite_Disponible"])
    out["Palettes_Unitaires"] = to_numeric(df["Palettes_Unitaires"]).round(3)

    old_priority = df["Priorite"].copy()
    priority = to_int_series(df["Priorite"])
    priority = priority.clip(lower=1, upper=5).astype("Int64")
    out["Priorite"] = priority
    add_audit(audit_rows, fichier, "Conversion Priorite 1-5", count_changed(old_priority, out["Priorite"]), "Priorite convertie en entier et bornee entre 1 et 5.")

    old_fragile = clean_text_series(df["Fragile"])
    out["Fragile"] = df["Fragile"].apply(clean_fragile)
    invalid_fragile = int((out["Fragile"] == "Invalide").sum())
    out.loc[out["Fragile"] == "Invalide", "Fragile"] = "Non"
    changed_fragile = int((old_fragile.str.lower() != out["Fragile"].str.lower()).sum())
    add_audit(audit_rows, fichier, "Validation Fragile Oui/Non", changed_fragile, f"Valeurs invalides remplacees par Non : {invalid_fragile}.")

    duplicated = int(out["Code_Produit"].duplicated().sum())
    add_audit(audit_rows, fichier, "Codes produits dupliques", duplicated, "Chaque Code_Produit doit etre unique.")
    out = out.drop_duplicates(subset=["Code_Produit"], keep="first").reset_index(drop=True)

    invalid_numbers = int(
        ((out["Poids_kg"] <= 0) | (out["Volume_m3"] <= 0) | (out["Valeur_DH"] < 0) | (out["Quantite_Disponible"] < 0) | (out["Palettes_Unitaires"] < 0)).sum()
    )
    add_audit(audit_rows, fichier, "Valeurs numeriques incoherentes", invalid_numbers, "Poids/volume doivent etre positifs ; valeur, quantite et palettes doivent etre >= 0.")
    return out


# -----------------------------------------------------------------------------
# Recalcul des affectations et KPI
# -----------------------------------------------------------------------------
def clean_affectations(
    df: pd.DataFrame, produits: pd.DataFrame, camions: pd.DataFrame, audit_rows: List[Dict]
) -> pd.DataFrame:
    fichier = "affectations"
    if df.empty:
        return pd.DataFrame(
            columns=[
                "Code_Camion",
                "Code_Produit",
                "Designation",
                "Categorie",
                "Fragile",
                "Quantite_Chargee",
                "Poids_kg",
                "Volume_m3",
                "Palettes",
                "Valeur_DH",
                "Priorite",
                "Methode",
            ]
        )

    if "Unite_ID" in df.columns:
        add_audit(audit_rows, fichier, "Suppression colonne Unite_ID", len(df), "Colonne vide/non utile supprimee.")
        df = df.drop(columns=["Unite_ID"])
    else:
        add_audit(audit_rows, fichier, "Suppression colonne Unite_ID", 0, "Colonne absente : rien a supprimer.")

    expected = ["Code_Camion", "Code_Produit", "Quantite_Chargee"]
    missing = [c for c in expected if c not in df.columns]
    if missing:
        raise ValueError(f"Colonnes manquantes dans affectations_exemple.csv : {missing}")

    base = pd.DataFrame()
    base["Code_Camion"] = clean_text_series(df["Code_Camion"]).str.upper()
    base["Code_Produit"] = clean_text_series(df["Code_Produit"]).str.upper()
    base["Quantite_Chargee"] = to_int_series(df["Quantite_Chargee"]).clip(lower=0).astype("Int64")
    base["Methode"] = clean_text_series(df["Methode"]) if "Methode" in df.columns else "optimisation_exacte"

    unknown_trucks = int((~base["Code_Camion"].isin(camions["Code_Camion"])).sum()) if len(base) else 0
    unknown_products = int((~base["Code_Produit"].isin(produits["Code_Produit"])).sum()) if len(base) else 0
    add_audit(audit_rows, fichier, "Camions inconnus", unknown_trucks, "Lignes affectees a un camion absent de camions_clean.csv.")
    add_audit(audit_rows, fichier, "Produits inconnus", unknown_products, "Lignes affectees a un produit absent de produits_clean.csv.")

    base = base[base["Code_Camion"].isin(camions["Code_Camion"]) & base["Code_Produit"].isin(produits["Code_Produit"])].copy()

    merged = base.merge(
        produits[[
            "Code_Produit",
            "Designation",
            "Categorie",
            "Fragile",
            "Poids_kg",
            "Volume_m3",
            "Valeur_DH",
            "Palettes_Unitaires",
            "Priorite",
        ]],
        on="Code_Produit",
        how="left",
        suffixes=("", "_Unitaire"),
    )

    # Si plusieurs lignes du meme produit dans un meme camion existent, on les regroupe
    # afin d'obtenir une table plus stable pour Power BI.
    merged["Poids_calc"] = merged["Quantite_Chargee"].astype(float) * merged["Poids_kg"].astype(float)
    merged["Volume_calc"] = merged["Quantite_Chargee"].astype(float) * merged["Volume_m3"].astype(float)
    merged["Palettes_calc"] = merged["Quantite_Chargee"].astype(float) * merged["Palettes_Unitaires"].astype(float)
    merged["Valeur_calc"] = merged["Quantite_Chargee"].astype(float) * merged["Valeur_DH"].astype(float)

    if "Poids_kg" in df.columns:
        old_weight = to_numeric(df.loc[base.index, "Poids_kg"]) if len(base) else pd.Series(dtype=float)
        add_audit(audit_rows, fichier, "Recalcul Poids_kg", count_changed(old_weight.reset_index(drop=True), merged["Poids_calc"].reset_index(drop=True)), "Poids_kg = Quantite_Chargee x Poids unitaire produit.")
    if "Volume_m3" in df.columns:
        old_volume = to_numeric(df.loc[base.index, "Volume_m3"]) if len(base) else pd.Series(dtype=float)
        add_audit(audit_rows, fichier, "Recalcul Volume_m3", count_changed(old_volume.reset_index(drop=True), merged["Volume_calc"].reset_index(drop=True)), "Volume_m3 = Quantite_Chargee x Volume unitaire produit.")
    if "Valeur_DH" in df.columns:
        old_value = to_numeric(df.loc[base.index, "Valeur_DH"]) if len(base) else pd.Series(dtype=float)
        add_audit(audit_rows, fichier, "Recalcul Valeur_DH", count_changed(old_value.reset_index(drop=True), merged["Valeur_calc"].reset_index(drop=True)), "Valeur_DH = Quantite_Chargee x Valeur unitaire produit.")
    if "Palettes" in df.columns:
        old_pallets = to_numeric(df.loc[base.index, "Palettes"]) if len(base) else pd.Series(dtype=float)
        add_audit(audit_rows, fichier, "Arrondi Palettes", count_changed(old_pallets.reset_index(drop=True), merged["Palettes_calc"].round(2).reset_index(drop=True)), "Palettes arrondies a 2 decimales.")

    group_cols = ["Code_Camion", "Code_Produit", "Designation", "Categorie", "Fragile", "Priorite", "Methode"]
    grouped = (
        merged.groupby(group_cols, dropna=False, as_index=False)
        .agg(
            Quantite_Chargee=("Quantite_Chargee", "sum"),
            Poids_kg=("Poids_calc", "sum"),
            Volume_m3=("Volume_calc", "sum"),
            Palettes=("Palettes_calc", "sum"),
            Valeur_DH=("Valeur_calc", "sum"),
        )
    )

    grouped["Quantite_Chargee"] = grouped["Quantite_Chargee"].astype("Int64")
    grouped["Poids_kg"] = grouped["Poids_kg"].round(2)
    grouped["Volume_m3"] = grouped["Volume_m3"].round(3)
    grouped["Palettes"] = grouped["Palettes"].round(2)
    grouped["Valeur_DH"] = grouped["Valeur_DH"].round(0).astype("Int64")

    # Verification disponibilite par produit.
    loaded_by_product = grouped.groupby("Code_Produit", as_index=False)["Quantite_Chargee"].sum()
    stock_check = loaded_by_product.merge(produits[["Code_Produit", "Quantite_Disponible"]], on="Code_Produit", how="left")
    over_stock = stock_check[stock_check["Quantite_Chargee"] > stock_check["Quantite_Disponible"]]
    add_audit(audit_rows, fichier, "Produits charges au-dessus du stock", len(over_stock), "; ".join(over_stock["Code_Produit"].tolist()) if len(over_stock) else "Aucun depassement de stock.")

    return grouped[
        [
            "Code_Camion",
            "Code_Produit",
            "Designation",
            "Categorie",
            "Fragile",
            "Quantite_Chargee",
            "Poids_kg",
            "Volume_m3",
            "Palettes",
            "Valeur_DH",
            "Priorite",
            "Methode",
        ]
    ].sort_values(["Code_Camion", "Code_Produit"]).reset_index(drop=True)


def compute_kpi_camions(
    affectations: pd.DataFrame,
    camions: pd.DataFrame,
    old_kpi_camions: pd.DataFrame,
    audit_rows: List[Dict],
) -> pd.DataFrame:
    fichier = "kpi_camions"
    if affectations.empty:
        agg = pd.DataFrame(columns=["Code_Camion"])
    else:
        agg = affectations.groupby("Code_Camion", as_index=False).agg(
            Poids_Charge_kg=("Poids_kg", "sum"),
            Volume_Charge_m3=("Volume_m3", "sum"),
            Palettes_Chargees=("Palettes", "sum"),
            Valeur_Transportee_DH=("Valeur_DH", "sum"),
            Nb_Lignes=("Code_Produit", "count"),
            Quantite_Chargee=("Quantite_Chargee", "sum"),
        )

    kpi = camions.merge(agg, on="Code_Camion", how="left")
    fill_zero_cols = ["Poids_Charge_kg", "Volume_Charge_m3", "Palettes_Chargees", "Valeur_Transportee_DH", "Nb_Lignes", "Quantite_Chargee"]
    for col in fill_zero_cols:
        kpi[col] = kpi[col].fillna(0)

    kpi["Poids_Charge_kg"] = kpi["Poids_Charge_kg"].round(2)
    kpi["Volume_Charge_m3"] = kpi["Volume_Charge_m3"].round(3)
    kpi["Palettes_Chargees"] = kpi["Palettes_Chargees"].round(2)
    kpi["Valeur_Transportee_DH"] = kpi["Valeur_Transportee_DH"].round(0).astype("Int64")
    kpi["Nb_Lignes"] = kpi["Nb_Lignes"].round(0).astype("Int64")
    kpi["Quantite_Chargee"] = kpi["Quantite_Chargee"].round(0).astype("Int64")

    kpi["Taux_Remplissage_Poids_%"] = np.where(kpi["Capacite_Poids_kg"] > 0, kpi["Poids_Charge_kg"] / kpi["Capacite_Poids_kg"] * 100, 0).round(2)
    kpi["Taux_Remplissage_Volume_%"] = np.where(kpi["Capacite_Volume_m3"] > 0, kpi["Volume_Charge_m3"] / kpi["Capacite_Volume_m3"] * 100, 0).round(2)
    kpi["Taux_Remplissage_Palettes_%"] = np.where(kpi["Capacite_Palettes"] > 0, kpi["Palettes_Chargees"] / kpi["Capacite_Palettes"] * 100, 0).round(2)
    kpi["Poids_Restant_kg"] = (kpi["Capacite_Poids_kg"] - kpi["Poids_Charge_kg"]).round(2)
    kpi["Volume_Restant_m3"] = (kpi["Capacite_Volume_m3"] - kpi["Volume_Charge_m3"]).round(3)
    kpi["Palettes_Restantes"] = (kpi["Capacite_Palettes"] - kpi["Palettes_Chargees"]).round(2)
    kpi["Taux_Utilisation_Moyen_%"] = kpi[["Taux_Remplissage_Poids_%", "Taux_Remplissage_Volume_%", "Taux_Remplissage_Palettes_%"]].mean(axis=1).round(2)

    overloaded = kpi[(kpi["Poids_Restant_kg"] < -FLOAT_TOLERANCE) | (kpi["Volume_Restant_m3"] < -FLOAT_TOLERANCE) | (kpi["Palettes_Restantes"] < -FLOAT_TOLERANCE)]
    detail = "Aucun camion surcharge."
    if len(overloaded):
        detail = "; ".join(
            f"{r.Code_Camion}: poids {r.Poids_Charge_kg}/{r.Capacite_Poids_kg}, volume {r.Volume_Charge_m3}/{r.Capacite_Volume_m3}, palettes {r.Palettes_Chargees}/{r.Capacite_Palettes}"
            for r in overloaded.itertuples()
        )
    add_audit(audit_rows, fichier, "Camions surcharges", len(overloaded), detail)

    if not old_kpi_camions.empty and "Code_Camion" in old_kpi_camions.columns:
        old = old_kpi_camions[[c for c in ["Code_Camion", "Poids_Charge_kg", "Volume_Charge_m3", "Palettes_Chargees", "Valeur_Transportee_DH"] if c in old_kpi_camions.columns]].copy()
        old["Code_Camion"] = clean_text_series(old["Code_Camion"]).str.upper()
        comp = old.merge(kpi[["Code_Camion", "Poids_Charge_kg", "Volume_Charge_m3", "Palettes_Chargees", "Valeur_Transportee_DH"]], on="Code_Camion", suffixes=("_old", "_new"), how="outer")
        for metric in ["Poids_Charge_kg", "Volume_Charge_m3", "Palettes_Chargees", "Valeur_Transportee_DH"]:
            if f"{metric}_old" in comp.columns:
                diff_count = int((pd.to_numeric(comp[f"{metric}_old"], errors="coerce").fillna(-999999) - pd.to_numeric(comp[f"{metric}_new"], errors="coerce").fillna(-999999)).abs().gt(FLOAT_TOLERANCE).sum())
                add_audit(audit_rows, fichier, f"Comparaison ancien KPI vs recalcul {metric}", diff_count, "Les KPI camions sont recalcules depuis affectations_clean.csv.")

    return kpi[
        [
            "Code_Camion",
            "Type_Camion",
            "Capacite_Poids_kg",
            "Capacite_Volume_m3",
            "Capacite_Palettes",
            "Cout_Utilisation_DH",
            "Poids_Charge_kg",
            "Volume_Charge_m3",
            "Palettes_Chargees",
            "Valeur_Transportee_DH",
            "Nb_Lignes",
            "Quantite_Chargee",
            "Taux_Remplissage_Poids_%",
            "Taux_Remplissage_Volume_%",
            "Taux_Remplissage_Palettes_%",
            "Poids_Restant_kg",
            "Volume_Restant_m3",
            "Palettes_Restantes",
            "Taux_Utilisation_Moyen_%",
        ]
    ]


def compute_produits_non_charges(produits: pd.DataFrame, affectations: pd.DataFrame) -> pd.DataFrame:
    if affectations.empty:
        charged = pd.DataFrame({"Code_Produit": produits["Code_Produit"], "Quantite_Chargee": 0})
    else:
        charged = affectations.groupby("Code_Produit", as_index=False)["Quantite_Chargee"].sum()
    result = produits.merge(charged, on="Code_Produit", how="left")
    result["Quantite_Chargee"] = result["Quantite_Chargee"].fillna(0).round(0).astype("Int64")
    result["Quantite_Non_Chargee"] = (result["Quantite_Disponible"] - result["Quantite_Chargee"]).clip(lower=0).astype("Int64")
    result["Valeur_Non_Chargee_DH"] = (result["Quantite_Non_Chargee"].astype(float) * result["Valeur_DH"].astype(float)).round(0).astype("Int64")
    result = result[result["Quantite_Non_Chargee"] > 0].copy()
    return result[
        [
            "Code_Produit",
            "Designation",
            "Categorie",
            "Poids_kg",
            "Volume_m3",
            "Valeur_DH",
            "Quantite_Disponible",
            "Quantite_Chargee",
            "Quantite_Non_Chargee",
            "Valeur_Non_Chargee_DH",
            "Palettes_Unitaires",
            "Priorite",
            "Fragile",
        ]
    ].sort_values(["Priorite", "Valeur_Non_Chargee_DH"], ascending=[False, False]).reset_index(drop=True)


def compute_kpi_global(
    produits: pd.DataFrame,
    camions: pd.DataFrame,
    affectations: pd.DataFrame,
    kpi_camions: pd.DataFrame,
    old_kpi_global: pd.DataFrame,
    audit_rows: List[Dict],
) -> pd.DataFrame:
    fichier = "kpi_global"
    total_value_available = float((produits["Valeur_DH"].astype(float) * produits["Quantite_Disponible"].astype(float)).sum())
    total_qty_available = int(produits["Quantite_Disponible"].sum())
    total_value_loaded = float(affectations["Valeur_DH"].sum()) if not affectations.empty else 0.0
    total_qty_loaded = int(affectations["Quantite_Chargee"].sum()) if not affectations.empty else 0
    total_weight = float(kpi_camions["Poids_Charge_kg"].sum())
    total_volume = float(kpi_camions["Volume_Charge_m3"].sum())

    method = "optimisation_exacte"
    if not affectations.empty and "Methode" in affectations.columns and len(affectations["Methode"].dropna()) > 0:
        method = str(affectations["Methode"].mode().iloc[0])

    kpi = pd.DataFrame(
        [
            {
                "Methode": method,
                "Valeur_Totale_Transportee_DH": round(total_value_loaded, 0),
                "Valeur_Totale_Disponible_DH": round(total_value_available, 0),
                "Taux_Satisfaction_Valeur_%": round(total_value_loaded / total_value_available * 100, 2) if total_value_available else 0,
                "Quantite_Totale_Chargee": total_qty_loaded,
                "Quantite_Totale_Disponible": total_qty_available,
                "Taux_Satisfaction_Quantite_%": round(total_qty_loaded / total_qty_available * 100, 2) if total_qty_available else 0,
                "Nombre_Camions_Utilises": int((kpi_camions["Quantite_Chargee"] > 0).sum()),
                "Nombre_Camions_Disponibles": int(len(camions)),
                "Taux_Moyen_Remplissage_Poids_%": round(float(kpi_camions["Taux_Remplissage_Poids_%"].mean()), 2) if len(kpi_camions) else 0,
                "Taux_Moyen_Remplissage_Volume_%": round(float(kpi_camions["Taux_Remplissage_Volume_%"].mean()), 2) if len(kpi_camions) else 0,
                "Taux_Moyen_Remplissage_Palettes_%": round(float(kpi_camions["Taux_Remplissage_Palettes_%"].mean()), 2) if len(kpi_camions) else 0,
                "Valeur_Par_kg_DH": round(total_value_loaded / total_weight, 2) if total_weight else 0,
                "Valeur_Par_m3_DH": round(total_value_loaded / total_volume, 2) if total_volume else 0,
                "Temps_Execution_s": 0.0,
            }
        ]
    )
    int_cols = ["Valeur_Totale_Transportee_DH", "Valeur_Totale_Disponible_DH", "Quantite_Totale_Chargee", "Quantite_Totale_Disponible", "Nombre_Camions_Utilises", "Nombre_Camions_Disponibles"]
    for col in int_cols:
        kpi[col] = kpi[col].round(0).astype("Int64")

    if not old_kpi_global.empty:
        numeric_cols = [c for c in kpi.columns if c in old_kpi_global.columns and c != "Methode"]
        mismatch = 0
        for col in numeric_cols:
            old_value = pd.to_numeric(old_kpi_global[col], errors="coerce").iloc[0] if len(old_kpi_global) else np.nan
            new_value = pd.to_numeric(kpi[col], errors="coerce").iloc[0]
            if pd.notna(old_value) and abs(old_value - new_value) > 0.01:
                mismatch += 1
        add_audit(audit_rows, fichier, "Comparaison ancien KPI global vs recalcul", mismatch, "Les KPI globaux sont recalcules depuis produits_clean, camions_clean et affectations_clean.")

    return kpi


def clean_comparison(df: pd.DataFrame, audit_rows: List[Dict]) -> pd.DataFrame:
    fichier = "comparaison_methodes"
    if df.empty:
        return df
    out = df.copy()
    if "Methode" in out.columns:
        out["Methode"] = clean_text_series(out["Methode"])
    for col in out.columns:
        if col != "Methode":
            old = out[col].copy()
            out[col] = to_numeric(out[col]).round(3)
            add_audit(audit_rows, fichier, f"Conversion numerique {col}", count_changed(old, out[col], tol=1e-3), "Colonne numerique nettoyee pour Power BI.")
    return out


# -----------------------------------------------------------------------------
# Rapport d'audit et dictionnaire
# -----------------------------------------------------------------------------
def build_data_dictionary() -> pd.DataFrame:
    rows = [
        ("produits_clean", "Code_Produit", "Texte", "Identifiant unique du produit."),
        ("produits_clean", "Designation", "Texte", "Nom du produit nettoye."),
        ("produits_clean", "Categorie", "Texte", "Famille logistique du produit."),
        ("produits_clean", "Poids_kg", "Decimal", "Poids unitaire en kilogrammes."),
        ("produits_clean", "Volume_m3", "Decimal", "Volume unitaire en metres cubes."),
        ("produits_clean", "Valeur_DH", "Entier", "Valeur unitaire du produit en dirhams."),
        ("produits_clean", "Quantite_Disponible", "Entier", "Stock disponible avant chargement."),
        ("produits_clean", "Palettes_Unitaires", "Decimal", "Nombre de palettes consommees par unite."),
        ("produits_clean", "Priorite", "Entier 1-5", "Priorite logistique du produit."),
        ("produits_clean", "Fragile", "Oui/Non", "Produit fragile ou non."),
        ("camions_clean", "Code_Camion", "Texte", "Identifiant unique du camion."),
        ("camions_clean", "Type_Camion", "Texte", "Designation du type de camion."),
        ("camions_clean", "Capacite_Poids_kg", "Decimal", "Capacite maximale en poids."),
        ("camions_clean", "Capacite_Volume_m3", "Decimal", "Capacite maximale en volume."),
        ("camions_clean", "Capacite_Palettes", "Decimal", "Capacite maximale en palettes."),
        ("camions_clean", "Cout_Utilisation_DH", "Entier", "Cout fixe d'utilisation du camion."),
        ("affectations_clean", "Code_Camion", "Texte", "Cle etrangere vers camions_clean."),
        ("affectations_clean", "Code_Produit", "Texte", "Cle etrangere vers produits_clean."),
        ("affectations_clean", "Quantite_Chargee", "Entier", "Nombre d'unites chargees dans le camion."),
        ("affectations_clean", "Poids_kg", "Decimal", "Poids total recalcule = quantite x poids unitaire."),
        ("affectations_clean", "Volume_m3", "Decimal", "Volume total recalcule = quantite x volume unitaire."),
        ("affectations_clean", "Palettes", "Decimal", "Palettes recalculees et arrondies a 2 decimales."),
        ("affectations_clean", "Valeur_DH", "Entier", "Valeur totale recalculee = quantite x valeur unitaire."),
        ("kpi_camions_clean", "Taux_Remplissage_Poids_%", "Decimal", "Poids_Charge_kg / Capacite_Poids_kg x 100."),
        ("kpi_camions_clean", "Taux_Remplissage_Volume_%", "Decimal", "Volume_Charge_m3 / Capacite_Volume_m3 x 100."),
        ("kpi_camions_clean", "Taux_Remplissage_Palettes_%", "Decimal", "Palettes_Chargees / Capacite_Palettes x 100."),
    ]
    return pd.DataFrame(rows, columns=["Table", "Colonne", "Type_Recommande", "Description"])


def write_audit_markdown(audit_df: pd.DataFrame, output_path: Path, kpi_camions: pd.DataFrame) -> None:
    surcharge = kpi_camions[
        (kpi_camions["Poids_Restant_kg"] < -FLOAT_TOLERANCE)
        | (kpi_camions["Volume_Restant_m3"] < -FLOAT_TOLERANCE)
        | (kpi_camions["Palettes_Restantes"] < -FLOAT_TOLERANCE)
    ]
    lines = []
    lines.append("# Rapport d'audit des donnees TMS\n")
    lines.append("## Synthese\n")
    lines.append(f"- Nombre total de controles : {len(audit_df)}\n")
    lines.append(f"- Nombre de controles avec corrections/incoherences : {int((audit_df['Nombre_Lignes_Concernees'] > 0).sum())}\n")
    lines.append(f"- Nombre de camions surcharges : {len(surcharge)}\n")
    lines.append("\n## Details des controles\n")
    lines.append(audit_df.to_markdown(index=False))
    if len(surcharge):
        lines.append("\n\n## Camions surcharges detectes\n")
        lines.append(surcharge[["Code_Camion", "Poids_Restant_kg", "Volume_Restant_m3", "Palettes_Restantes"]].to_markdown(index=False))
    else:
        lines.append("\n\n## Camions surcharges detectes\nAucun camion surcharge apres recalcul des KPI.\n")
    output_path.write_text("\n".join(lines), encoding="utf-8")


def write_powerbi_schema(output_path: Path) -> None:
    text = """# Schema Power BI recommande

## Tables a importer
- `produits_clean.csv`
- `camions_clean.csv`
- `affectations_clean.csv`
- `kpi_camions_clean.csv`
- `kpi_global_clean.csv`
- `produits_non_charges_clean.csv`

## Relations conseillees
1. `produits_clean[Code_Produit]` 1 -> * `affectations_clean[Code_Produit]`
2. `camions_clean[Code_Camion]` 1 -> * `affectations_clean[Code_Camion]`
3. `camions_clean[Code_Camion]` 1 -> 1 `kpi_camions_clean[Code_Camion]`

## Types de donnees Power BI
- Codes (`Code_Produit`, `Code_Camion`) : Texte
- Quantites et couts : Nombre entier
- Poids, volumes, palettes, taux : Nombre decimal
- `Fragile` : Texte avec valeurs strictes `Oui` / `Non`

## Remarques importantes
- Les colonnes `Poids_kg`, `Volume_m3`, `Palettes` et `Valeur_DH` de `affectations_clean.csv` sont recalculees depuis `produits_clean.csv`.
- Les KPI de `kpi_camions_clean.csv` sont recalcules depuis `affectations_clean.csv` et `camions_clean.csv`.
- La colonne `Unite_ID` a ete supprimee car elle etait vide/non utile pour le modele.
"""
    output_path.write_text(text, encoding="utf-8")


# -----------------------------------------------------------------------------
# Pipeline principal
# -----------------------------------------------------------------------------
def run_pipeline(input_dir: Path, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    audit_rows: List[Dict] = []

    produits_raw = read_csv_safe(input_dir / PRODUCT_FILE, dtype={"Code_Produit": "string"})
    camions_raw = read_csv_safe(input_dir / TRUCK_FILE, dtype={"Code_Camion": "string"})
    affectations_raw = read_csv_safe(input_dir / ASSIGNMENT_FILE, dtype={"Code_Camion": "string", "Code_Produit": "string"})
    kpi_camions_raw = read_csv_safe(input_dir / KPI_TRUCK_FILE, dtype={"Code_Camion": "string"})
    kpi_global_raw = read_csv_safe(input_dir / KPI_GLOBAL_FILE)
    comparaison_raw = read_csv_safe(input_dir / COMPARISON_FILE)

    camions = clean_camions(camions_raw, audit_rows)
    produits = clean_produits(produits_raw, audit_rows)
    affectations = clean_affectations(affectations_raw, produits, camions, audit_rows)
    kpi_camions = compute_kpi_camions(affectations, camions, kpi_camions_raw, audit_rows)
    produits_non_charges = compute_produits_non_charges(produits, affectations)
    kpi_global = compute_kpi_global(produits, camions, affectations, kpi_camions, kpi_global_raw, audit_rows)
    comparaison = clean_comparison(comparaison_raw, audit_rows)

    audit_df = pd.DataFrame(audit_rows)
    data_dictionary = build_data_dictionary()

    # Export fichiers nettoyes
    save_csv(camions, output_dir / "camions_clean.csv")
    save_csv(produits, output_dir / "produits_clean.csv")
    save_csv(affectations, output_dir / "affectations_clean.csv")
    save_csv(kpi_camions, output_dir / "kpi_camions_clean.csv")
    save_csv(kpi_global, output_dir / "kpi_global_clean.csv")
    save_csv(produits_non_charges, output_dir / "produits_non_charges_clean.csv")
    if not comparaison.empty:
        save_csv(comparaison, output_dir / "comparaison_methodes_clean.csv")
    save_csv(audit_df, output_dir / "audit_qualite_donnees.csv")
    save_csv(data_dictionary, output_dir / "dictionnaire_donnees_clean.csv")

    # Export markdown utiles
    write_audit_markdown(audit_df, output_dir / "rapport_audit_donnees.md", kpi_camions)
    write_powerbi_schema(output_dir / "schema_powerbi.md")

    # Les exports principaux sont des CSV afin de rester compatibles avec Python et Power BI.

    print(json.dumps({
        "output_dir": str(output_dir),
        "files_created": sorted([p.name for p in output_dir.iterdir()]),
        "audit_rows": len(audit_df),
        "issues_or_corrections": int((audit_df["Nombre_Lignes_Concernees"] > 0).sum()),
    }, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Nettoyage et audit des donnees TMS.")
    parser.add_argument("--input_dir", type=Path, default=Path("."), help="Dossier contenant les CSV sources.")
    parser.add_argument("--output_dir", type=Path, default=Path("clean_output"), help="Dossier de sortie des fichiers nettoyes.")
    args = parser.parse_args()
    run_pipeline(args.input_dir, args.output_dir)


if __name__ == "__main__":
    main()
