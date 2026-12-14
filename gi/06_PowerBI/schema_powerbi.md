# Schema Power BI recommande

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
