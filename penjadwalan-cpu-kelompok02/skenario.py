# ============================================================
# GENERATOR DATASET SKENARIO BEBAN KERJA (Langkah 2 - Progres II)
# Tiap skenario diuji 3 kali = 3 varian dataset (seed 1, 2, 3).
# Simulator bersifat deterministik, jadi pengulangan dilakukan
# dengan dataset berbeda, bukan menjalankan dataset yang sama.
# ============================================================
import csv
import random

N_PROSES = 6          # variabel kontrol: jumlah proses sama di semua skenario
SEEDS = [1, 2, 3]     # Uji 1, 2, 3
AT_MAX = 8            # rentang arrival time 0..8 (kecuali S4)
PRIORITAS = (1, 5)    # prioritas acak 1..5 (kecil = tinggi)

SKENARIO = {
    "S1": "Pendek dominan",
    "S2": "Panjang dominan",
    "S3": "Campuran",
    "S4": "Serentak",
}


def _burst_times(skenario, rng, n):
    if skenario == "S1":
        return [rng.randint(1, 4) for _ in range(n)]
    if skenario == "S2":
        return [rng.randint(10, 20) for _ in range(n)]
    # S3 dan S4: 2 pendek (1-4), 2 sedang (5-9), 2 panjang (10-20)
    bt = [rng.randint(1, 4) for _ in range(2)]
    bt += [rng.randint(5, 9) for _ in range(2)]
    bt += [rng.randint(10, 20) for _ in range(n - 4)]
    rng.shuffle(bt)
    return bt


def make_dataset(skenario, seed, n=N_PROSES):
    """Membuat satu dataset proses untuk (skenario, seed)."""
    rng = random.Random(f"{skenario}-{seed}")
    if skenario == "S4":
        arrivals = [0] * n
    else:
        arrivals = sorted(rng.randint(0, AT_MAX) for _ in range(n))
        arrivals[0] = 0
    bursts = _burst_times(skenario, rng, n)
    prios = [rng.randint(*PRIORITAS) for _ in range(n)]
    return [
        {"pid": f"P{i + 1}", "at": arrivals[i], "bt": bursts[i], "pr": prios[i]}
        for i in range(n)
    ]


def all_datasets():
    """{(skenario, uji): dataset}  dengan uji = 1..3."""
    return {
        (s, u + 1): make_dataset(s, seed)
        for s in SKENARIO
        for u, seed in enumerate(SEEDS)
    }


def save_csv(path="dataset_skenario.csv"):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["skenario", "uji", "seed", "pid", "at", "bt", "pr"])
        for (s, u), data in all_datasets().items():
            for p in data:
                w.writerow([s, u, SEEDS[u - 1], p["pid"], p["at"], p["bt"], p["pr"]])


if __name__ == "__main__":
    save_csv()
    for (s, u), data in all_datasets().items():
        print(f"\n{s} ({SKENARIO[s]}) - Uji {u} (seed {SEEDS[u-1]})")
        print("PID  AT  BT  PR")
        for p in data:
            print(f"{p['pid']:<4}{p['at']:>3}{p['bt']:>4}{p['pr']:>4}")
