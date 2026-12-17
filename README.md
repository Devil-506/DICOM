# Imagerie médicale · Traitement de coupes DICOM en Python

Comment faire apparaître de faibles écarts de densité sur une coupe de scanner ? Cette série de travaux pratiques explore la conversion en unités Hounsfield (HU), le fenêtrage et la mesure de régions d’intérêt (ROI).

![Même objet synthétique avec trois fenêtres de contraste](fenetrage.png)

Dans le disque central, les inserts à 25 et 60 HU se distinguent mieux avec la fenêtre de largeur 160 HU. En contrepartie, les valeurs inférieures à −40 HU apparaissent toutes en noir. Le fenêtrage modifie l’affichage. Les mesures utilisent les valeurs en HU avant écrêtage.

## Reproduire la figure sans données médicales

Depuis la racine du dépôt, avec Python 3.12 et un environnement virtuel actif, exécuter les commandes suivantes.

```bash
python -m pip install -r requirements.txt
python demo.py
python -m unittest -v
```

Le script [demo.py](demo.py) génère un objet numérique et écrit la figure dans `fenetrage.png`. Les tests couvrent notamment les pixels non signés, les images uniformes et les fenêtres invalides.

## Explorer les scripts interactifs

Utiliser une session graphique avec Tkinter et un dossier local de coupes TDM monochromes de même taille, synthétiques ou anonymisées. Les fichiers sont triés par nom. Vérifier leur ordre avant toute comparaison.

| Script | Fonction |
| --- | --- |
| [TDM1.py](TDM1.py) | Afficher un aperçu et lire les métadonnées d’une coupe. |
| [TDM2.py](TDM2.py) | Convertir les pixels selon la pente et l’ordonnée à l’origine, puis comparer les images avant et après fenêtrage. |
| [TDM3_3-ROIS.py](TDM3_3-ROIS.py) et [TDM3_7-ROIS.py](TDM3_7-ROIS.py) | Tracer trois ou sept régions à la souris, puis comparer leurs moyennes avec celles des régions symétriques. |

Par exemple, lancer `python TDM2.py` puis choisir le dossier. Les scripts ROI écrivent les résultats dans `moyennes_roi_symetries.txt`. Sauvegarder ce fichier avant de répéter une mesure.

Ces exercices utilisent un modèle simplifié de fenêtrage. La symétrie géométrique ne garantit aucune correspondance anatomique. Usage pédagogique uniquement. Ne jamais publier de données de patients.
