# Données TMS nettoyées — Projet Knapsack Camions

Ce dossier contient les données retraitées pour être cohérentes avec Python, Streamlit et Power BI.

## Fichiers nettoyés

- `produits_clean.csv` : catalogue produits propre.
- `camions_clean.csv` : capacités des camions propres.
- `affectations_clean.csv` : affectations produits-camions recalculées.
- `kpi_camions_clean.csv` : KPI par camion recalculés.
- `kpi_global_clean.csv` : KPI global recalculé.
- `produits_non_charges_clean.csv` : produits restants recalculés.
- `comparaison_methodes_clean.csv` : comparaison des méthodes nettoyée.
- `audit_qualite_donnees.csv` : audit structuré des corrections.
- `rapport_audit_donnees.md` : rapport d'audit lisible.
- `dictionnaire_donnees_clean.csv` : dictionnaire des colonnes.
- `schema_powerbi.md` : modèle de relations Power BI.
- `mesures_dax_clean.txt` : mesures DAX prêtes à copier.

## Points corrigés

- Suppression de la colonne vide `Unite_ID` dans les affectations.
- Validation stricte de `Fragile` en `Oui` / `Non`.
- Conversion de `Priorite` en entier de 1 à 5.
- Nettoyage des désignations produits.
- Recalcul de `Poids_kg`, `Volume_m3`, `Valeur_DH` et `Palettes` dans `affectations_clean.csv`.
- Recalcul des taux de remplissage dans `kpi_camions_clean.csv`.
- Vérification des surcharges camion : aucune surcharge détectée après recalcul.

## Exécution du script

Copier les CSV sources dans un dossier, puis exécuter :

```bash
pip install pandas numpy
python clean_tms_data.py --input_dir ./dossier_sources --output_dir ./clean_output
```

## Import dans Power BI

1. Ouvrir Power BI Desktop.
2. Importer les fichiers `*_clean.csv`.
3. Vérifier que les codes sont en type Texte.
4. Créer les relations :
   - `produits_clean[Code_Produit]` vers `affectations_clean[Code_Produit]`.
   - `camions_clean[Code_Camion]` vers `affectations_clean[Code_Camion]`.
   - `camions_clean[Code_Camion]` vers `kpi_camions_clean[Code_Camion]`.
5. Copier les mesures depuis `mesures_dax_clean.txt`.
