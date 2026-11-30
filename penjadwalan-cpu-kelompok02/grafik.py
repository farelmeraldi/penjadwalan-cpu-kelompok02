# ============================================================
# GRAFIK DARI CSV (Langkah 3 - Progres II)
# Membaca hasil_ringkasan.csv (bukan menghitung ulang).
#   grafik_perbandingan.png : AWT/ATAT/ART per algoritma, per skenario
#   grafik_quantum.png      : pengaruh quantum RR per skenario
# ============================================================
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SKENARIO = [("S1", "S1 Pendek"), ("S2", "S2 Panjang"),
            ("S3", "S3 Campuran"), ("S4", "S4 Serentak")]
ALGO = ["FCFS", "SJF", "Priority", "Round Robin"]


def baca(path="hasil_ringkasan.csv"):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def f(x):
    return float(x)


def grafik_perbandingan(rows):
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5))
    warna = {"awt": "#1f8a8a", "atat": "#f4a742", "art": "#3b5b9a"}
    label = {"awt": "AWT", "atat": "ATAT", "art": "ART"}
    for ax, (kode, judul) in zip(axes.flat, SKENARIO):
        d = {r["algoritma"]: r for r in rows
             if r["jenis"] == "algoritma" and r["skenario"] == kode}
        lebar = 0.26
        for i, m in enumerate(("awt", "atat", "art")):
            xs = [j + (i - 1) * lebar for j in range(len(ALGO))]
            ax.bar(xs, [f(d[a][m + "_mean"]) for a in ALGO], lebar,
                   yerr=[f(d[a][m + "_std"]) for a in ALGO], capsize=3,
                   color=warna[m], label=label[m])
        ax.set_xticks(range(len(ALGO)))
        ax.set_xticklabels(ALGO)
        ax.set_title(judul)
        ax.set_ylabel("Waktu (satuan waktu)")
        ax.grid(axis="y", alpha=0.3)
    axes[0][0].legend()
    fig.suptitle("Perbandingan algoritma (RR q=3), rata-rata ± simpangan baku 3 uji")
    fig.tight_layout()
    fig.savefig("grafik_perbandingan.png", dpi=150)


def grafik_quantum(rows):
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5))
    for ax, (kode, judul) in zip(axes.flat, SKENARIO):
        d = sorted((r for r in rows if r["jenis"] == "quantum"
                    and r["skenario"] == kode), key=lambda r: f(r["quantum"]))
        q = [f(r["quantum"]) for r in d]
        ax.errorbar(q, [f(r["awt_mean"]) for r in d],
                    yerr=[f(r["awt_std"]) for r in d], marker="o",
                    color="#1f8a8a", label="AWT", capsize=3)
        ax.errorbar(q, [f(r["art_mean"]) for r in d],
                    yerr=[f(r["art_std"]) for r in d], marker="o",
                    color="#e8623a", label="ART", capsize=3)
        ax.set_xlabel("Time quantum")
        ax.set_ylabel("Waktu (satuan waktu)")
        ax.set_xticks(q)
        ax.grid(alpha=0.3)
        ax.set_title(judul)
        ax2 = ax.twinx()
        ax2.plot(q, [f(r["cs_mean"]) for r in d], "k--", marker="s",
                 label="Context switch")
        ax2.set_ylabel("Context switch")
        if kode == "S1":
            h1, l1 = ax.get_legend_handles_labels()
            h2, l2 = ax2.get_legend_handles_labels()
            ax.legend(h1 + h2, l1 + l2, loc="upper right", fontsize=8)
    fig.suptitle("Pengaruh time quantum pada Round Robin (rata-rata 3 uji)")
    fig.tight_layout()
    fig.savefig("grafik_quantum.png", dpi=150)


if __name__ == "__main__":
    data = baca()
    grafik_perbandingan(data)
    grafik_quantum(data)
    print("grafik_perbandingan.png dan grafik_quantum.png dibuat")
