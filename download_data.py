"""Acquire the original CIC archive and verify it before making it available."""
import hashlib
import re
import shutil
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

DATA = Path(__file__).resolve().parent / "data"
ARCHIVE = DATA / "MachineLearningCSV.zip"
MIRROR = "https://huggingface.co/datasets/bencorn/CICIDS2017/resolve/main/csvs/MachineLearningCSV.zip?download=true"
MD5 = "4f83860afbf29cac8163854095bf6cf7"
SHA256 = "c3f26274b36c837ccf28ffd2dbf4582941c30b3ee70a635c6e5b2f87c4727928"


def verify(path):
    checksum = DATA / "MachineLearningCSV.md5"
    if checksum.exists():
        match = re.search(r"\b[0-9a-fA-F]{32}\b", checksum.read_text())
        if match is None or match[0].lower() != MD5:
            raise ValueError("Unexpected reference in the CIC checksum file")
    for algorithm, expected in (("md5", MD5), ("sha256", SHA256)):
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, algorithm).hexdigest()
        if actual != expected:
            raise ValueError(f"{algorithm} mismatch for {path}")
        print(algorithm, actual)


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    if ARCHIVE.exists():
        verify(ARCHIVE)
    else:
        with tempfile.NamedTemporaryFile(dir=DATA, delete=False) as tmp:
            pending = Path(tmp.name)
        try:
            with urlopen(Request(MIRROR, headers={"User-Agent": "CICIDS2017-coursework"}), timeout=180) as src:
                with pending.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
            verify(pending)
            pending.replace(ARCHIVE)
        finally:
            pending.unlink(missing_ok=True)
