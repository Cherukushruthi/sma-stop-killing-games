# Stop Killing Games: YouTube comment analysis

Social Media Analytics group project. We collected YouTube comments about the "Stop Killing Games" initiative and analysed sentiment and stance with classical baselines.

This repository holds code only. It contains no comment text, no user names, no channel names and no API keys.

## Files

| File | What it does |
|---|---|
| `01_collect_youtube.ipynb` | Collects comments for 12 videos, masks names and links, filters language, adds flags, builds the text versions and the gold sample |
| `02_clean.ipynb` | First cleaning steps (duplicates, language detection) |
| `fix_dataset.py` | Dataset repair script (channel handles are replaced by placeholders) |
| `03_baselines.py` | Majority-class, VADER and TF-IDF + Logistic Regression baselines for sentiment and stance, with 95% bootstrap intervals |
| `cleaning_log.csv` | Rows removed at each cleaning step (counts only) |
| `baseline_results_all.csv` | Baseline results on the 200 gold test comments (numbers only) |
| `DATA_CARD.pdf` | Data card with ethics statement (what the data is, how it was collected, cleaned and labelled, privacy) |
| `requirements.txt` | Package versions used for the results |
| `ICONIC_Presentation_.pptx` | Final project slides (channels appear only as codes C01 to C09) |

## Data is not shared

The comments are not included, because of the YouTube API terms (30-day rule) and to protect users' privacy. Video IDs and channel names are replaced by placeholders (`VIDEO_ID_01` to `VIDEO_ID_12`, `C01` to `C09`). The video IDs are available on request.

## How to reproduce

1. Install the packages: `pip install -r requirements.txt`
2. Get a YouTube Data API key and enter it when the collection notebook asks for it (it is read with `getpass`, never stored).
3. Replace the `VIDEO_ID_xx` placeholders with the video IDs and run `01_collect_youtube.ipynb`, then `02_clean.ipynb`.
4. Run `python3 03_baselines.py <folder>` in the folder that holds `posts_all.csv`, `gold_final.csv` and `silver_labels.csv`.

## Results (200 gold test comments, macro-F1 with 95% bootstrap interval)

| Task | Model | Macro-F1 | 95% interval |
|---|---|---|---|
| Sentiment | Majority class | 0.241 | n/a |
| Sentiment | VADER | 0.531 | 0.452 to 0.602 |
| Sentiment | TF-IDF + LR | 0.595 | 0.514 to 0.664 |
| Stance | Majority class | 0.231 | n/a |
| Stance | TF-IDF + LR | 0.589 | 0.498 to 0.667 |

## Team

Shruthi, Anirudh, Kalaivani, Shashank, Pavithra

