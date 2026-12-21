# Deep Learning in Cybersecurity · Assignment 1

**Bigabyl Galiya · CS-2417**

This experiment compares class-weighted logistic regression, a random forest and a PyTorch MLP on CIC-IDS2017. On 329,874 clean test flows, the forest had the highest average precision (0.999632). It produced 302 false positives and 279 false negatives at its validation-selected threshold.

- [Executed notebook](Assignment_1.ipynb) — all six tasks, including the deliberately leaky control.
- [English IEEE report](report/Assignment_1.pdf) and [Overleaf-compatible LaTeX source](report/Assignment_1.tex) — quantitative discussion, cell screenshots and contribution disclosure.
- [Results and split manifest](results/) — per-column audit, model metrics, per-family counts, example errors, learning curves and checkpoint.
- [Repository history](https://github.com/bgabulova/1/commits/main/) — acquisition, experiment and report commits.

## Reproduce

Use 64-bit Python 3.12 (tested on 3.12.4) and the versions in requirements.txt. Run from the repository root. The following commands use Windows PowerShell.

~~~powershell
py -3.12 -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python download_data.py
.venv/Scripts/python audit_sessions.py
.venv/Scripts/python -m ipykernel install --prefix .venv --name dlc-a1 --display-name "DLC Assignment 1"
.venv/Scripts/python -m nbconvert --to notebook --execute Assignment_1.ipynb --inplace --ExecutePreprocessor.kernel_name=dlc-a1 --ExecutePreprocessor.timeout=7200
~~~

On macOS or Linux use python3.12 to create the environment and .venv/bin/python for subsequent commands. Alternatively, open the notebook in Jupyter, select the environment above and run all cells from top to bottom. It reads the ZIP directly. The standalone audit script generates the additional table grouped by capture session and original attack label.

## Data provenance and checks

The course specifies the eight flow-summary CSVs from the [Canadian Institute for Cybersecurity](https://www.unb.ca/cic/datasets/ids-2017.html). The current official download uses a registration form. This run used the byte-identical archive from the [public mirror](https://huggingface.co/datasets/bencorn/CICIDS2017/tree/main/csvs). The former CIC server timed out. The official .md5 sidecar was unavailable in this run. The MD5 was checked against the [independently published original digest, chapter 5](https://fenix.tecnico.ulisboa.pt/downloadFile/1689244997263067/82014-joao-meira_dissertacao.pdf). The SHA-256 also matched the mirror's file metadata.

- Local input path — data/MachineLearningCSV.zip
- Archive size — 235,102,953 bytes
- MD5 — 4f83860afbf29cac8163854095bf6cf7
- SHA-256 — c3f26274b36c837ccf28ffd2dbf4582941c30b3ee70a635c6e5b2f87c4727928

For a manual download, save the official archive at the same path and optionally place the publisher's MachineLearningCSV.md5 alongside it. Running download_data.py verifies existing files or fetches the original archive from the mirror. The complete archive was used, with no sampling before audit, split construction or final training. The raw data directory is excluded from Git and the submission archive.

## Split and model settings

The three arrays in results/split_manifest.npz are sorted, zero-based row positions in the original eight CSVs concatenated by ascending ZIP member name, excluding headers. They identify membership. To reproduce training order as well as membership, use the notebook's stratified split with seed 2417. The three cross-partition comparisons each yielded zero shared canonical hashes.

NumPy, classical model selection and scikit-learn use seed 2417. MLP runs use 2417, 2418 and 2419 with a fixed CPU architecture and deterministic PyTorch operations. The first seed was designated for the test comparison in advance. Hyperparameters, checkpoints, thresholds and the model for error analysis were selected without test metrics. Average precision is the reported PR-AUC. Clean test predictions are reused across all metrics and error analyses.

## Hardware and runtime

The measured run used Windows, an Intel Core i5-9300H CPU at 2.40 GHz, about 16 GiB RAM, two computation threads and PyTorch 2.6.0 CPU. The complete notebook took approximately 4 min 54 s, excluding archive download, environment installation and the additional grouped audit. Allow extra time on a machine with less available memory. Training time covers the final fit for each classical model and all epochs including validation for each MLP seed. Inference is the median of five warm runs per 10,000 preprocessed flows, excluding feature extraction, preprocessing and I/O.

To rebuild the PDF, upload the contents of report/ to Overleaf and select Assignment_1.tex as the main document (IEEEtran conference). The checked-in PDF was built locally with Tectonic. AI assistance, checks and actual contributions are disclosed in Appendix B. The individual defence and the student's own explanations remain personal course requirements.
