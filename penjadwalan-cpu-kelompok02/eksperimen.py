# ============================================================
# EKSPERIMEN SKENARIO BEBAN KERJA (Langkah 3 - Progres II)
# Memakai simulator yang sudah divalidasi (Kode_kelompok_2.py)
# dan dataset dari skenario.py. Inti simulator TIDAK diubah.
#
# Keluaran:
#   hasil_per_uji.csv   : tiap skenario x uji x algoritma (RR q=3)
#   hasil_quantum.csv   : tiap skenario x uji x quantum (RR q=2..6)
#   hasil_ringkasan.csv : rata-rata dan simpangan baku dari 3 uji
#
# Catatan metrik tambahan:
#   max_wt      : waiting time terbesar (proses yang paling lama menunggu)
#   jain        : Jain's fairness index atas slowdown (TAT/BT); 1 = merata
#   *_eff       : throughput dan CPU utilization yang memperhitungkan
#                 overhead tiap context switch (OVERHEAD satuan waktu).
#                 Overhead hanya menambah total waktu; jadwal dan
#                 AWT/ATAT/ART tidak digeser (penyederhanaan).
# ============================================================
import csv
import statistics

import Kode_kelompok_2 as k
import skenario as sk

OVERHEAD = 0.5                      # satuan waktu per context switch
TIME_QUANTUM = k.TIME_QUANTUM       # 3 (sama dengan artikel)
QUANTUMS = k.QUANTUM_VARIATIONS     # 2..6

ALGORITMA = {
    "FCFS": lambda d: k.fcfs(d),
    "SJF": lambda d: k.sjf_non_preemptive(d),
    "Priority": lambda d: k.priority_non_preemptive(d),
    "Round Robin": lambda d: k.round_robin(d, TIME_QUANTUM),
}

METRIK = ["awt", "atat", "art", "cs", "throughput", "util",
          "max_wt", "jain", "throughput_eff", "util_eff"]


def hitung(results, gantt, overhead=OVERHEAD):
    """Metrik dasar dari simulator + metrik tambahan."""
    s = k.summarize(results, gantt)
    n = len(results)
    total = max(r["ct"] for r in results) - min(r["at"] for r in results)
    busy = sum(r["bt"] for r in results)
    total_eff = total + s["cs"] * overhead
    slow = [r["tat"] / r["bt"] for r in results]
    jain = sum(slow) ** 2 / (n * sum(x * x for x in slow))
    return {
        "awt": s["awt"], "atat": s["atat"], "art": s["art"], "cs": s["cs"],
        "throughput": s["throughput"], "util": s["util"],
        "max_wt": max(r["wt"] for r in results),
        "jain": jain,
        "throughput_eff": n / total_eff,
        "util_eff": busy / total_eff * 100,
    }


def semua_dataset():
    """V1 (dataset artikel) + S1..S4 x 3 uji."""
    data = {("V1", 1): [dict(p) for p in k.PROCESSES]}
    data.update(sk.all_datasets())
    return data


def seed_of(skenario, uji):
    return "-" if skenario == "V1" else sk.SEEDS[uji - 1]


def jalankan():
    per_uji, kuantum = [], []
    for (s, u), data in semua_dataset().items():
        k.validate_processes(data)
        for nama, fn in ALGORITMA.items():
            res, g = fn(data)
            per_uji.append({"skenario": s, "uji": u, "seed": seed_of(s, u),
                            "algoritma": nama,
                            "quantum": TIME_QUANTUM if nama == "Round Robin" else "",
                            **hitung(res, g)})
        for q in QUANTUMS:
            res, g = k.round_robin(data, q)
            kuantum.append({"skenario": s, "uji": u, "seed": seed_of(s, u),
                            "quantum": q, **hitung(res, g)})
    return per_uji, kuantum


def ringkas(baris, kunci):
    """Rata-rata dan simpangan baku sampel (n-1) lintas uji."""
    grup = {}
    for b in baris:
        grup.setdefault(tuple(b[x] for x in kunci), []).append(b)
    out = []
    for key, rows in grup.items():
        item = dict(zip(kunci, key))
        item["n_uji"] = len(rows)
        for m in METRIK:
            v = [r[m] for r in rows]
            item[m + "_mean"] = statistics.mean(v)
            item[m + "_std"] = statistics.stdev(v) if len(v) > 1 else 0.0
        out.append(item)
    return out


def tulis_csv(path, baris, desimal=4):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0].keys()))
        w.writeheader()
        for b in baris:
            w.writerow({kk: (round(v, desimal) if isinstance(v, float) else v)
                        for kk, v in b.items()})


def main():
    per_uji, kuantum = jalankan()
    ring_algo = ringkas(per_uji, ["skenario", "algoritma"])
    ring_q = ringkas(kuantum, ["skenario", "quantum"])
    for r in ring_algo:
        r["jenis"] = "algoritma"
    for r in ring_q:
        r["jenis"] = "quantum"
        r["algoritma"] = "Round Robin"
    ring = ring_algo + [{**r} for r in ring_q]
    # samakan kolom agar CSV rapi
    kolom = ["jenis", "skenario", "algoritma", "quantum", "n_uji"] + \
            [m + s for m in METRIK for s in ("_mean", "_std")]
    ring = [{c: r.get(c, "") for c in kolom} for r in ring]

    tulis_csv("hasil_per_uji.csv", per_uji)
    tulis_csv("hasil_quantum.csv", kuantum)
    tulis_csv("hasil_ringkasan.csv", ring)

    print(f"hasil_per_uji.csv   : {len(per_uji)} baris")
    print(f"hasil_quantum.csv   : {len(kuantum)} baris")
    print(f"hasil_ringkasan.csv : {len(ring)} baris")
    print(f"(OVERHEAD context switch = {OVERHEAD}; RR q = {TIME_QUANTUM})\n")

    print("RINGKASAN (rata-rata ± simpangan baku dari 3 uji; V1 = 1 dataset)")
    print("{:<4}{:<13}{:>15}{:>15}{:>15}{:>7}{:>9}".format(
        "Skn", "Algoritma", "AWT", "ATAT", "ART", "CS", "Jain"))
    for r in ring_algo:
        print("{:<4}{:<13}{:>9.2f}±{:<5.2f}{:>9.2f}±{:<5.2f}{:>9.2f}±{:<5.2f}{:>7.1f}{:>9.3f}".format(
            r["skenario"], r["algoritma"],
            r["awt_mean"], r["awt_std"], r["atat_mean"], r["atat_std"],
            r["art_mean"], r["art_std"], r["cs_mean"], r["jain_mean"]))


if __name__ == "__main__":
    main()
