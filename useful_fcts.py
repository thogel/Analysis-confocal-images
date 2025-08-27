import os
import re
import random
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# Extraire le nom de l'échantillon et la méthode de sélection utilisé à partir du nom du fichier (séparé par "_")
def extract_metadata_from_filename(file):
    nom_fichier = os.path.splitext(os.path.basename(file))[0]
    raw_filename, _, sort_method = nom_fichier.rpartition("_")
    print(f"Sample   : {raw_filename}_{sort_method}")
    return(raw_filename, sort_method)

def extract_id_from_filename(file):
    nom_fichier = os.path.splitext(os.path.basename(file))[0]
    return nom_fichier

# Charger les métadonnées (fichier .txt dans le même dossier que le .csv)
def extract_metadata_from_text(file):
    raw_filename=extract_metadata_from_filename(file)[0]
    dossier = os.path.dirname(file)
    infos = os.path.join(dossier, raw_filename+".txt")
    # EXTRAIRE TEMPÉRATURE & FRAMES DE COUPURE
    with open(infos, 'r') as f:
        contenu = f.read()
    temperature_match = re.search(r"temperature\s*\s*([0-9.]+)", contenu, re.IGNORECASE)
    f1 = re.search(r"cut1\s*\s*([0-9.]+)", contenu, re.IGNORECASE)
    f2 = re.search(r"cut2\s*\s*([0-9.]+)", contenu, re.IGNORECASE)
    temperature = float(temperature_match.group(1)) if temperature_match else None
    f1 = round(float(f1.group(1))) if f1 else None
    f2 = round(float(f2.group(1))) if f2 else None
    print("Temperature : ", temperature, "°C")
    print("Cutframes : ", f1, f2, "\n")
    return(temperature, f1, f2)

# Lecture du .csv
def read_csv(file):
    df = pd.read_csv(file, skiprows=[1, 2, 3])
    df = df.sort_values(by=["TRACK_ID", "FRAME"])
    return df

def create_output_file(save_dir, filename):
    # S'assurer que le dossier existe
    os.makedirs(save_dir, exist_ok=True)
    # Construire le chemin du file de sortie
    output_file = os.path.join(save_dir, filename)
    return output_file

# Sauvergarder les résultats dans l'environement de travail python
def save_png(file, save_dir, raw_saved_filename):
    raw_filename, sort_method = extract_metadata_from_filename(file)
    os.makedirs(save_dir, exist_ok=True)  # Créer le répertoire s'il n'existe pas déjà
    filename = raw_saved_filename + f"_{raw_filename}_{sort_method}.png"
    full_path = os.path.join(save_dir, filename)
    plt.savefig(full_path, dpi=300)

# Ecris dans un fichier
def save_and_print(text, file):
    print(text)
    with open(file, "a", encoding="utf-8") as f:
        f.write(text)

# Renvoie une selection de TRACK_ID choisis aléatoirement
def select_tracks(df, nb_traj_max):
    # Choisir nb_traj TRACK_ID aléatoires (ou définir manuellement)
    nb_traj_tot = len(list(df["TRACK_ID"].unique()))
    nb_traj_selected = min(nb_traj_max, nb_traj_tot)
    track_ids = random.sample(list(df["TRACK_ID"].unique()), nb_traj_selected)
    return nb_traj_tot, nb_traj_selected, track_ids

def create_partition(df, cuts):
    f1, f2 = cuts[0], cuts[1]
    df_partitions = {
        "cellularisation": df[df["FRAME"] < f1],
        "ventral_flow": df[(df["FRAME"] >= f1) & (df["FRAME"] < f2)],
        "posterior_flow": df[df["FRAME"] >= f2]
    }
    return df_partitions

segments = ["cellularisation", "ventral_flow", "posterior_flow", "after_cellularisation", "total"]

def segment_df(df, cuts, segment):
    f1, f2 = cuts[0], cuts[1]

    if segment == "cellularisation":
        return df[df["FRAME"] < f1]

    elif segment == "ventral_flow":
        return df[(df["FRAME"] >= f1) & (df["FRAME"] < f2)]

    elif segment == "posterior_flow":
        return df[df["FRAME"] >= f2]

    elif segment == "after_cellularisation":
        return df[df["FRAME"] >= f1]

    elif segment =="total":
        return df

    else:
        return df
def compute_mean_df(df, cuts, value, flow_regime):
    f1, f2 = cuts[0], cuts[1]

    if flow_regime == "cellularisation":
        return df[df["FRAME"] < f1][value].mean()

    elif flow_regime == "ventral_flow":
        return df[(df["FRAME"] >= f1) & (df["FRAME"] < f2)][value].mean()

    elif flow_regime == "posterior_flow":
        return df[df["FRAME"] >= f2][value].mean()

    elif flow_regime == "after_cellularisation":
        return df[df["FRAME"] >= f1][value].mean()

    elif flow_regime == "total":
        return df[value].mean()

    else:
        print("not a valid flow regime")

def plot_corr_per_track(df, value1, value2):
    # Calcul de la moyenne par TRACK_ID
    grouped = df.groupby("TRACK_ID")[[value1, value2]].mean().reset_index()

    nb_track = df["TRACK_ID"].nunique()
    nb_points = len(grouped)
    print(nb_points, nb_track)

    # Tracé du nuage de points
    plt.scatter(grouped[value1], grouped[value2], alpha=0.7)
    plt.xlabel(value1 + " (moyenne par track)")
    plt.ylabel(value2 + " (moyenne par track)")
    plt.title(f"Correlation {value1} and {value2} (moyenne par track) \n {nb_track} tracks")
    plt.show()

def plot_corr_single_spots(df, value1, value2):
    df = df.sort_values(by=["TRACK_ID", "FRAME"])
    vals1 = df[value1]
    vals2 = df[value2]
    nb_spots =  df.shape[0]
    nb_points = len(vals2), len(vals1)
    print(nb_points, nb_spots)

    plt.scatter(vals1, vals2, alpha=0.7)
    plt.xlabel(value1)
    plt.ylabel(value2 )
    plt.title(f"Correlation {value1} and {value2} \n {nb_spots} spots")
    plt.show()
