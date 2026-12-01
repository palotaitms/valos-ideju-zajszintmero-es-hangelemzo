from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from config import LOG_FILE


def create_report(log_path=LOG_FILE, output_path="riport.png", figure=None):
    log_path = Path(log_path)
    if not log_path.is_file() or log_path.stat().st_size == 0:
        print("Nincs meg riasztasi naplo.")
        return None

    data = pd.read_csv(log_path)
    if data.empty:
        print("A riasztasi naplo ures.")
        return None

    timestamps = pd.to_datetime(data["idobelyeg"], utc=True)
    data = data.assign(idobelyeg=timestamps).sort_values("idobelyeg")
    print(f"Riasztasok szama: {len(data)}")
    print(f"Atlagos szint: {data['db'].mean():.2f} dB")
    print(f"Legmagasabb szint: {data['db'].max():.2f} dB")
    print(f"Atlagos dominans frekvencia: {data['dominans_hz'].mean():.2f} Hz")
    print(data["legerosebb_sav"].value_counts().to_string())

    standalone = figure is None
    if standalone:
        figure = plt.figure(figsize=(10, 7), layout="tight")
    figure.clear()
    levels, bands = figure.subplots(2, 1)
    try:
        levels.plot(data["idobelyeg"], data["db"], marker="o")
        levels.set(title="Riasztasi szintek", xlabel="Ido (UTC)", ylabel="Szint (dB)")
        data["legerosebb_sav"].value_counts().plot.bar(ax=bands, rot=0)
        bands.set(title="Legerosebb savok", xlabel="Sav", ylabel="Riasztasok szama")
        figure.savefig(output_path, dpi=150)
    finally:
        if standalone:
            plt.close(figure)
    print(f"Riport mentve: {output_path}")
    return Path(output_path)
