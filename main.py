import csv
import tkinter as tk
from collections import deque
from time import monotonic
from tkinter import filedialog, messagebox, ttk

import numpy as np
import sounddevice as sd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from audio_input import list_microphones
from config import ALERT_THRESHOLD_DB, BLOCK_SIZE, SAMPLE_RATE
from file_analyzer import analyze_file
from logger import NoiseLogger
from riport import create_report
from signal_processor import BANDS, SignalProcessor

LIVE_INPUT_BLOCK_SIZE = 512
LIVE_FRAME_SECONDS = 1 / 60
LIVE_SPECTRUM_FLOOR_DBFS = -80
LIVE_SPECTRUM_AVERAGING_SECONDS = 0.25


def prepare_live(figure, logger, on_alert=None):
    """Felepiti az elo abrakat, es visszaadja a frissitheto elemeket."""
    processor = SignalProcessor()
    latest_block = np.zeros(BLOCK_SIZE, dtype=np.float32)
    has_audio = False
    processed_block = None
    average_power = None
    last_update = None
    # Hann-ablak erosites visszaszamolasa + egyoldalas FFT.
    amplitude_scale = 2 / np.hanning(BLOCK_SIZE).sum()
    power_floor = 10 ** (LIVE_SPECTRUM_FLOOR_DBFS / 10)

    def receive_audio(indata, frames, time_info, status):
        nonlocal latest_block, has_audio
        if status:
            print(status)
        # Gordulo puffer: mindig a legutobbi BLOCK_SIZE mintat tartjuk meg.
        latest_block = np.concatenate((latest_block, indata[:, 0]))[-BLOCK_SIZE:]
        has_audio = True

    wave, fft, bands = figure.subplots(3, 1)
    wave_line, = wave.plot(np.arange(BLOCK_SIZE) / SAMPLE_RATE, np.zeros(BLOCK_SIZE))
    wave.set(title="Hullamforma", xlabel="Ido (s)", ylabel="Amplitudo", ylim=(-1, 1))
    frequencies = np.fft.rfftfreq(BLOCK_SIZE, 1 / SAMPLE_RATE)
    fft_line, = fft.plot(frequencies, np.full_like(frequencies, LIVE_SPECTRUM_FLOOR_DBFS))
    fft.set(title="Simított FFT-spektrum", xlabel="Frekvencia (Hz)", ylabel="Szint (dBFS)",
            xlim=(20, 8000), ylim=(LIVE_SPECTRUM_FLOOR_DBFS, 0))
    bars = bands.bar(list(BANDS), np.zeros(len(BANDS)))
    bands.set(title="Frekvenciasavok", ylabel="Relativ savteljesitmeny (%)", ylim=(0, 100))
    status_text = figure.suptitle("Varakozas a mikrofonra...")

    def update():
        """Frissiti az abrakat. True-t ad, ha volt uj adat (kell ujrarajzolas)."""
        nonlocal processed_block, average_power, last_update
        samples = latest_block
        if not has_audio or samples is processed_block:
            return False
        processed_block = samples

        measurement = processor.process(samples)
        wave_line.set_ydata(samples)

        amplitude = measurement.spectrum * amplitude_scale
        amplitude[-1] *= 0.5  # A Nyquist-savnak nincs negativ frekvenciaparja.
        bin_power = amplitude ** 2
        now = monotonic()
        if average_power is None:
            average_power = bin_power
        else:
            weight = -np.expm1(-(now - last_update) / LIVE_SPECTRUM_AVERAGING_SECONDS)
            average_power += weight * (bin_power - average_power)
        last_update = now
        fft_line.set_ydata(10 * np.log10(np.maximum(average_power, power_floor)))

        total_power = sum(measurement.band_power.values())
        for bar, power in zip(bars, measurement.band_power.values()):
            bar.set_height(100 * power / total_power if total_power else 0)

        alert = measurement.db > ALERT_THRESHOLD_DB
        status_text.set_text(
            f"{'RIASZTAS' if alert else 'Normal'} | {measurement.db:.1f} dB | "
            f"Csucs: {measurement.peak_db:.1f} dB | {measurement.dominant_hz:.1f} Hz"
        )
        status_text.set_color("red" if alert else "black")
        if alert and logger.log_if_alert(measurement) and on_alert:
            on_alert()
        return True

    return receive_audio, update, (wave_line, fft_line, *bars, status_text)


