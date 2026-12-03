# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 Karin Szilágyi
"""How often the tools were used, per month: report checks and palette checks.

Reads the count files the service writes in queue mode (stats/starts-YYYY-MM.csv and
stats/palette-YYYY-MM.csv: one line per use, only its time). Sign in with `az login` first; your
account needs the "Storage Blob Data Reader" role on the container (or the storage account).

    python stats.py <storage-account> [container]      (container defaults to "audits")
"""
import collections
import sys

from azure.identity import DefaultAzureCredential
from azure.storage.blob import ContainerClient

TOOLS = {"starts": "Report checks", "palette": "Palette checks"}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    account = sys.argv[1]
    container = sys.argv[2] if len(sys.argv) > 2 else "audits"
    blobs = ContainerClient(f"https://{account}.blob.core.windows.net", container,
                            credential=DefaultAzureCredential())
    counts = collections.defaultdict(lambda: dict.fromkeys(TOOLS, 0))
    for blob in blobs.list_blobs(name_starts_with="stats/"):
        name = blob.name[len("stats/"):-len(".csv")]  # e.g. palette-2026-12
        tool, _, month = name.partition("-")
        if tool in TOOLS:
            text = blobs.download_blob(blob.name).readall().decode()
            counts[month][tool] = sum(1 for line in text.splitlines() if line.strip())

    width = max(len(label) for label in TOOLS.values())
    print("Month    " + "  ".join(label.rjust(width) for label in TOOLS.values()))
    for month in sorted(counts):
        print(f"{month}  " + "  ".join(str(counts[month][t]).rjust(width) for t in TOOLS))
    print("Total    " + "  ".join(str(sum(c[t] for c in counts.values())).rjust(width) for t in TOOLS))


if __name__ == "__main__":
    main()
