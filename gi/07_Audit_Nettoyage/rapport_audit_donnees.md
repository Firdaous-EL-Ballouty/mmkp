# Rapport d'audit des donnees TMS

## Synthese

- Nombre total de controles : 39

- Nombre de controles avec corrections/incoherences : 1

- Nombre de camions surcharges : 0


## Details des controles

| Fichier              | Controle                                                 |   Nombre_Lignes_Concernees | Details                                                                                     |
|:---------------------|:---------------------------------------------------------|---------------------------:|:--------------------------------------------------------------------------------------------|
| camions              | Conversion numerique Capacite_Poids_kg                   |                          0 | Capacites converties en nombres decimaux propres.                                           |
| camions              | Conversion numerique Capacite_Volume_m3                  |                          0 | Capacites converties en nombres decimaux propres.                                           |
| camions              | Conversion numerique Capacite_Palettes                   |                          0 | Capacites converties en nombres decimaux propres.                                           |
| camions              | Conversion Cout_Utilisation_DH en entier                 |                          0 | Cout d'utilisation force en entier.                                                         |
| camions              | Codes camions dupliques                                  |                          0 | Chaque Code_Camion doit etre unique.                                                        |
| camions              | Capacites non positives                                  |                          0 | Une capacite doit etre strictement positive.                                                |
| produits             | Nettoyage Designation                                    |                          0 | Espaces inutiles supprimes.                                                                 |
| produits             | Conversion Priorite 1-5                                  |                          0 | Priorite convertie en entier et bornee entre 1 et 5.                                        |
| produits             | Validation Fragile Oui/Non                               |                          0 | Valeurs invalides remplacees par Non : 0.                                                   |
| produits             | Codes produits dupliques                                 |                          0 | Chaque Code_Produit doit etre unique.                                                       |
| produits             | Valeurs numeriques incoherentes                          |                          0 | Poids/volume doivent etre positifs ; valeur, quantite et palettes doivent etre >= 0.        |
| affectations         | Suppression colonne Unite_ID                             |                         32 | Colonne vide/non utile supprimee.                                                           |
| affectations         | Camions inconnus                                         |                          0 | Lignes affectees a un camion absent de camions_clean.csv.                                   |
| affectations         | Produits inconnus                                        |                          0 | Lignes affectees a un produit absent de produits_clean.csv.                                 |
| affectations         | Recalcul Poids_kg                                        |                          0 | Poids_kg = Quantite_Chargee x Poids unitaire produit.                                       |
| affectations         | Recalcul Volume_m3                                       |                          0 | Volume_m3 = Quantite_Chargee x Volume unitaire produit.                                     |
| affectations         | Recalcul Valeur_DH                                       |                          0 | Valeur_DH = Quantite_Chargee x Valeur unitaire produit.                                     |
| affectations         | Arrondi Palettes                                         |                          0 | Palettes arrondies a 2 decimales.                                                           |
| affectations         | Produits charges au-dessus du stock                      |                          0 | Aucun depassement de stock.                                                                 |
| kpi_camions          | Camions surcharges                                       |                          0 | Aucun camion surcharge.                                                                     |
| kpi_camions          | Comparaison ancien KPI vs recalcul Poids_Charge_kg       |                          0 | Les KPI camions sont recalcules depuis affectations_clean.csv.                              |
| kpi_camions          | Comparaison ancien KPI vs recalcul Volume_Charge_m3      |                          0 | Les KPI camions sont recalcules depuis affectations_clean.csv.                              |
| kpi_camions          | Comparaison ancien KPI vs recalcul Palettes_Chargees     |                          0 | Les KPI camions sont recalcules depuis affectations_clean.csv.                              |
| kpi_camions          | Comparaison ancien KPI vs recalcul Valeur_Transportee_DH |                          0 | Les KPI camions sont recalcules depuis affectations_clean.csv.                              |
| kpi_global           | Comparaison ancien KPI global vs recalcul                |                          0 | Les KPI globaux sont recalcules depuis produits_clean, camions_clean et affectations_clean. |
| comparaison_methodes | Conversion numerique Valeur_Totale_Transportee_DH        |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Valeur_Totale_Disponible_DH         |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Taux_Satisfaction_Valeur_%          |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Quantite_Totale_Chargee             |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Quantite_Totale_Disponible          |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Taux_Satisfaction_Quantite_%        |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Nombre_Camions_Utilises             |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Nombre_Camions_Disponibles          |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Taux_Moyen_Remplissage_Poids_%      |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Taux_Moyen_Remplissage_Volume_%     |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Taux_Moyen_Remplissage_Palettes_%   |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Valeur_Par_kg_DH                    |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Valeur_Par_m3_DH                    |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |
| comparaison_methodes | Conversion numerique Temps_Execution_s                   |                          0 | Colonne numerique nettoyee pour Power BI.                                                   |


## Camions surcharges detectes
Aucun camion surcharge apres recalcul des KPI.