def run_app():
    root = tk.Tk()
    root.title("Valos ideju hangelemzo")
    root.geometry("1050x800")
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)
    logger = NoiseLogger()

    def add_tab(title):
        tab = ttk.Frame(notebook)
        notebook.add(tab, text=title)
        return tab

    def make_plot(tab):
        figure = Figure(figsize=(9, 6), layout="tight")
        canvas = FigureCanvasTkAgg(figure, master=tab)
        canvas.get_tk_widget().pack(fill="both", expand=True)
        return figure, canvas

    def plot_tab(title, button_text, action):
        """Egyszeru ful: egy gomb, egy allapotsor, egy abra. Az action(figure) szoveget ad vissza."""
        tab = add_tab(title)
        bar = ttk.Frame(tab, padding=8)
        bar.pack(fill="x")
        status = tk.StringVar()
        figure, canvas = make_plot(tab)

        def run():
            try:
                status.set(action(figure))
                canvas.draw_idle()
            except (OSError, RuntimeError, ValueError, KeyError) as error:
                messagebox.showerror("Hiba", str(error))

        ttk.Button(bar, text=button_text, command=run).pack(side="left")
        ttk.Label(bar, textvariable=status).pack(side="left", padx=8)

    # --- Elo meres ---
    live_tab = add_tab("Elo meres")
    log_tab = add_tab("Riasztasi naplo")

    # --- Riasztasi naplo ---
    fields = logger.FIELDS
    ttk.Label(log_tab, text=f"CSV fajl: {logger.path.resolve()}").pack(anchor="w", padx=8, pady=8)
    table_area = ttk.Frame(log_tab)
    table_area.pack(fill="both", expand=True)
    table = ttk.Treeview(table_area, columns=fields, show="headings")
    scroll = ttk.Scrollbar(table_area, command=table.yview)
    table.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right", fill="y")
    table.pack(side="left", fill="both", expand=True)
    headings = ("Idobelyeg", "Szint (dB)", "Dominans frekvencia (Hz)", "Legerosebb sav")
    for field, label, width in zip(fields, headings, (270, 95, 180, 140)):
        table.heading(field, text=label)
        table.column(field, width=width)

    log_status = tk.StringVar()
    log_dirty = False

    def refresh_log():
        nonlocal log_dirty
        rows = []
        if logger.path.is_file():
            with logger.path.open(newline="", encoding="ascii") as handle:
                rows = deque(csv.DictReader(handle), maxlen=200)
        table.delete(*table.get_children())
        for row in reversed(rows):
            table.insert("", "end", values=[row[field] for field in fields])
        log_status.set(f"Megjelenitett riasztasok: {len(rows)} (legfeljebb 200)")
        log_dirty = False

    def refresh_visible_log(event=None):
        if log_dirty and notebook.select() == str(log_tab):
            refresh_log()

    def mark_log_dirty():
        nonlocal log_dirty
        log_dirty = True
        refresh_visible_log()

    ttk.Button(log_tab, text="Frissites", command=refresh_log).pack(side="left", padx=8, pady=8)
    ttk.Label(log_tab, textvariable=log_status).pack(side="left")
    refresh_log()
    notebook.bind("<<NotebookTabChanged>>", refresh_visible_log, add="+")

    # --- Elo meres vezerlok ---
    controls = ttk.Frame(live_tab, padding=8)
    controls.pack(fill="x")
    ttk.Label(controls, text="Mikrofon").pack(side="left")
    picker = ttk.Combobox(controls, state="readonly", width=42)
    picker.pack(side="left", padx=8)
    try:
        microphones = list_microphones()
    except sd.PortAudioError:
        microphones = []
    picker["values"] = ["Alapertelmezett"] + [f"{index} - {name}" for index, name in microphones]
    picker.current(0)
    live_status = tk.StringVar(value=f"Naploba iras {ALERT_THRESHOLD_DB:g} dB felett.")
    figure, live_canvas = make_plot(live_tab)

    stream = None
    timer = None
    receive_audio, update, live_artists = prepare_live(figure, logger, mark_log_dirty)
    background = None

    def draw_live_artists():
        for artist in live_artists:
            figure.draw_artist(artist)

    def cache_background(event):
        nonlocal background
        background = live_canvas.copy_from_bbox(figure.bbox)
        draw_live_artists()

    def invalidate_background(event):
        nonlocal background
        background = None

    live_canvas.mpl_connect("draw_event", cache_background)
    live_canvas.mpl_connect("resize_event", invalidate_background)
    for artist in live_artists:
        artist.set_animated(True)
    live_canvas.draw_idle()

    def redraw():
        nonlocal timer
        timer = None
        frame_start = monotonic()
        try:
            if update():
                if background is None:
                    live_canvas.draw_idle()
                else:
                    live_canvas.restore_region(background)
                    draw_live_artists()
                    live_canvas.blit()
        except (OSError, ValueError) as error:
            stop()
            messagebox.showerror("Meresi hiba", str(error))
            return
        remaining_ms = int((LIVE_FRAME_SECONDS - (monotonic() - frame_start)) * 1000)
        timer = root.after(max(1, remaining_ms), redraw)

    def start():
        nonlocal stream, receive_audio, update, live_artists, background
        index = picker.current()
        device = None if index == 0 else microphones[index - 1][0]
        try:
            figure.clear()
            receive_audio, update, live_artists = prepare_live(figure, logger, mark_log_dirty)
            for artist in live_artists:
                artist.set_animated(True)
            background = None
            live_canvas.draw_idle()
            stream = sd.InputStream(
                device=device, samplerate=SAMPLE_RATE, blocksize=LIVE_INPUT_BLOCK_SIZE,
                channels=1, callback=receive_audio,
            )
            stream.start()
        except (sd.PortAudioError, ValueError) as error:
            stop()
            messagebox.showerror("Mikrofonhiba", str(error))
            return
        set_running(True)
        live_status.set(f"Elo meres. Riasztas es CSV naplo {ALERT_THRESHOLD_DB:g} dB felett.")
        redraw()

    def stop():
        nonlocal stream, timer
        if timer is not None:
            root.after_cancel(timer)
            timer = None
        if stream is not None:
            stream.close()
            stream = None
        set_running(False)
        live_status.set("A meres leallitva.")

    def set_running(running):
        picker.configure(state="disabled" if running else "readonly")
        start_button.configure(state="disabled" if running else "normal")
        stop_button.configure(state="normal" if running else "disabled")

    start_button = ttk.Button(controls, text="Meres inditasa", command=start)
    stop_button = ttk.Button(controls, text="Leallitas", command=stop, state="disabled")
    start_button.pack(side="left")
    stop_button.pack(side="left", padx=8)
    ttk.Label(controls, textvariable=live_status).pack(side="left")

    # --- MP3/WAV elemzes es riport ---
    def analyze_chosen(file_figure):
        path = filedialog.askopenfilename(filetypes=[("Hangfajlok", "*.wav *.mp3")])
        return analyze_file(path, figure=file_figure) if path else ""

    def make_report(report_figure):
        path = create_report(log_path=logger.path, figure=report_figure)
        if path is None:
            report_figure.clear()
            return "Nincs meg riasztas."
        return f"Mentve: {path.resolve()}"

    plot_tab("MP3/WAV elemzes", "Hangfajl megnyitasa", analyze_chosen)
    plot_tab("Riport", "Riport keszitese es PNG mentese", make_report)

    def close():
        stop()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", close)
    root.mainloop()


if __name__ == "__main__":
    run_app()
