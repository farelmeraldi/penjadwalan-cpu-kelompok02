# ============================================================
# SIMULATOR CPU SCHEDULING
# Algoritma : FCFS, SJF Non-Preemptive, Priority Non-Preemptive,
#             dan Round Robin
# Dataset   : sesuai Artikel Utama (Sitohang dkk., 2026), 6 proses
# Tambahan  : validasi terhadap hasil artikel, jumlah context switch,
#             throughput, CPU utilization, dan variasi time quantum
# ============================================================

# DATASET PROSES (Tabel 1 artikel utama)
# pr = prioritas, nilai LEBIH KECIL berarti prioritas LEBIH TINGGI.
PROCESSES = [
    {"pid": "P1", "at": 0, "bt": 8, "pr": 3},
    {"pid": "P2", "at": 1, "bt": 4, "pr": 1},
    {"pid": "P3", "at": 2, "bt": 2, "pr": 4},
    {"pid": "P4", "at": 3, "bt": 5, "pr": 2},
    {"pid": "P5", "at": 4, "bt": 3, "pr": 5},
    {"pid": "P6", "at": 5, "bt": 6, "pr": 2},
]

# Time Quantum utama untuk Round Robin (sesuai artikel)
TIME_QUANTUM = 3

# Daftar quantum untuk eksperimen variasi (rumusan masalah 2)
QUANTUM_VARIATIONS = [2, 3, 4, 5, 6]

# Nilai yang dilaporkan artikel utama (Tabel 6), untuk validasi.
# Catatan: ART SJF di artikel tertulis 8,17, padahal perhitungan
# yang benar adalah 9,17 (pada SJF non-preemptive RT = WT).
ARTICLE_RESULTS = {
    "FCFS":        {"awt": 10.00, "atat": 14.67, "art": 10.00},
    "SJF":         {"awt": 9.17,  "atat": 13.83, "art": 8.17},
    "Priority":    {"awt": 11.67, "atat": 16.33, "art": 11.67},
    "Round Robin": {"awt": 13.17, "atat": 17.83, "art": 5.50},
}


# ------------------------------------------------------------
# VALIDASI DAN PERHITUNGAN METRIK
# ------------------------------------------------------------
def validate_processes(processes):
    """Memastikan data proses valid dan memiliki PID unik."""
    if not processes:
        raise ValueError("Data proses tidak boleh kosong.")

    pids = [p["pid"] for p in processes]
    if len(pids) != len(set(pids)):
        raise ValueError("PID setiap proses harus unik.")

    for p in processes:
        if p["at"] < 0:
            raise ValueError(f"Arrival Time proses {p['pid']} tidak boleh negatif.")
        if p["bt"] <= 0:
            raise ValueError(f"Burst Time proses {p['pid']} harus lebih dari 0.")


def calculate_metrics(processes, completion_time, first_start):
    """Menghitung CT, TAT, WT, dan RT untuk setiap proses."""
    results = []

    for p in processes:
        pid = p["pid"]
        at = p["at"]
        bt = p["bt"]
        ct = completion_time[pid]

        tat = ct - at          # TAT = CT - AT
        wt = tat - bt          # WT  = TAT - BT
        rt = first_start[pid] - at  # RT = FST - AT

        results.append({
            "pid": pid, "at": at, "bt": bt, "pr": p.get("pr"),
            "ct": ct, "tat": tat, "wt": wt, "rt": rt,
        })

    return results


def summarize(results, gantt):
    """Menghitung rata-rata metrik, context switch, throughput, utilisasi."""
    n = len(results)
    start = min(r["at"] for r in results)
    finish = max(r["ct"] for r in results)
    total_time = finish - start
    busy = sum(e - s for pid, s, e in gantt if pid != "IDLE")

    # Context switch = perpindahan CPU dari satu proses ke proses lain.
    runs = [pid for pid, _, _ in gantt if pid != "IDLE"]
    context_switch = sum(1 for i in range(1, len(runs)) if runs[i] != runs[i - 1])

    return {
        "awt": sum(r["wt"] for r in results) / n,
        "atat": sum(r["tat"] for r in results) / n,
        "art": sum(r["rt"] for r in results) / n,
        "cs": context_switch,
        "throughput": n / total_time,
        "util": busy / total_time * 100,
    }


