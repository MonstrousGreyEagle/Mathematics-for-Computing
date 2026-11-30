# Lab 2 - Task B, step 0: clean the CIC-IDS2017 DDoS data and split it
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split

FILE_NAME = "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"
SCRIPT_DIR = Path(__file__).resolve().parent
FILE_IN_SCRIPT_DIR = SCRIPT_DIR / FILE_NAME
FILE_IN_CURRENT_DIR = Path.cwd() / FILE_NAME
ARCHIVE_FILE = SCRIPT_DIR.parent / "archive" / FILE_NAME
FILE = next(
    (path for path in (FILE_IN_SCRIPT_DIR, FILE_IN_CURRENT_DIR, ARCHIVE_FILE) if path.exists()),
    FILE_IN_SCRIPT_DIR,
)
N_PER_CLASS = 50000                     # flows kept per class

df = pd.read_csv(FILE, encoding="latin-1")
df.columns = df.columns.str.strip()     # " Label" -> "Label"
print("Raw data:", df.shape)

# 1. Drop identifiers (names and codes, not sizes) and the duplicated column
df = df.drop(columns=["Flow ID", "Source IP", "Source Port", "Destination IP",
                      "Destination Port", "Timestamp", "Protocol",
                      "Fwd Header Length.1"])
df = df.loc[:, df.nunique() > 1]        # drop constant columns

# 2. Drop rows with Infinity / NaN, then duplicated rows
df = df.replace([np.inf, -np.inf], np.nan).dropna()
df = df.drop_duplicates()
print("Clean data:", df.shape)
print(df["Label"].value_counts(), "\n")

# 3. Same number of flows per class, then one train / test split
df = df.groupby("Label").sample(n=N_PER_CLASS, random_state=0)
train, test = train_test_split(df, test_size=0.25, random_state=0,
                               stratify=df["Label"])
train.to_csv(SCRIPT_DIR / "train.csv", index=False)
test.to_csv(SCRIPT_DIR / "test.csv", index=False)
print("Train:", train.shape, " Test:", test.shape)
