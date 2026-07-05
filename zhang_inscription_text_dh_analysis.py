import csv
import re
from pathlib import Path
from collections import defaultdict

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.font_manager import FontProperties

csv_path = Path("/mnt/data/Ju Family Paintings-Grid view(6).csv")

work_metadata = [
    {"JL_ID": "JL157", "lookup": "JL157", "Recipient_CN": "張嘉謨", "Recipient_EN": "Zhang Jiamo", "Name_in_inscription": "鼎銘"},
    {"JL_ID": "JL181", "lookup": "JL181", "Recipient_CN": "張嘉謨", "Recipient_EN": "Zhang Jiamo", "Name_in_inscription": "鼎銘"},
    {"JL_ID": "JL203", "lookup": "JL203", "Recipient_CN": "張嘉謨", "Recipient_EN": "Zhang Jiamo", "Name_in_inscription": "鼎銘"},
    {"JL_ID": "JL131", "lookup": "JL131", "Recipient_CN": "張家駒", "Recipient_EN": "Zhang Jiaju", "Name_in_inscription": "廉生"},
    {"JL_ID": "JL186", "lookup": "JL186", "Recipient_CN": "張家駒", "Recipient_EN": "Zhang Jiaju", "Name_in_inscription": "廉生"},
    {"JL_ID": "JL200", "lookup": "JL200", "Recipient_CN": "張家駒", "Recipient_EN": "Zhang Jiaju", "Name_in_inscription": "蓮生"},
    {"JL_ID": "JL137", "lookup": "JL137", "Recipient_CN": "張家駒", "Recipient_EN": "Zhang Jiaju", "Name_in_inscription": "蓮生"},
    {"JL_ID": "JL188", "lookup": "JL188", "Recipient_CN": "張重輪", "Recipient_EN": "Zhang Zhonglun", "Name_in_inscription": "重輪"},
    {"JL_ID": "JL199", "lookup": "JL199", "Recipient_CN": "張重輪", "Recipient_EN": "Zhang Zhonglun", "Name_in_inscription": "重輪"},
    {"JL_ID": "JL128", "lookup": "JL128", "Recipient_CN": "張其光", "Recipient_EN": "Zhang Qiguang", "Name_in_inscription": "子壽"},
    {"JL_ID": "JL159", "lookup": "JL159", "Recipient_CN": "張崇光", "Recipient_EN": "Zhang Chongguang", "Name_in_inscription": "子勉"},
    {"JL_ID": "JL013", "lookup": "JL013", "Recipient_CN": "張嘉言", "Recipient_EN": "Zhang Jiayan", "Name_in_inscription": "怡生"},
]

feature_patterns = {
    "Commission / request\n屬": r"屬",
    "Gift / postal sending\n寄、奉、賞": r"郵奉|寫寄|寄|奉|賞之",
    "Appraisal / correction\n鑒正、雅正、法鑒": r"鑒正|雅正|法鑒|鑒趣|鑒",
    "Stylistic reference\n仿、臨、意": r"仿|臨|藕堂|藕塘|意",
    "Life-study / travel\n遊、摘、抄生": r"遊|游|滴水崖|野花|摘|攜歸|抄生|寫生",
    "Formal honorific\n太守、司馬、大人": r"太守|司馬|世大人|大人|二世講",
    "Kinship/intimacy address\n仁弟、仁棣、兄、弟": r"仁弟|仁棣|二兄|三弟|大兄|弟",
    "Late artist persona\n隔山老人": r"隔山老人",
}

def clean_inscription(text):
    text = text or ""
    text = text.replace("款識：", "")
    text = re.sub(r"\s+", "", text)
    return text.strip()

