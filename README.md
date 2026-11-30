# Simulator Penjadwalan CPU - Kelompok 02

Simulasi FCFS, SJF Non-Preemptive, Priority Non-Preemptive, dan Round Robin,
beserta eksperimen 4 skenario beban kerja (S1-S4) x 3 uji dan variasi
time quantum (2-6).

## Kebutuhan
- Python 3.8+
- matplotlib (`pip install matplotlib`), hanya untuk grafik

## Cara menjalankan (urut, dari folder ini)
1. `python Kode_kelompok_2.py`  : simulasi dataset artikel + validasi
2. `python skenario.py`         : membuat dataset_skenario.csv
3. `python eksperimen.py`       : menghasilkan 3 file CSV hasil
4. `python cek_sanity.py`       : verifikasi invarian dan simulator tick
5. `python grafik.py`           : membuat grafik PNG

## Isi berkas
| Berkas | Keterangan |
|---|---|
| Kode_kelompok_2.py | Simulator utama (inti algoritma) |
| skenario.py | Generator dataset skenario (seed 1, 2, 3) |
| eksperimen.py | Menjalankan semua skenario dan variasi quantum |
| cek_sanity.py | Pengecekan kebenaran hasil |
| grafik.py | Pembuat grafik dari hasil_ringkasan.csv |
| dataset_skenario.csv | Dataset 4 skenario x 3 uji |
| hasil_*.csv | Hasil eksperimen |
| grafik_*.png | Grafik hasil |
