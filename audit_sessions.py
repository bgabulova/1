"""Summarize the raw audit by capture session and original attack family."""
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd


def main():
    root = Path(__file__).resolve().parent
    dest = root / "results"
    dest.mkdir(exist_ok=True)
    records = []
    with ZipFile(root / "data/MachineLearningCSV.zip") as archive:
        for member in sorted(n for n in archive.namelist() if n.endswith(".csv")):
            with archive.open(member) as stream:
                columns = pd.read_csv(stream, nrows=0).columns
            types = {name: "float32" for name in columns if name.strip() != "Label"}
            with archive.open(member) as stream:
                chunks = pd.read_csv(stream, encoding="latin1", dtype=types, chunksize=80_000)
                for part in chunks:
                    labels = part.pop(" Label").str.replace(r"^Web Attack .+? ", "Web Attack - ", regex=True)
                    part.columns = part.columns.str.strip()
                    values = part.to_numpy(copy=True)
                    values[values == 0] = 0.0
                    values[np.isnan(values)] = np.nan
                    h = pd.util.hash_pandas_object(pd.DataFrame(values), index=False)
                    records.append(pd.DataFrame({
                        "session": pd.Categorical([Path(member).stem] * len(part)),
                        "family": labels.astype("category").array,
                        "hash": h.to_numpy(),
                        "NaN_cells": np.isnan(values).sum(axis=1),
                        "Infinity_cells": np.isinf(values).sum(axis=1),
                        "negative_cells": (values < 0).sum(axis=1),
                    }))
    rows = pd.concat(records, ignore_index=True)
    rows["excess_labelled_copies"] = rows.duplicated(["hash", "family"])
    mixed = rows.groupby("hash", sort=False).family.nunique()
    rows["conflicting_vector_rows"] = rows.hash.isin(mixed.index[mixed > 1])
    rows["flows"] = 1
    counts = rows.groupby(["session", "family"], observed=True).sum(numeric_only=True).drop(columns="hash")
    counts.to_csv(dest / "audit_by_session_family.csv")
    print(counts.to_string())


if __name__ == "__main__":
    main()
