# Project DELPHI

**Decoding bottlenose dolphin languages.**

Do bottlenose dolphins arrange their whistles in ways that carry information? Nobody has shown that dolphins have a language. This project starts with the part that can be tested: is there structure in the order of their whistles, and does it hold up?

## Setup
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
- `whistle_type` holds 90 finer sub-types, which partly reflect where a looping whistle was cut.
- There is no behaviour data, so this dataset alone cannot show what a whistle means.

## Findings so far
[`analysis/FINDINGS.md`](analysis/FINDINGS.md): what holds up, what does not, and warnings about the labels (Dec 16, 2026).

To browse all 114 h as clickable spectrograms (7.6 GB, stays on your machine): `python scripts/export_all_audio.py`, then open `data/all_audio/index.html`.

## Notebooks
1. [`01_sequence_check`](notebooks/01_sequence_check.ipynb): are there enough back-to-back whistles, and does order matter?

## Prior work to build on
- [Whistle variability and social acoustic interactions in bottlenose dolphins](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1) (2024 preprint): reports signature-whistle sub-types and turn-taking. Closest to this project.
- [Dolph2Vec](https://arxiv.org/abs/2606.12503) (2026): self-supervised model trained on the same pod.

## Next
- [ ] Read the 2024 preprint in full and list which claims can be tested independently
- [ ] Repeat the order test on the 90 sub-types
- [x] Do the last two or three whistles predict the next better than the last one alone? Two helps a little, three does not
- [ ] Ask the OpenWhistle authors about sub-type definitions, labelling completeness and behaviour data

## Credit
OpenWhistle is by Mustun, Semenzin, Dessi, Robin Guerrero, Orhan, Emanuelli, Rossi, Lakretz, de Polavieja and Sumbre, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Figures in the notebooks are derived from it. This project is not affiliated with the authors.
