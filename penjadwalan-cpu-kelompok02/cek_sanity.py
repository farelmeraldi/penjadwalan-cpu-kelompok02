# ============================================================
# CEK SANITY (Langkah 3 - Progres II)
# 1) Invarian dasar tiap hasil simulator
# 2) Simulator pembanding INDEPEN: simulasi per satuan waktu (tick)
#    dibandingkan dengan simulator utama untuk semua dataset
# 3) Dataset artikel (V1) harus sama dengan hasil Progres I
# 4) Jumlah baris CSV sesuai harapan
# ============================================================
import csv
import sys

import Kode_kelompok_2 as k
import eksperimen as ex


def tick_sim(procs, algo, quantum=3):
    """Simulasi per tick. Mengembalikan {pid: (first_start, completion)}."""
    procs = sorted(procs, key=lambda p: (p["at"], p["pid"]))
    sisa = {p["pid"]: p["bt"] for p in procs}
    info = {p["pid"]: p for p in procs}
    first, ct = {}, {}
    t, running, used, queue, masuk = 0, None, 0, [], set()

    def datang(waktu):
        for p in procs:
            if p["at"] == waktu and p["pid"] not in masuk:
                masuk.add(p["pid"])
                queue.append(p["pid"])

    datang(0)
    while len(ct) < len(procs):
        if running is None:
            if not queue:
                t += 1
                datang(t)
                continue
            if algo == "RR":
                running = queue.pop(0)
            else:
                key = {"FCFS": lambda x: (info[x]["at"], x),
                       "SJF": lambda x: (info[x]["bt"], info[x]["at"], x),
                       "Priority": lambda x: (info[x]["pr"], info[x]["at"], x)}[algo]
                running = min(queue, key=key)
                queue.remove(running)
            used = 0
            first.setdefault(running, t)
        sisa[running] -= 1
        used += 1
        t += 1
        datang(t)                       # kedatangan dicatat lebih dulu
        if sisa[running] == 0:
            ct[running] = t
            running = None
        elif algo == "RR" and used == quantum:
            queue.append(running)       # lalu proses yang di-preempt
            running = None
    return {pid: (first[pid], ct[pid]) for pid in ct}


def cek_invarian(nama, data, results, gantt, galat):
    bt = {p["pid"]: p["bt"] for p in data}
    at = {p["pid"]: p["at"] for p in data}
    for r in results:
        if r["tat"] != r["wt"] + r["bt"]:
            galat.append(f"{nama}: TAT != WT+BT pada {r['pid']}")
        if r["ct"] < at[r["pid"]] + bt[r["pid"]]:
            galat.append(f"{nama}: CT terlalu kecil pada {r['pid']}")
        if r["wt"] < 0 or r["rt"] < 0 or r["rt"] > r["wt"]:
            galat.append(f"{nama}: WT/RT tidak wajar pada {r['pid']}")
    # Gantt tidak tumpang tindih dan total waktu per proses = BT
    for (_, _, e1), (_, s2, _) in zip(gantt, gantt[1:]):
        if s2 < e1:
            galat.append(f"{nama}: segmen Gantt tumpang tindih")
    run = {}
    for pid, s, e in gantt:
        if pid != "IDLE":
            run[pid] = run.get(pid, 0) + (e - s)
    if run != bt:
        galat.append(f"{nama}: total waktu eksekusi != burst time")
    for pid, s, e in gantt:
        if pid != "IDLE" and s < at[pid]:
            galat.append(f"{nama}: {pid} berjalan sebelum tiba")


def main():
    galat, jumlah = [], 0
    data_all = ex.semua_dataset()

    for (s, u), data in data_all.items():
        for nama, fn in list(ex.ALGORITMA.items()) + \
                [(f"RR q={q}", (lambda d, q=q: k.round_robin(d, q))) for q in ex.QUANTUMS]:
            res, g = fn(data)
            label = f"{s}/uji{u}/{nama}"
            cek_invarian(label, data, res, g, galat)

            algo = "RR" if nama.startswith("Round") or nama.startswith("RR") else nama
            q = ex.TIME_QUANTUM if nama == "Round Robin" else \
                int(nama.split("=")[1]) if nama.startswith("RR q=") else 0
            ref = tick_sim(data, algo, q)
            for r in res:
                if ref[r["pid"]] != (r["at"] + r["rt"], r["ct"]):
                    galat.append(f"{label}: beda dengan simulator tick pada {r['pid']}")
            jumlah += 1

    # V1 harus sama dengan hasil Progres I / artikel
    harapan = {"FCFS": (10.00, 14.67, 10.00, 5), "SJF": (9.17, 13.83, 9.17, 5),
               "Priority": (11.67, 16.33, 11.67, 5), "Round Robin": (13.17, 17.83, 5.50, 10)}
    for nama, fn in ex.ALGORITMA.items():
        res, g = fn(k.PROCESSES)
        m = ex.hitung(res, g)
        got = (round(m["awt"], 2), round(m["atat"], 2), round(m["art"], 2), m["cs"])
        if got != harapan[nama]:
            galat.append(f"V1 {nama}: {got} != {harapan[nama]}")

    # jumlah baris CSV
    for path, n in (("hasil_per_uji.csv", 13 * 4), ("hasil_quantum.csv", 13 * 5)):
        with open(path, encoding="utf-8") as f:
            baris = sum(1 for _ in csv.DictReader(f))
        if baris != n:
            galat.append(f"{path}: {baris} baris, seharusnya {n}")

    print(f"Pengecekan: {jumlah} kombinasi (dataset x algoritma/quantum) "
          f"terhadap invarian dan simulator tick.")
    if galat:
        print(f"GAGAL: {len(galat)} masalah")
        for x in galat[:20]:
            print(" -", x)
        sys.exit(1)
    print("SEMUA CEK LULUS")


if __name__ == "__main__":
    main()
