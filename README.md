# Imagerie médicale · Visionneuse DICOM et classification de radiographies

[← Portfolio biomédical / Biomedical engineering portfolio](https://github.com/Devil-506/ai_chatbot_frontend/blob/main/PORTFOLIO.md)

[**Essayer le laboratoire de seuils**](https://ai-chatbot-frontend-bay.vercel.app/labs/seuil.html) · [Essayer le scanner](https://ai-chatbot-frontend-bay.vercel.app/labs/scanner.html) · [Protocole, résultats et limites](research/README.md) · [Code du modèle](pneumonia.py)

La visionneuse propose deux expériences indépendantes.

- **Radiographies pédiatriques.** Une régression logistique distingue les étiquettes « normal » et « pneumonie » sur PneumoniaMNIST. Le modèle a manqué 10 des 390 images positives et produit 79 fausses alertes sur 234 images normales. On peut examiner ces erreurs dans la visionneuse locale.
- **Scanner.** Réglez le centre et la largeur de la fenêtre sur un objet synthétique ou une coupe CT DICOM monochrome non compressée de 16 bits. Le modèle de radiographie est désactivé pour les imports.

![Sensibilité et spécificité selon le seuil de classification](research/thresholds.png)

Prototype pédagogique sans validation clinique. N’utilisez aucune donnée personnelle et ne prenez aucune décision médicale à partir de ces résultats.

## Lancer la visionneuse locale

Avec Python 3.12 dans un environnement virtuel actif, exécuter ces commandes depuis la racine du dépôt.

```sh
python -m pip install -r requirements-viewer.txt
python pneumonia.py samples
python -m streamlit run viewer.py --server.address 127.0.0.1 --server.maxUploadSize 10
```

La deuxième commande télécharge environ 15 Mo de données publiques. Elle est facultative pour le scanner et les statistiques agrégées. La visionneuse utilise les poids enregistrés pour calculer les scores des 624 images de test vérifiées. Elle ne transmet pas les fichiers locaux à un service de prédiction. Gardez le serveur sur la boucle locale.

## Travaux pratiques de tomodensitométrie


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