# ------------------------------------------------------------
# ALGORITMA PENJADWALAN
# ------------------------------------------------------------
def fcfs(processes):
    """FCFS: proses dijalankan berdasarkan Arrival Time paling awal."""
    data = sorted(processes, key=lambda p: (p["at"], p["pid"]))
    time = 0
    completion_time = {}
    first_start = {}
    gantt = []

    for p in data:
        pid = p["pid"]

        if time < p["at"]:
            gantt.append(("IDLE", time, p["at"]))
            time = p["at"]

        start = time
        first_start[pid] = start
        time += p["bt"]
        completion_time[pid] = time
        gantt.append((pid, start, time))

    return calculate_metrics(processes, completion_time, first_start), gantt


def _non_preemptive(processes, key_func):
    """
    Kerangka umum penjadwalan non-preemptive.
    Saat CPU kosong, pilih proses READY dengan nilai key_func terkecil.
    Proses yang sudah berjalan diselesaikan sampai selesai.
    """
    remaining = [p.copy() for p in processes]
    time = 0
    completion_time = {}
    first_start = {}
    gantt = []

    while remaining:
        ready = [p for p in remaining if p["at"] <= time]

        if not ready:
            next_arrival = min(p["at"] for p in remaining)
            gantt.append(("IDLE", time, next_arrival))
            time = next_arrival
            ready = [p for p in remaining if p["at"] <= time]

        selected = min(ready, key=key_func)

        pid = selected["pid"]
        start = time
        first_start[pid] = start
        time += selected["bt"]
        completion_time[pid] = time
        gantt.append((pid, start, time))

        remaining.remove(selected)

    return calculate_metrics(processes, completion_time, first_start), gantt


def sjf_non_preemptive(processes):
    """SJF Non-Preemptive: pilih proses READY dengan Burst Time terkecil."""
    return _non_preemptive(processes, lambda p: (p["bt"], p["at"], p["pid"]))


def priority_non_preemptive(processes):
    """
    Priority Non-Preemptive: pilih proses READY dengan prioritas tertinggi.
    Nilai prioritas lebih kecil = prioritas lebih tinggi.
    Jika prioritas sama, pilih yang datang lebih dulu (FCFS).
    """
    return _non_preemptive(processes, lambda p: (p["pr"], p["at"], p["pid"]))


def round_robin(processes, quantum):
    """
    Round Robin:
    - Proses dijalankan maksimal selama Time Quantum.
    - Jika belum selesai, proses masuk kembali ke belakang Ready Queue.
    - Proses yang datang selama CPU bekerja dimasukkan ke Ready Queue
      lebih dulu daripada proses yang baru saja di-preempt.
    """
    if quantum <= 0:
        raise ValueError("Time Quantum harus lebih dari 0.")

    data = sorted(processes, key=lambda p: (p["at"], p["pid"]))
    remaining = {p["pid"]: p["bt"] for p in data}
    completion_time = {}
    first_start = {}
    gantt = []
    ready_queue = []

    time = 0
    next_process = 0

    while len(completion_time) < len(data):
        while next_process < len(data) and data[next_process]["at"] <= time:
            ready_queue.append(data[next_process]["pid"])
            next_process += 1

        if not ready_queue:
            next_arrival = data[next_process]["at"]
            gantt.append(("IDLE", time, next_arrival))
            time = next_arrival

            while next_process < len(data) and data[next_process]["at"] <= time:
                ready_queue.append(data[next_process]["pid"])
                next_process += 1

        pid = ready_queue.pop(0)

        if pid not in first_start:
            first_start[pid] = time

        start = time
        run_time = min(quantum, remaining[pid])
        time += run_time
        remaining[pid] -= run_time
        gantt.append((pid, start, time))

        while next_process < len(data) and data[next_process]["at"] <= time:
            ready_queue.append(data[next_process]["pid"])
            next_process += 1

        if remaining[pid] > 0:
            ready_queue.append(pid)
        else:
            completion_time[pid] = time

    return calculate_metrics(processes, completion_time, first_start), gantt


# ------------------------------------------------------------
# TAMPILAN
# ------------------------------------------------------------
def display_results(algorithm_name, results, gantt):
    """Menampilkan Gantt Chart, tabel metrik, dan nilai rata-rata."""
    print("\n" + "=" * 78)
    print(algorithm_name)
    print("=" * 78)

    print("Gantt Chart:")
    print(" | ".join(f"{pid} [{s}-{e}]" for pid, s, e in gantt))

    print("\n{:<8}{:>6}{:>6}{:>6}{:>6}{:>8}{:>8}{:>8}".format(
        "PID", "AT", "BT", "PR", "CT", "TAT", "WT", "RT"
    ))
    for r in results:
        print("{:<8}{:>6}{:>6}{:>6}{:>6}{:>8}{:>8}{:>8}".format(
            r["pid"], r["at"], r["bt"], r["pr"], r["ct"],
            r["tat"], r["wt"], r["rt"]
        ))

    s = summarize(results, gantt)
    print(f"\nAverage Waiting Time    : {s['awt']:.2f}")
    print(f"Average Turnaround Time : {s['atat']:.2f}")
    print(f"Average Response Time   : {s['art']:.2f}")
    print(f"Jumlah Context Switch   : {s['cs']}")
    print(f"Throughput              : {s['throughput']:.3f} proses/satuan waktu")
    print(f"CPU Utilization         : {s['util']:.0f}%")


