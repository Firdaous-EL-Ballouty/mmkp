# Projet — Chargement optimal de camions par Knapsack multidimensionnel

## 1. Objectif
Ce projet permet d'optimiser le chargement de plusieurs camions à partir d'une liste de produits disponibles. Chaque produit possède un poids, un volume, une valeur, une quantité disponible, une priorité et une occupation palette. Chaque camion possède des capacités maximales en poids, volume et palettes.

L'objectif est de maximiser la valeur totale transportée tout en respectant les contraintes physiques des camions.

## 2. Contenu du dossier
- `rapport_knapsack_camions.docx` : rapport complet prêt pour Word.
- `app.py` : dashboard Streamlit interactif.
- `produits.csv` : jeu de données produits.
- `camions.csv` : jeu de données camions.
- `affectations_exemple.csv` : affectation obtenue dans l'étude de cas.
- `kpi_global_exemple.csv` : KPI globaux.
- `kpi_camions_exemple.csv` : KPI par camion.
- `produits_non_charges_exemple.csv` : produits non chargés.
- `comparaison_methodes_exemple.csv` : comparaison méthode manuelle, gloutonne, gloutonne améliorée, exacte.
- `mesures_dax_powerbi.txt` : mesures DAX pour Power BI.

## 3. Installation Python
Dans un terminal, exécuter :

```bash
pip install pandas numpy streamlit plotly openpyxl pulp
```

## 4. Lancer le dashboard
Dans le dossier du projet :

```bash
streamlit run app.py
```

## 5. Utilisation du dashboard
1. Ouvrir la page `Données` pour vérifier ou importer `produits.csv` et `camions.csv`.
2. Aller à la page `Optimisation`.
3. Choisir la méthode :
   - Méthode manuelle simulée
   - Gloutonne simple
   - Gloutonne améliorée
   - Optimisation exacte
4. Cliquer sur `Lancer l'optimisation`.
5. Consulter les pages `KPI` et `Visualisations`.
6. Exporter les résultats dans la page `Export & Power BI`.

## 6. Intégration Power BI
Importer les fichiers CSV générés :
- produits.csv
- camions.csv
- affectations.csv
- kpi_global.csv
- kpi_camions.csv
- produits_non_charges.csv

Relations recommandées :
- produits[Code_Produit] → affectations[Code_Produit]
- camions[Code_Camion] → affectations[Code_Camion]

## 7. Remarque importante
L'optimisation exacte utilise PuLP. Si PuLP n'est pas installé, le dashboard bascule automatiquement vers la méthode gloutonne améliorée et affiche un message d'avertissement.
