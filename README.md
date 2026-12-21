# DLC Assignment 1 — Leakage-free intrusion detection

**Adilbek Ospanov, Temirlan Nauryzbek, Akhmet Arslan**  
Astana IT University · Deep Learning in Cybersecurity

[Private repository](https://github.com/rantail/DLC-Assignment-1) · [Executed notebook](Detection.ipynb) · [Validation settings](results/validation.csv) · [Clean test results](results/test.csv) · [Leakage experiment](results/comparison.csv)

HGB, selected on validation AP, detected 50,087 of 50,365 test attacks with 100 false alarms. It missed 90 of 210 Bot examples. The three MLP starts achieved mean test AP 0.999519. In the deliberately contaminated control, 59,077 labelled test rows had training copies. Recall rose but precision and AP fell. See the report for limitations.

## Reproduce the run

Use a 64-bit Python 3.10 environment. The reference computer ran Windows 11 (build 26300), Python 3.10.11, Intel Core i7-1255U, 16 GB RAM, CPU-only PyTorch and four compute threads. Allow extra time on a busy laptop. Reference runtime was 19.36 minutes measured in the notebook, including CSV import and the separate naive run. Close memory-heavy applications before running. Reserve several GB of available memory and free space for the environment.

1. Download MachineLearningCSV.zip and MachineLearningCSV.md5 from the [CIC-IDS2017 page](https://www.unb.ca/cic/datasets/ids-2017.html), CSVs folder. Keep the ZIP intact. Its eight members live under MachineLearningCVE/. The digest file names MachineLearningCVE.zip but the expected digest is 4f83860afbf29cac8163854095bf6cf7. The first cell checks the bytes. Neither file belongs in Git or Moodle.
2. Put both files in your Downloads directory. If they are elsewhere set CIC_DIR to the containing folder in the same shell before starting Jupyter.
3. In the extracted project directory, use PowerShell.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
# Optional custom location
# $env:CIC_DIR = 'D:\datasets\CIC'
.\.venv\Scripts\python.exe -m notebook Detection.ipynb
```

Choose the environment's Python 3 kernel. Run the notebook from the first cell through Task 6 once in a fresh kernel. Alternatively run a complete new reproduction in a separate project copy.

```powershell
.\.venv\Scripts\python.exe -m jupyter nbconvert --execute --to notebook --inplace --ExecutePreprocessor.timeout=3600 Detection.ipynb
.\.venv\Scripts\python.exe verify.py
```

With an activated Python 3.10 environment on Linux, use python -m pip install -r requirements.txt and replace the Windows interpreter path above with python. Run verify.py on the distributed files for a fast consistency check without the original data or a fresh fit.

## Reading the experiment

- Audit all 2,830,743 original flows. Session and day are metadata only. results/issues.csv includes zeros for unflagged columns, results/audit_groups.csv attributes extra copies to the later row in sorted file order, and results/sessions.csv reports original labels by file.
- The cleaned input omits destination port and exact aliases. Binary training uses BENIGN = 0. Duplicate resolution and stratification use original attack families after text repair. Exclude all conflicting groups. Fit the imputer, variance filter and scaler on training data only. Hash before and after transformation.
- splits.npz stores the FINAL train, validation and test arrays of zero-based indices in sorted CSV concatenation order. results/splits.csv is the preliminary 70/15/15 allocation. results/finalsizes.csv reflects the subsequent feature-only collision check. Within-training repeated transformed vectors are allowed. No identical transformed vector crosses a boundary.
- Random state 42 controls NumPy, splitting and classical estimators. PyTorch starts at 42, 43 and 44 with the same split. Search uses 150,000 training flows and validation average precision. Full fits use every retained training row. Each model's decision threshold maximises validation F1, taking the lowest threshold in a tie. Test scores are cached once per model. CPU scheduling and library builds can affect runtime and floating point results.
- results/best_*.pt are CPU state dictionaries for the network class in Task 4. Recreate preprocessing before using weights. Thresholds are in results/validation.csv. Average precision is the step-weighted PR area. Inference time means median milliseconds per 10,000 preprocessed flows over five calls after warm-up. Fit seconds exclude the search. MLP times include validation and checkpoint I/O.
- The final naive run is intentionally invalid. It reuses raw multiplicities and full-population preprocessing. It changes the test population too. Use it only to diagnose leakage.
- Development note: an initial overlap assertion caught collisions after scaling. The revised cell in the saved run excludes those rows before fitting any classifier. This accounts for a gap in execution counters. Test labels were never used for model selection.

## Sources and attribution

CIC-IDS2017 by Sharafaldin, Lashkari and Ghorbani (2018), DOI 10.5220/0006639801080116. See also [Engelen et al.](https://intrusion-detection.distrinet-research.be/WTMC2021/) and [Arp et al.](https://www.usenix.org/conference/usenixsecurity22/presentation/arp). No pretrained weights or third-party notebook were imported. OpenAI Codex assisted with writing code, executing checks, analysing outputs and preparing the report. Individual work is recorded by actual commits. The names above identify the team, not separate claims of authorship for each commit.

