# Project DELPHI

**Decoding bottlenose dolphin languages.**

Do bottlenose dolphins arrange their whistles in ways that carry information? Nobody has shown that dolphins have a language. This project starts with the part that can be tested: is there structure in the order of their whistles, and does it hold up?

## Setup
Quickest (any Mac with git + Python 3.9+; uses `uv` if installed): sets up `.venv`, downloads the labelled audio if missing, opens notebook 03.
```bash
./scripts/run_notebooks.sh
```
Or by hand:
```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_openwhistle.py classification   # labelled whistles only, ~4.6 GB
python scripts/download_openwhistle.py                  # everything, ~90 GB
jupyter notebook notebooks/
```

## Data
[OpenWhistle](https://arxiv.org/abs/2609.34839): whistles from a small resident pod at Dolphin Reef, Eilat. Audio is downloaded into `data/openwhistle/` (not committed), pinned to exact versions. A small table of every labelled whistle is in [`data/whistles.csv`](data/whistles.csv).

| Folder in `data/openwhistle/` | Contents | Size |
|---|---|---|
| `classification` | 8,354 expert-labelled whistles with timestamps, plus a balanced 3,000-clip benchmark | 4.6 GB |
| `detection` | Whistle / no-whistle clips | 0.2 GB |
| `cnn` | Data for the authors' whistle-detector CNN | 6.1 GB |
| `pretraining` | 114 h of unlabelled 96 kHz audio (2019, 2020, 2021, 2023, 2024) | 79 GB |

Things to know:
- `SW_Luna` means "Luna's signature whistle type", **not** "Luna made this sound". Dolphins copy each other.
- The labels cover November 2019 to March 2020 only.
- The unlabelled audio gives year and hydrophone, but no date or recording name.
- `whistle_type` holds 90 finer sub-types that the dataset page does not explain.
- There is no behaviour data, so this dataset alone cannot show what a whistle means.

## Notebooks
1. [`01_sequence_check`](notebooks/01_sequence_check.ipynb): are there enough back-to-back whistles, and does order matter?
2. [`02_order_breakdown`](notebooks/02_order_breakdown.ipynb): which types and pairs drive the order effects? Runs from `whistles.csv` alone. Repeats are spread over most types (Dana repeats *less* than chance); the direction effect rests mainly on Nana → Yosefa (median gap 0.21 s) and Neo → Dana, and is partly explained by position in the bout.
3. [`03_yosefa`](notebooks/03_yosefa.ipynb): Yosefa, a visiting *T. aduncus*, in a *T. truncatus* pod. Nana → Yosefa is more common than chance and faster than its bout position predicts (0.21 s vs ~0.39 s); the reverse is rarer and slower. The Yosefa whistles after Nana look like Yosefa's own, not copies. Has timelines, cleaned pitch tracks, spectrograms and audio. Needs the `classification` download.
4. [`04_ast_classifier`](notebooks/04_ast_classifier.ipynb): whistle-type classifier with AST (Audio Spectrogram Transformer, AudioSet weights). Feeding 44.1 kHz audio as if it were 16 kHz ("slowed") lifts a frozen-AST linear probe from 51.5 to 77.2 macro-F1 (paper's best frozen model: 62.0). Fine-tuned: 82.2 macro-F1 on the benchmark test set, 87.6% on 5,316 unseen labelled whistles. Most errors are Nana ↔ Yosefa, concentrated in Yosefa sub-type 58 and right after Nana. Train with `scripts/finetune_ast.py` (~1 h on an M5 Pro), predict with `scripts/predict_ast.py`; the model is saved to `data/models/` (not committed).

## Findings beyond the notebooks
[`docs/findings_2026-12-18.md`](docs/findings_2026-12-18.md) collects results from scripts rather than notebooks:
- **Best encoder:** the lab's own dolphin wav2vec2 (layer 4), used frozen, beats AST, Perch 2.0 and the ESP models. It scores 83.6 macro-F1 and clustering NMI 0.50.
- **Label provenance:** the OpenWhistle labels were proposed by a detector and ARTwarp, then corrected by one expert (κ = 0.76), so scores in the mid-80s are at the label-noise ceiling.
- **SIGID:** only Luna and Neo pass the 75% rule, and Yosefa barely repeats her own whistle.
- **Recording setup:** the t-SNE map ([figure](figures/tsne_whistles.png)) shows the 2021–24 detections grouping by year and hydrophone, not by dolphin. This effect has to be removed before labelling those years.

`scripts/label_unlabelled.py` runs the authors' VGG16 detector, then our classifier, over the 114 h unlabelled set. It saves every detected clip to `data/labels/`.

## Prior work to build on
- [Whistle variability and social acoustic interactions in bottlenose dolphins](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1) (2024 preprint): reports signature-whistle sub-types and turn-taking. Closest to this project.
- [Dolph2Vec](https://arxiv.org/abs/2606.12503) (2026): self-supervised model trained on the same pod.

## Next
- [ ] Listen to Nana → Yosefa pairs: a reply, one dolphin, or one compound whistle split in two?
- [ ] Read the 2024 preprint in full and list which claims can be tested independently
- [ ] Repeat the order test on the 90 sub-types
- [ ] Do the last two or three whistles predict the next better than the last one alone?
- [ ] Ask the OpenWhistle authors about sub-type definitions, labelling completeness and behaviour data, and for recording IDs of the pretraining pieces (needed for SIGID and channel checks on 2021–24)
- [ ] Remove the year/hydrophone effect from embeddings, then cluster 2021–24 to look for new whistle types
- [ ] Fine-tune the dolphin wav2vec2 with an "other" class and relabel the saved clips
- [ ] Blind relabel of 100 Nana/Yosefa whistles to measure label noise

## Credit
OpenWhistle is by Mustun, Semenzin, Dessi, Robin Guerrero, Orhan, Emanuelli, Rossi, Lakretz, de Polavieja and Sumbre, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Figures in the notebooks are derived from it. This project is not affiliated with the authors.
