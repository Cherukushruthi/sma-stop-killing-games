# Stop Killing Games: YouTube comment analysis

Social Media Analytics group project. We collected YouTube comments about the "Stop Killing Games" initiative, analysed sentiment and stance with classical baselines, transformers and an LLM, studied the reply network, and drew it in Gephi.

This repository holds code and text-free outputs only (scores, logs, network figures, the report and slides). It contains no comment text, no user names, no channel names and no API keys.

## Files

| File | What it does |
|---|---|
| `01_Data_Collection/01_collect_youtube.ipynb` | Collects comments for 12 videos, masks names and links, filters language, adds flags, builds the text versions and the gold sample |
| `02_Cleaning_and_Baselines/02_clean.ipynb` | First cleaning steps (duplicates, language detection) |
| `01_Data_Collection/fix_dataset.py` | Dataset repair script (channel handles are replaced by placeholders) |
| `02_Cleaning_and_Baselines/03_baselines.py` | Majority-class, VADER and TF-IDF + Logistic Regression baselines for sentiment and stance, with 95% bootstrap intervals |
| `03_Transformers_and_LLM/code/03_llm_validation.ipynb` | Runs the LLM on the gold comments and checks it against the human labels (Cohen's κ, rule κ ≥ 0.41) |
| `03_Transformers_and_LLM/code/04_transformers.ipynb` | Ready-made RoBERTa, and RoBERTa fine-tuned on the LLM silver labels, for sentiment and stance; labels all 117,431 comments |
| `03_Transformers_and_LLM/code/05_emotion.ipynb` | Emotion model (DistilRoBERTa, seven emotions); not validated against humans |
| `03_Transformers_and_LLM/code/run_llm.py` | Calls the LLM in batches (temperature 0) |
| `03_Transformers_and_LLM/code/prompt_v2.txt` | Final labelling prompt, tuned on the 100 dev comments only (names of public figures replaced by roles after the runs) |
| `03_Transformers_and_LLM/code/make_silver.py` | Labels about 3,000 comments with the LLM (silver labels for training) |
| `03_Transformers_and_LLM/code/score.py`, `bootstrap_ci.py`, `ci_table.py` | Macro-F1, Cohen's κ and 95% bootstrap intervals (2,000 resamples, seed 42) |
| `03_Transformers_and_LLM/data_no_text/llm_run_log.jsonl` | Model, prompt and batch log of every LLM run (IDs only, no text) |
| `02_Cleaning_and_Baselines/cleaning_log.csv` | Rows removed at each cleaning step (counts only) |
| `02_Cleaning_and_Baselines/baseline_results_all.csv` | Baseline results on the 200 gold test comments (numbers only) |
| `Report/DATA_CARD.pdf` | Data card with ethics statement (what the data is, how it was collected, cleaned and labelled, privacy) |
| `requirements.txt` | Package versions used for the results |
| `ICONIC_Presentation_.pptx` | Final project slides (channels appear only as codes C01 to C09) |
| `Gephi/*.gephi` | Gephi 0.11.4 projects: full reply network and core view (ForceAtlas 2, coloured by Louvain community, sized by PageRank) |
| `Gephi/*.svg`, `Gephi/*.png` | Exported network figures and Gephi screenshots |
| `Report/Stop_Killing_Games_Project_Report_Team_ICONIC.pdf` | Final project report|
| `05_Diffusion/spread_and_storyline.ipynb` | Rescue timeline (comments per day vs signature milestones), reply cascades (size, depth, half-life, broadcast vs viral), Independent Cascade and Linear Threshold simulations with four seed strategies (1,000 runs per setting, seed 42, checked against NDlib), and the storyline |
| `05_Diffusion/data/signature_milestones.csv` | Signature milestones from news reports and EU pages (dates between snapshots are approximate) |
| `05_Diffusion/out/cascades.csv`, `cascades_by_phase.csv`, `cascades_by_channel.csv`, `top10_cascades.csv`, `three_example_cascades.csv`, `bridge_cascades.csv`, `cascade_community_crossing.csv` | Cascade measures for 4,101 reply threads (codes only, no text) |
| `05_Diffusion/out/ic_results.csv`, `table_seed_strategies.csv`, `lt_results.csv`, `lt_fine_grid_hub.csv`, `ndlib_check.csv` | Simulation results |
| `05_Diffusion/out/key_numbers.csv`, `emotion_by_phase.csv`, `p1_comments_on_older_videos.csv` | Key numbers for the slides and report |
| `05_Diffusion/out/fig1_rescue_curve.png` … `fig6_emotion_by_phase.png` | Figures |

Key results: 83% of reply threads are broadcasts and 3.5% viral chains; median half-life 2.2 hours; at p = 0.05 well-connected seeds reach about 15 times more users than random seeds, and about 8 times at p = 0.10.

## Data is not shared

The comments are not included, because of the YouTube API terms (30-day rule) and to protect users' privacy. Video IDs and channel names are replaced by placeholders (`VIDEO_ID_01` to `VIDEO_ID_12`, `C01` to `C09`). The video IDs are available on request.

## How to reproduce

1. Install the packages: `pip install -r requirements.txt`
2. Get a YouTube Data API key and enter it when the collection notebook asks for it (it is read with `getpass`, never stored).
3. Replace the `VIDEO_ID_xx` placeholders with the video IDs and run `01_Data_Collection/01_collect_youtube.ipynb`, then `02_Cleaning_and_Baselines/02_clean.ipynb`.
4. Run `python3 02_Cleaning_and_Baselines/03_baselines.py <folder>` in the folder that holds `posts_all.csv`, `gold_final.csv` and `silver_labels.csv`.
5. Transformers and LLM: set the API key as an environment variable (`export ANTHROPIC_API_KEY=...`; it is never written in the code), place `posts_text.csv` and `gold_final.csv` next to the notebooks, and run `03_Transformers_and_LLM/code/03_llm_validation.ipynb`, then `04_transformers.ipynb` and `05_emotion.ipynb` (a GPU is recommended for fine-tuning).
6. Gephi: open the `.gephi` files in `Gephi/` with Gephi 0.11.4. The layout positions are saved in the files, because ForceAtlas 2 has no seed.

## Results (200 gold test comments, macro-F1 with 95% bootstrap interval)

| Task | Model | Macro-F1 | 95% interval |
|---|---|---|---|
| Sentiment | Majority class | 0.241 | n/a |
| Sentiment | VADER | 0.531 | 0.452 to 0.602 |
| Sentiment | TF-IDF + LR | 0.595 | 0.514 to 0.664 |
| Sentiment | Ready-made RoBERTa | 0.779 | 0.712 to 0.839 |
| Sentiment | Fine-tuned RoBERTa | 0.819 | 0.758 to 0.871 |
| Sentiment | LLM (Claude) | 0.862 | 0.803 to 0.911 |
| Stance | Majority class | 0.231 | n/a |
| Stance | TF-IDF + LR | 0.589 | 0.498 to 0.667 |
| Stance | Fine-tuned RoBERTa | 0.651 | 0.562 to 0.723 |
| Stance | LLM (Claude) | 0.885 | 0.822 to 0.939 |

LLM agreement with the human gold labels: Cohen's κ 0.79 (sentiment) and 0.83 (stance).

## Team

Shruthi, Anirudh, Kalaivani, Shashank, Pavithra

## Chapter 2: Cleaning and classical baselines (M2)

### Where the code is

| Step | Code | Output |
|---|---|---|
| Links replaced by `[LINK]` | `01_Data_Collection/01_collect_youtube.ipynb`, cells 52–53 | text column |
| Flags instead of deletion (empty, link-only, mention-only, duplicates) | cell 55 | `is_*` columns in `posts_all.csv` |
| Language filter (lingua, confidence ≥ 0.9, at least 3 letters, short comments kept) | cell 58 | `lang`, `lang_conf`, `is_non_english` |
| Two text versions | cell 62 | `text_classical` (lower case, masks, emojis as words, stop words removed, negations kept), `text_transformer` (almost raw) |
| Features | cells 63–64 | `n_emoji`, `n_caps`, `n_exclam`, `has_negation`, `has_url`, `has_mention` |
| Cleaning log with reasons | cell 65 | `02_Cleaning_and_Baselines/cleaning_log.csv` |
| Gold sample (at most 3 comments per thread) | cell 66 | `gold_to_label.csv` (not shared) |
| Majority class, VADER, TF-IDF + LR (sentiment and stance), 95% bootstrap intervals | `02_Cleaning_and_Baselines/03_baselines.py` | `02_Cleaning_and_Baselines/baseline_results_all.csv` |
| Confusion matrices and per-class F1 | `02_Cleaning_and_Baselines/03b_confusion.py` | `02_Cleaning_and_Baselines/results/confusion_matrices.csv`, `02_Cleaning_and_Baselines/results/per_class_f1.csv` |
| Error types | - | `02_Cleaning_and_Baselines/error_analysis.md` |

Cells 45–48 and 56–57 are earlier versions of the language filter and the gold sample. They were replaced by cells 58 and 66 and are not used by the final models.

### How to run

1. Run `01_Data_Collection/01_collect_youtube.ipynb` up to cell 66, skipping cells 45–48 and 56–57. This produces `posts_all.csv`.
2. The gold labels (`gold_final.csv`) come from two human annotators, and the silver labels (`silver_labels.csv`) from Chapter 3 (`03_Transformers_and_LLM/code/make_silver.py`). Neither is shared.
3. `python3 02_Cleaning_and_Baselines/03_baselines.py <data folder>`
4. `python3 02_Cleaning_and_Baselines/03b_confusion.py <data folder> 02_Cleaning_and_Baselines/results`

The baselines are scored once on the 200 gold test comments. TF-IDF + LR is trained on the silver labels, with C chosen by 5-fold cross-validation grouped by thread.

### Key findings

- VADER is too positive: it labels 43 of the 113 negative test comments as positive (negative recall 0.504).
- TF-IDF + LR is weakest on neutral sentiment (F1 0.460) and on "against" stance (F1 0.450, only 17 test comments).
- VADER and TF-IDF are not clearly different on sentiment (95% interval of the macro-F1 difference: -0.03 to 0.15).

### Chapter owner

Anirudh (M2: cleaning and classical sentiment).

## Chapter 4 – Network analysis (Shashank, slides 6a–6b)

| File | What it does |
|---|---|
| `04_Network_Analysis/reply_network_analysis.ipynb` | Builds the directed reply network (24,856 users, 37,764 links); in-degree, PageRank and betweenness with a spam and heavy-poster robustness check; Louvain communities at three resolutions (seed 42); channel network (Jaccard); homophily test on 44,448 reply pairs (1,000 shuffles) |
| `04_Network_Analysis/results/08_reply_network.gexf` | Network for Gephi (user codes only, no text) |
| `04_Network_Analysis/results/reply_network.gephi`, `04_Network_Analysis/gephi_script/GephiFigure.java` (see `gephi_script/README.md`) | Gephi Toolkit project and figure script |
| `04_Network_Analysis/results/*.png`, `*.svg` | Figures: channel network, phase growth, reply network, community panels |
| `04_Network_Analysis/results/summary.json`, `01_design_choices.md`, `08_caption.txt` | Key numbers, design choices and figure caption |
| `04_Network_Analysis/Network_Analysis_Report.pdf` | Network analysis write-up |

Key results: 932 communities, modularity Q = 0.83; replies keep the stance of the comment they answer 2.0× more often than chance for "against" and 1.3× for "support" (stance from fine-tuned RoBERTa).