def print_comparison(all_results):
    print("\n" + "=" * 78)
    print("PERBANDINGAN HASIL")
    print("=" * 78)
    print("{:<14}{:>9}{:>9}{:>9}{:>12}{:>12}{:>8}".format(
        "Algoritma", "AWT", "ATAT", "ART", "Ctx Switch", "Throughput", "CPU%"
    ))
    for name, (results, gantt) in all_results.items():
        s = summarize(results, gantt)
        print("{:<14}{:>9.2f}{:>9.2f}{:>9.2f}{:>12}{:>12.3f}{:>7.0f}%".format(
            name, s["awt"], s["atat"], s["art"], s["cs"],
            s["throughput"], s["util"]
        ))


def validate_against_article(all_results):
    """Membandingkan hasil simulator dengan Tabel 6 artikel utama."""
    print("\n" + "=" * 78)
    print("VALIDASI TERHADAP ARTIKEL UTAMA (Tabel 6)")
    print("=" * 78)
    print("{:<14}{:<6}{:>10}{:>10}  {}".format(
        "Algoritma", "Metrik", "Simulator", "Artikel", "Status"
    ))

    for name, (results, gantt) in all_results.items():
        s = summarize(results, gantt)
        for key, label in (("awt", "AWT"), ("atat", "ATAT"), ("art", "ART")):
            sim = round(s[key], 2)
            art = ARTICLE_RESULTS[name][key]
            if abs(sim - art) < 0.01:
                status = "SESUAI"
            else:
                status = "BEDA  <-- cek artikel"
            print("{:<14}{:<6}{:>10.2f}{:>10.2f}  {}".format(
                name, label, sim, art, status
            ))

    print("Catatan: pada SJF non-preemptive, Response Time = Waiting Time,")
    print("sehingga ART SJF yang benar adalah 9,17 (artikel menulis 8,17).")


def quantum_experiment(processes, quantums):
    """Eksperimen pengaruh time quantum pada Round Robin."""
    print("" + "=" * 78)
    print("EKSPERIMEN VARIASI TIME QUANTUM (ROUND ROBIN)")
    print("=" * 78)
    print("{:<10}{:>9}{:>9}{:>9}{:>12}".format(
        "Quantum", "AWT", "ATAT", "ART", "Ctx Switch"
    ))
    for q in quantums:
        results, gantt = round_robin(processes, q)
        s = summarize(results, gantt)
        print("{:<10}{:>9.2f}{:>9.2f}{:>9.2f}{:>12}".format(
            q, s["awt"], s["atat"], s["art"], s["cs"]
        ))


# ------------------------------------------------------------
# PROGRAM UTAMA
# ------------------------------------------------------------
def main():
    validate_processes(PROCESSES)

    print("SIMULATOR CPU SCHEDULING")
    print("Algoritma: FCFS, SJF Non-Preemptive, Priority Non-Preemptive, Round Robin")
    print(f"Round Robin Time Quantum: {TIME_QUANTUM}")
    print("\nDataset proses:")
    print("{:<8}{:>15}{:>15}{:>12}".format("PID", "Arrival Time", "Burst Time", "Priority"))
    for p in PROCESSES:
        print("{:<8}{:>15}{:>15}{:>12}".format(p["pid"], p["at"], p["bt"], p["pr"]))

    all_results = {
        "FCFS": fcfs(PROCESSES),
        "SJF": sjf_non_preemptive(PROCESSES),
        "Priority": priority_non_preemptive(PROCESSES),
        "Round Robin": round_robin(PROCESSES, TIME_QUANTUM),
    }

    titles = {
        "FCFS": "1. FCFS (First Come, First Served)",
        "SJF": "2. SJF (Shortest Job First - Non-Preemptive)",
        "Priority": "3. Priority Scheduling (Non-Preemptive)",
        "Round Robin": f"4. Round Robin (Time Quantum = {TIME_QUANTUM})",
    }
    for name, (results, gantt) in all_results.items():
        display_results(titles[name], results, gantt)

    print_comparison(all_results)
    validate_against_article(all_results)
    quantum_experiment(PROCESSES, QUANTUM_VARIATIONS)


if __name__ == "__main__":
    main()