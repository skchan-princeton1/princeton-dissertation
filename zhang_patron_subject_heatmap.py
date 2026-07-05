
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

works = [
    {"JL_ID":"JL157","Recipient_CN":"張嘉謨","Recipient_EN":"Zhang Jiamo","Inscription_name":"鼎銘","Date":1864,"Format":"fan painting","Image_ref":2,"Visual_subject":"chrysanthemum, vine, scholar's rock, and a katydid/leaf insect","Plants":1,"Rocks / stone":1,"Insects":1,"Birds":0,"Aquatic life":0,"Reptiles / amphibians":0},
    {"JL_ID":"JL181","Recipient_CN":"張嘉謨","Recipient_EN":"Zhang Jiamo","Inscription_name":"鼎銘","Date":1866,"Format":"fan painting","Image_ref":6,"Visual_subject":"flowering plants in and around a stone planter","Plants":1,"Rocks / stone":1,"Insects":0,"Birds":0,"Aquatic life":0,"Reptiles / amphibians":0},
    {"JL_ID":"JL203","Recipient_CN":"張嘉謨","Recipient_EN":"Zhang Jiamo","Inscription_name":"鼎銘","Date":1875,"Format":"fan painting","Image_ref":1,"Visual_subject":"large pale peony-like blossoms and foliage","Plants":1,"Rocks / stone":0,"Insects":0,"Birds":0,"Aquatic life":0,"Reptiles / amphibians":0},
    {"JL_ID":"JL131","Recipient_CN":"張家駒","Recipient_EN":"Zhang Jiaju","Inscription_name":"廉生","Date":1873,"Format":"round fan","Image_ref":11,"Visual_subject":"a gecko/lizard on broad leaves beside a flowering vine","Plants":1,"Rocks / stone":0,"Insects":0,"Birds":0,"Aquatic life":0,"Reptiles / amphibians":1},
    {"JL_ID":"JL186","Recipient_CN":"張家駒","Recipient_EN":"Zhang Jiaju","Inscription_name":"廉生","Date":1872,"Format":"fan painting","Image_ref":8,"Visual_subject":"hydrangeas, rock, and butterflies/moths","Plants":1,"Rocks / stone":1,"Insects":1,"Birds":0,"Aquatic life":0,"Reptiles / amphibians":0},
    {"JL_ID":"JL200","Recipient_CN":"張家駒","Recipient_EN":"Zhang Jiaju","Inscription_name":"蓮生","Date":None,"Format":"fan painting","Image_ref":9,"Visual_subject":"rockery with flowers and grasses, plus a cicada and a long-legged insect","Plants":1,"Rocks / stone":1,"Insects":1,"Birds":0,"Aquatic life":0,"Reptiles / amphibians":0},
    {"JL_ID":"JL137","Recipient_CN":"張家駒","Recipient_EN":"Zhang Jiaju","Inscription_name":"蓮生","Date":1897,"Format":"fan painting","Image_ref":10,"Visual_subject":"a school of goldfish","Plants":0,"Rocks / stone":0,"Insects":0,"Birds":0,"Aquatic life":1,"Reptiles / amphibians":0},
    {"JL_ID":"JL188","Recipient_CN":"張重輪","Recipient_EN":"Zhang Zhonglun","Inscription_name":"重輪","Date":None,"Format":"fan painting","Image_ref":4,"Visual_subject":"a flowering osmanthus-like branch on gold ground","Plants":1,"Rocks / stone":0,"Insects":0,"Birds":0,"Aquatic life":0,"Reptiles / amphibians":0},
    {"JL_ID":"JL199","Recipient_CN":"張重輪","Recipient_EN":"Zhang Zhonglun","Inscription_name":"重輪","Date":None,"Format":"fan painting","Image_ref":3,"Visual_subject":"narcissus- or orchid-like blossoms with long leaves beside a rock","Plants":1,"Rocks / stone":1,"Insects":0,"Birds":0,"Aquatic life":0,"Reptiles / amphibians":0},
    {"JL_ID":"JL128","Recipient_CN":"張其光","Recipient_EN":"Zhang Qiguang","Inscription_name":"子壽","Date":1892,"Format":"round fan","Image_ref":12,"Visual_subject":"spider lily, rock, and a perched insect","Plants":1,"Rocks / stone":1,"Insects":1,"Birds":0,"Aquatic life":0,"Reptiles / amphibians":0},
    {"JL_ID":"JL159","Recipient_CN":"張崇光","Recipient_EN":"Zhang Chongguang","Inscription_name":"子勉","Date":1882,"Format":"fan painting","Image_ref":5,"Visual_subject":"a small bird perched amid rockery and flowering/vining plants","Plants":1,"Rocks / stone":1,"Insects":0,"Birds":1,"Aquatic life":0,"Reptiles / amphibians":0},
    {"JL_ID":"JL013","Recipient_CN":"張嘉言","Recipient_EN":"Zhang Jiayan","Inscription_name":"怡生","Date":1892,"Format":"hanging scroll","Image_ref":13,"Visual_subject":"a pink peony-like blossom above a bulb plant with small white flowers","Plants":1,"Rocks / stone":0,"Insects":0,"Birds":0,"Aquatic life":0,"Reptiles / amphibians":0},
]

df = pd.DataFrame(works)
motif_cols = ["Plants", "Rocks / stone", "Insects", "Birds", "Aquatic life", "Reptiles / amphibians"]
df["Assemblage score"] = df[motif_cols].sum(axis=1)

patron_summary = df.groupby(["Recipient_CN", "Recipient_EN"])[motif_cols].sum()
work_counts = df.groupby(["Recipient_CN", "Recipient_EN"]).size()
avg_assemblage = df.groupby(["Recipient_CN", "Recipient_EN"])["Assemblage score"].mean()

desired_patron_order = [
    ("張嘉謨", "Zhang Jiamo"),
    ("張家駒", "Zhang Jiaju"),
    ("張重輪", "Zhang Zhonglun"),
    ("張其光", "Zhang Qiguang"),
    ("張崇光", "Zhang Chongguang"),
    ("張嘉言", "Zhang Jiayan"),
]
patron_summary = patron_summary.reindex(desired_patron_order)

row_labels = []
for patron in desired_patron_order:
    cn, en = patron
    nworks = int(work_counts.loc[patron])
    avg = float(avg_assemblage.loc[patron])
    row_labels.append(f"{cn} {en}\n{nworks} works; avg. motifs {avg:.2f}")

fig, ax = plt.subplots(figsize=(11, 6.5))
matrix = patron_summary.values
im = ax.imshow(matrix, aspect="auto")

ax.set_xticks(np.arange(len(motif_cols)))
ax.set_xticklabels(motif_cols, rotation=30, ha="right")
ax.set_yticks(np.arange(len(row_labels)))
ax.set_yticklabels(row_labels)

ax.set_title("Subject Matter by Intended Patron in Inscription-Confirmed Zhang-Related Works")
ax.set_xlabel("Motif category (coded from direct visual inspection)")
ax.set_ylabel("Intended patron")

for i in range(matrix.shape[0]):
    for j in range(matrix.shape[1]):
        ax.text(j, i, str(int(matrix[i, j])), ha="center", va="center")

cbar = fig.colorbar(im, ax=ax)
cbar.set_label("Number of works")

note = (
    "Based on 12 inscription-confirmed works. Two uploaded images were excluded because they were not part of the revised 12-work patron corpus.\n"
    "Row labels include the number of works and the average assemblage score (mean number of motif categories per work)."
)
fig.text(0.01, 0.01, note, fontsize=9)

plt.tight_layout(rect=(0, 0.06, 1, 1))
plt.show()
