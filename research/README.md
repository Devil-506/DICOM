# PneumoniaMNIST · Étude de classification

**Objectif.** Reproduire une classification binaire sur un jeu public de radiographies thoraciques pédiatriques. La cible est l’étiquette du jeu de données. La classe « normal » ne garantit pas l’absence de maladie. Le modèle ne traite aucun fichier importé.

## Données et protocole

- Les [données MedMNIST](https://medmnist.com/) de Yang et al. ([Scientific Data, 2023](https://doi.org/10.1038/s41597-022-01721-8)) dérivent des images de [Kermany et al., 2018](https://doi.org/10.1016/j.cell.2018.02.010). PneumoniaMNIST est distribué sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Les images sont recadrées, réduites à 224 × 224 et fournies en niveaux de gris. Ce sont des images de référence, sans en-tête DICOM.
- Les trois fichiers Parquet proviennent du [miroir adrianrm](https://huggingface.co/datasets/adrianrm/pneumoniamnist/tree/773fc92acdd0f62b48ca283b378aa93d54618f5c). Le script vérifie leur empreinte SHA-256 avant de les lire. Les images restent locales.
- L’audit des pixels décodés a trouvé huit empreintes communes entre entraînement et validation, aucune entre entraînement et test ou validation et test. Après un premier essai, les doublons internes à l’entraînement et les recoupements avec la validation ont été retirés de l’entraînement, soit 26 lignes au total. Le même protocole a été relancé. Le premier essai avait donné une AUC de 0,921 au test. Le test a donc été consulté deux fois. Aucun réglage n’a été choisi sur son score.
- Chaque carré de 8 × 8 pixels est remplacé par sa moyenne, divisée par 255. Une régression logistique pondérée par classe apprend 784 coefficients sur 4 682 images. Le seuil maximise l’exactitude équilibrée sur les 524 images de validation, par pas de 0,01. À égalité, le seuil le plus proche de 0,50 est retenu.
- Les 624 lignes de test sont conservées pour respecter le découpage publié. Elles correspondent à 621 images distinctes. Sans identifiants de patients, il est impossible de certifier une séparation par personne.

## Résultats au seuil de 0,43

| Référence | Prédit normal | Prédit pneumonie |
| --- | ---: | ---: |
| Normal | 155 | 79 |
| Pneumonie | 10 | 380 |

La sensibilité atteint **97,4 %** et la spécificité **66,2 %**. L’exactitude équilibrée passe de 95,4 % en validation à **81,8 %** au test. Une image normale sur trois déclenche donc une fausse alerte. L’AUC ROC atteint **0,920** (intervalle empirique à 95 % de 0,894 à 0,943, 1 000 rééchantillonnages des lignes, graine 42). Les répétitions et les dépendances possibles entre images limitent l’interprétation de cet intervalle.

Le score est un indice de classement. Il n’est pas calibré pour une population clinique. Le jeu ne permet pas d’écarter des effets liés au matériel, au protocole ou au prétraitement. Aucune validation externe, prospective ou par sous-groupe clinique n’a été réalisée.

## Reproduction

Depuis la racine, dans un environnement Python 3.12, installer les dépendances et reproduire les mesures. Le téléchargement représente environ 134 Mo. Le script remplace les fichiers de résultats locaux.

```sh
python -m pip install -r requirements-viewer.txt
python pneumonia.py reproduce
python -m unittest test_pneumonia viewer_checks
```

Pour recréer la figure du README à partir des mesures, lancer `python research/plot.py`.

Les [poids](weights.json) sont des coefficients numériques en JSON. Le [rapport](metrics.json) inclut 99 seuils exploratoires, les effectifs et les empreintes. [Code d’entraînement](../pneumonia.py). Les résultats sont issus d’une exécution avec scikit-learn 1.8.0. Développement assisté par IA.
