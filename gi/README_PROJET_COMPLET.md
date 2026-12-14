# Projet complet — Chargement optimal de camions par Knapsack multidimensionnel

Ce dossier regroupe la totalité du livrable : rapport, code, données, données nettoyées, KPI, fichiers Power BI, audit de données et figures.

## Structure

- `01_Rapport/` : rapport final en Word et PDF.
- `02_Code_Dashboard/` : application Streamlit `app.py`, script de nettoyage `clean_tms_data.py`, guide d'exécution.
- `03_Donnees_Sources/` : données initiales/originales.
- `04_Donnees_Clean_PowerBI/` : fichiers CSV nettoyés, cohérents et prêts pour Python/Power BI.
- `05_Resultats_Exemple/` : résultats d'exemple et comparaison des méthodes.
- `06_PowerBI/` : mesures DAX et schéma relationnel recommandé.
- `07_Audit_Nettoyage/` : rapport d'audit, anomalies/corrections et guide de nettoyage.
- `08_Figures/` : graphiques utilisés dans le rapport.
- `09_Cours_et_Sujet/` : cours fourni et capture du sujet.

## Données à privilégier

Pour Python, Streamlit et Power BI, utiliser en priorité les fichiers du dossier :
`04_Donnees_Clean_PowerBI/`

## Exécution du dashboard

Ouvrir un terminal dans `02_Code_Dashboard/`, puis exécuter :

```bash
pip install pandas numpy streamlit plotly openpyxl pulp
streamlit run app.py
```

## Power BI

Importer les fichiers `_clean.csv` depuis `04_Donnees_Clean_PowerBI/`, puis appliquer les relations et mesures DAX disponibles dans `06_PowerBI/`.
