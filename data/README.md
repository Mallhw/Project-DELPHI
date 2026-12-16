# Data

**`whistles.csv`** (on GitHub): one row per expert-labelled whistle, 8,354 in total, in time order. No audio needed to study order, timing or types.

| Column | Meaning |
|---|---|
| `whistle_id` | Unique ID; the number is not in time order |
| `recording`, `date` | Which recording it came from |
| `start_s`, `end_s`, `duration_s` | Seconds from the start of the recording |
| `type` | `SW_` = signature whistle type, `NSW_` = non-signature. Not proof of which dolphin made it |
| `subtype` | Finer category, not explained by the dataset page |
| `snr_db` | Clarity; blank if unknown |
| `f0_ok` | Authors' flag for a usable pitch track |
| `split` | Authors' train / validation / test split |

**Too big for GitHub** (local only):

| Folder | Size | Get it with |
|---|---|---|
| `openwhistle/` | 90 GB | `python scripts/download_openwhistle.py` |
| `spectrograms/` | 3.5 GB | `python scripts/export_spectrograms.py`, then open `data/spectrograms/index.html` |

`whistles.csv` is adapted from [OpenWhistle](https://huggingface.co/datasets/dolphinteam/OpenWhistle-Classification-Finetuning) by Mustun et al. (2026), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: audio, images and pitch tracks removed, columns renamed, values rounded, rows sorted, date added.
