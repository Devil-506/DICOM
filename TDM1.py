#manipulation des images dicom
import os
import easygui
import matplotlib.pyplot as plt
import pydicom
############################### Fonction 1: ouvrir un dossier
def ouvrir_dossier():
    # Ouvrir la fenêtre de dialogue pour sélectionner un dossier
    chemin_dossier = easygui.diropenbox(title="Sélectionner un dossier")
    if chemin_dossier:
        print("Dossier sélectionné:", chemin_dossier)
        return chemin_dossier
    else:
        print("Aucun dossier sélectionné.")
        return None

################################ Fonction 2:Afficher les images DICOM
def afficher_images_dicom(chemin_dossier):
    # Vérifier si le dossier existe
    if not chemin_dossier or not os.path.exists(chemin_dossier):
        print("Dossier invalide ou non sélectionné.")
        return None

    # Utiliser os.listdir() pour obtenir tous les fichiers du dossier
    fichiers_dicom = sorted(os.listdir(chemin_dossier))

    # Vérifier s'il y a des fichiers DICOM dans le dossier
    nb_images = 0
    img1= []
    dicom_data_list=[]
    # Parcourir tous les fichiers pour lire ceux qui sont DICOM
    for fichier in fichiers_dicom:
        fichier_path = os.path.join(chemin_dossier, fichier)  # Créer le chemin complet du fichier

        try:
            # Lire le fichier DICOM
            dicom_data = pydicom.dcmread(fichier_path)
            img = dicom_data.pixel_array
            dicom_data_list.append(dicom_data)
            img1.append(img)

            nb_images += 1
        except Exception as e:
            print(f"Erreur lors de la lecture de {fichier}: {e}")
            continue  # Passer à l'image suivante si une erreur se produit

    # Vérifier s'il y a des fichiers DICOM valides
    if nb_images == 0:
        print("Aucune image DICOM valide trouvée dans le dossier.")
        return None

    print("Le nombre d'images DICOM valides est :", nb_images)

#Affichage des images DICOM sur la meme figure
    cols = 15  # Nombre de colonnes dans la figure
    rows =10
    for i in range(min(nb_images, rows * cols)):
        plt.subplot(rows, cols, i + 1)
        plt.imshow(img1[i], cmap=plt.cm.gray)
        plt.title(f"Image {i + 1}")
        plt.axis('off')  # Désactiver les axes

    # Ajuster l'espacement entre les sous-figures pour éviter le chevauchement
    plt.tight_layout()
    # Afficher la figure avec toutes les images DICOM
    plt.show()
    return img1,dicom_data_list # Retourner la matrice des images

################################################# Programme principal ##################################################
# Appeler la fonction pour ouvrir le dossier
chemin_dossier = ouvrir_dossier()
# Appeler la fonction pour afficher les images
if chemin_dossier:
    result = afficher_images_dicom(chemin_dossier)
    if result is not None:
        img, dicom_data_list = result
        index = min(17, len(img) - 1)
        plt.figure()
        plt.imshow(img[index], cmap="gray")
        plt.title(f"Image {index + 1}")
        plt.axis("off")
        plt.show()
        for field in ("SliceThickness", "Modality", "WindowWidth", "WindowCenter",
                      "RescaleSlope", "RescaleIntercept"):
            print(field, getattr(dicom_data_list[index], field, "Non renseigné"))