def get_sexagenary_or_date_terms(text):
    terms = []
    terms.extend(re.findall(r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]", text))
    for t in ["冬至", "花朝", "華朝", "中秋", "新春", "春", "秋日", "九月"]:
        if t in text:
            terms.append(t)
    return "、".join(dict.fromkeys(terms))

with csv_path.open(newline="", encoding="utf-8-sig") as f:
    source_rows = list(csv.DictReader(f))

def find_row(lookup):
    for row in source_rows:
        pid = row.get("Painting ID", "")
        if pid == lookup or pid.startswith(lookup):
            return row
    return None

coded_rows = []
for meta in work_metadata:
    row = find_row(meta["lookup"])
    if row is None:
        raise ValueError(f"Could not find row for {meta['lookup']}")
    inscription = clean_inscription(row.get("Inscription", ""))
    coded = {
        "JL_ID": meta["JL_ID"],
        "Recipient": f'{meta["Recipient_EN"]} / {meta["Recipient_CN"]}',
        "Name used in inscription": meta["Name_in_inscription"],
        "Date": row.get("Creation Date", ""),
        "Format": row.get("Medium / form", ""),
        "Title": row.get("Title in Chinese (Art Museum)", ""),
        "Inscription": inscription,
        "Date/season terms": get_sexagenary_or_date_terms(inscription),
    }
    for feature, pattern in feature_patterns.items():
        coded[feature] = 1 if re.search(pattern, inscription) else 0
    coded_rows.append(coded)

coded_df = pd.DataFrame(coded_rows)
feature_cols = list(feature_patterns.keys())

patron_order = [
    "Zhang Jiamo / 張嘉謨",
    "Zhang Jiaju / 張家駒",
    "Zhang Zhonglun / 張重輪",
    "Zhang Qiguang / 張其光",
    "Zhang Chongguang / 張崇光",
    "Zhang Jiayan / 張嘉言",
]
agg = coded_df.groupby("Recipient")[feature_cols].sum().reindex(patron_order).fillna(0).astype(int)
work_counts = coded_df.groupby("Recipient").size().reindex(patron_order)

regular_font = FontProperties(fname="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
bold_font = FontProperties(fname="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")

fig, ax = plt.subplots(figsize=(15, 7.6))
matrix = agg.values
im = ax.imshow(matrix, aspect="auto")

row_labels = [f"{recipient}\n{int(work_counts.loc[recipient])} works" for recipient in agg.index]
ax.set_yticks(np.arange(len(row_labels)))
ax.set_yticklabels(row_labels, fontproperties=regular_font)
ax.set_xticks(np.arange(len(agg.columns)))
ax.set_xticklabels(list(agg.columns), rotation=35, ha="right", fontproperties=regular_font)

ax.set_title(
    "Inscriptional Actions by Intended Patron in Ju Lian’s Zhang-Related Works\n"
    "居廉張氏相關作品款識中的社交語彙",
    fontproperties=bold_font,
    pad=16
)
ax.set_xlabel("Text-coded inscriptional feature / 款識語彙特徵", fontproperties=regular_font)
ax.set_ylabel("Intended patron / 受畫者", fontproperties=regular_font)

for i in range(matrix.shape[0]):
    for j in range(matrix.shape[1]):
        ax.text(j, i, str(int(matrix[i, j])), ha="center", va="center", fontproperties=regular_font)

cbar = fig.colorbar(im, ax=ax)
cbar.set_label("Number of inscriptions / 款識數量", fontproperties=regular_font)

note = (
    "Method: features are coded from the inscription text of 12 inscription-confirmed Zhang-related works. "
    "A single inscription may contain multiple features; counts therefore track social language, not object totals."
)
fig.text(0.01, 0.01, note, fontsize=9)
plt.tight_layout(rect=(0, 0.055, 1, 1))
plt.show()

coded_df.to_csv("/mnt/data/zhang_inscription_text_coding.csv", index=False, encoding="utf-8-sig")
fig.savefig("/mnt/data/zhang_inscription_actions_by_patron.png", dpi=300, bbox_inches="tight")
fig.savefig("/mnt/data/zhang_inscription_actions_by_patron.pdf", bbox_inches="tight")
