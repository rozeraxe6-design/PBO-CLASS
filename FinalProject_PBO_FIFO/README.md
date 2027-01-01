# Final Project PBO — Simulasi Page Replacement FIFO

Aplikasi CLI (Command Line Interface) untuk menyimulasikan algoritma **Page Replacement FIFO (First In First Out)** pada manajemen memori, lengkap dengan riwayat simulasi berbasis JSON, pencarian/filter, dan statistik. Proyek ini dibuat untuk memenuhi tugas **Final Project Mata Kuliah Pemrograman Berorientasi Objek (PBO), Universitas Teknokrat Indonesia**.

Aplikasi ditulis dengan **Python murni** dan hanya menggunakan **standard library** (tanpa database eksternal dan tanpa library pihak ketiga).

---

## 1. Identitas Proyek

| Item | Keterangan |
|---|---|
| Judul | Simulasi Algoritma Page Replacement FIFO (First In First Out) |
| Mata Kuliah | Pemrograman Berorientasi Objek (PBO) |
| Program Studi | `[Nama Program Studi]` |
| Kelas | `[Kelas]` |
| Dosen Pengampu | `[Nama Dosen Pengampu]` |
| Tahun Akademik | `[Tahun Akademik]` |
| Institusi | Universitas Teknokrat Indonesia |
| Bahasa Pemrograman | Python 3.10+ (diuji pada Python 3.15.1) |
| Penyimpanan Data | File JSON `Program/Source_Code/data/history.json` |

> **Catatan untuk tim:** nama dan NIM empat anggota sudah diisi. Placeholder yang masih perlu dilengkapi adalah `[Nama Program Studi]`, `[Kelas]`, `[Nama Dosen Pengampu]`, dan `[Tahun Akademik]`. NIM Anggota 3 dan 4 tercatat `0` sesuai data yang diberikan; perbarui bila NIM resmi sudah tersedia.

---

## 2. Anggota dan Pembagian Tugas

| No | Nama | NIM | Peran dan Tanggung Jawab |
|---|---|---|---|
| 1 | Tegar Pratama | `25312062` | Model domain, kontrak abstrak, dan algoritma FIFO (`models/`, `interfaces/`, `algorithms/`) |
| 2 | Muhammad Habibi Argubhi | `25312043` | Validasi input, pengecualian, dan penyimpanan JSON (`validators/`, `repositories/`, `exceptions.py`) |
| 3 | Muhammad Nadif Halim | `0` | Service CRUD, filter, statistik, dan pengujian (`services/`, `filters/`, `tests/`) |
| 4 | Syahirul Umam | `0` | Antarmuka CLI, integrasi program, README, dan laporan PDF (`views/`, `main.py`, `README.md`, `Laporan/`) |

Seluruh anggota bertanggung jawab memahami dan memverifikasi bagian masing-masing serta melakukan uji coba bersama sebelum pengumpulan. NIM Anggota 3 dan 4 dicatat `0` sesuai data yang diberikan; ganti dengan NIM resmi jika sudah tersedia.

---

## 3. Deskripsi Aplikasi

Pada sistem operasi, memori utama dibagi menjadi sejumlah **frame**. Ketika CPU meminta halaman (page) yang belum ada di memori, terjadi **Page Fault** dan halaman harus dimuat. Jika semua frame sudah penuh, salah satu halaman harus digantikan. Algoritma **FIFO** memilih halaman yang **paling lama berada di memori** (paling awal dimuat) untuk digantikan. Page hit tidak mengubah urutan kedatangan halaman.

Aplikasi ini:

1. Menerima urutan halaman yang diminta CPU dan jumlah frame RAM.
2. Memproses setiap permintaan halaman langkah demi langkah.
3. Menampilkan kondisi seluruh frame, status **PAGE HIT / PAGE FAULT**, dan halaman yang digantikan.
4. Menghitung total Page Hit, total Page Fault, serta rasionya.
5. Menyimpan simulasi ke riwayat berbasis JSON.
6. Menyediakan CRUD riwayat, pencarian/filter, dan statistik.

Data contoh awal berisi **4 riwayat simulasi** (lihat [Bagian 11](#11-data-contoh-awal)) agar fitur riwayat, filter, dan statistik dapat langsung dicoba. File tersebut dapat dikosongkan kapan saja.

---

## 4. Fitur Aplikasi

| Kode | Fitur | Keterangan |
|---|---|---|
| F-01 | **Simulasi FIFO** | Input urutan halaman dan jumlah frame; validasi; tabel proses; halaman masuk dan digantikan; total hit/fault; hit ratio; fault ratio |
| F-02 | **Tambah riwayat** | Setelah simulasi, pengguna dapat menyimpan hasil beserta catatan opsional (maks. 200 karakter) |
| F-03 | **Lihat riwayat** | Menampilkan seluruh riwayat dalam tabel ringkas dan detail lengkap per riwayat (tabel simulasi tersimpan) |
| F-04 | **Ubah riwayat** | Mengubah catatan riwayat. ID, waktu, dan hasil simulasi tidak diubah untuk menjaga integritas arsip |
| F-05 | **Hapus riwayat** | Menghapus riwayat berdasarkan ID setelah konfirmasi `y/n` |
| F-06 | **Cari & filter** | Berdasarkan ID, jumlah frame, jumlah Page Fault, tanggal simulasi, atau kombinasi semuanya (logika AND) |
| F-07 | **Statistik** | Total simulasi, rata-rata Page Hit, rata-rata Page Fault, simulasi dengan fault paling sedikit/terbanyak, dan persentase keberhasilan Page Hit |
| F-08 | **Penanganan error** | Input tidak valid, file JSON belum ada/rusak, ID tidak ditemukan, dan kegagalan baca/tulis ditangani tanpa menghentikan program |

### Menu Utama

```text
============================================================
               SIMULASI PAGE REPLACEMENT FIFO
       First In First Out (FIFO) - Final Project PBO
============================================================
1. Jalankan Simulasi FIFO
2. Lihat Riwayat Simulasi
3. Detail Riwayat
4. Ubah Catatan Riwayat
5. Hapus Riwayat
6. Cari & Filter Riwayat
7. Statistik Simulasi
0. Keluar
------------------------------------------------------------
Pilih menu [0-7]:
```

---

## 5. Penerapan Konsep OOP

| Konsep | Implementasi Nyata | File Utama |
|---|---|---|
| **Class dan Object** | `Simulation`, `FrameManager`, `MemoryFrame`, `SimulationStep`, `SimulationResult`, `HistoryRecord`, `SimulationStatistics`, dan objek layanan lainnya | `models/`, `services/` |
| **Encapsulation** | Atribut privat `_nama`, properti hanya-baca (`page_number`, `frames`, `total_page_hits`, dan lain-lain), mutasi terkontrol melalui `load()`, `replace()`, `with_note()`; `FrameManager` tidak membuka list internal | `models/` |
| **Inheritance** | `FIFOAlgorithm` mewarisi `PageReplacementAlgorithm`; `JsonHistoryRepository` mewarisi `HistoryRepository`; validator dan filter mewarisi kelas abstraknya | `algorithms/`, `repositories/`, `validators/`, `filters/` |
| **Polymorphism** | `Simulation` memanggil `select_victim()` melalui tipe abstrak; `CompositeFilter` memanggil `matches()` pada filter berbeda; service memanggil `validate()` pada validator berbeda; `HistoryRepository` dapat diganti implementasinya | `models/simulation.py`, `filters/history_filters.py`, `validators/` |
| **Abstraction** | Kelas abstrak dengan `ABC` dan `@abstractmethod`: `PageReplacementAlgorithm`, `HistoryRepository`, `BaseValidator`, `HistoryFilter` | `interfaces/`, `validators/base_validator.py`, `filters/history_filters.py` |
| **Aggregation** | `Simulation` ◇── `PageReplacementAlgorithm`; `HistoryService` dan `StatisticsService` ◇── `HistoryRepository`; `CompositeFilter` ◇── daftar `HistoryFilter`; `Application` ◇── service dan view. Komposisi kuat: `Simulation` ◆── `FrameManager` ◆── `MemoryFrame`, `HistoryRecord` ◆── `SimulationResult` ◆── `SimulationStep` | `models/`, `services/`, `views/` |

### Kontrak Abstrak

```python
class PageReplacementAlgorithm(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def select_victim(self, frame_manager: FrameManager) -> MemoryFrame: ...
```

`Simulation` menjalankan alur umum (page hit, frame kosong, frame penuh, pencatatan langkah), sedangkan `FIFOAlgorithm` hanya menentukan kebijakan pemilihan korban: frame dengan `loaded_at_step` terkecil. Karena bergantung pada abstraksi, algoritma lain dapat ditambahkan sebagai subclass baru tanpa mengubah `Simulation` (diuji dengan algoritma tiruan pada unit test).

---

## 6. Arsitektur dan Struktur Folder

### Alur Arsitektur

```text
main.py (composition root)
   │
   ▼
views/application.py ──► services/ ──► interfaces/ (ABC) ◄── implementasi
   │                         │                                  │
   ▼                         ├──► models/                       ├── algorithms/fifo.py
views/console_view.py        ├──► validators/                   └── repositories/json_history_repository.py
                             ├──► filters/                                 │
                             └──► models/                                  ▼
                                                              data/history.json
```

- **models** — entitas dan aturan data; tidak bergantung pada CLI atau JSON.
- **interfaces** — kontrak abstrak (`PageReplacementAlgorithm`, `HistoryRepository`).
- **algorithms** — implementasi kebijakan FIFO.
- **validators** — parsing dan validasi input pengguna.
- **filters** — objek kriteria pencarian/filter (Strategy + Composite).
- **repositories** — baca/tulis JSON secara atomik.
- **services** — orkestrasi alur bisnis (simulasi, CRUD/filter, statistik).
- **views** — tampilan terminal dan pengendali menu; `Application` menangkap error agar program tetap berjalan.
- **main.py** — merakit seluruh dependensi.

### Struktur Folder

```text
FinalProject_PBO_FIFO/
├── Program/
│   └── Source_Code/
│       ├── main.py
│       ├── exceptions.py
│       ├── models/
│       │   ├── __init__.py
│       │   ├── memory_frame.py
│       │   ├── frame_manager.py
│       │   ├── simulation_step.py
│       │   ├── simulation_result.py
│       │   ├── simulation.py
│       │   ├── history_record.py
│       │   └── statistics.py
│       ├── interfaces/
│       │   ├── __init__.py
│       │   ├── page_replacement.py
│       │   └── history_repository.py
│       ├── algorithms/
│       │   ├── __init__.py
│       │   └── fifo.py
│       ├── validators/
│       │   ├── __init__.py
│       │   ├── base_validator.py
│       │   └── validators.py
│       ├── filters/
│       │   ├── __init__.py
│       │   └── history_filters.py
│       ├── repositories/
│       │   ├── __init__.py
│       │   └── json_history_repository.py
│       ├── services/
│       │   ├── __init__.py
│       │   ├── simulation_service.py
│       │   ├── history_service.py
│       │   └── statistics_service.py
│       ├── views/
│       │   ├── __init__.py
│       │   ├── console_view.py
│       │   └── application.py
│       ├── data/
│       │   └── history.json
│       └── tests/
│           ├── __init__.py
│           ├── test_simulation_fifo.py
│           ├── test_validators.py
│           ├── test_json_repository.py
│           ├── test_history_service.py
│           ├── test_filters_statistics.py
│           └── test_application.py
├── Laporan/
│   └── Laporan_Final_Project_PBO.pdf
├── README.md
└── .gitignore
```

Setiap file memiliki satu tanggung jawab utama. Tidak ada logika bisnis di dalam view, tidak ada tampilan di dalam model, dan tidak ada akses file JSON di luar repository.

---

## 7. Instalasi

### Prasyarat

- Python **3.10 atau lebih baru** (proyek diuji pada Python 3.15.1).
- Terminal: PowerShell, Command Prompt, atau terminal lain.
- Tidak ada paket tambahan yang perlu dipasang (`pip install` tidak diperlukan).

### Langkah

1. Salin folder `FinalProject_PBO_FIFO` ke komputer.
2. Buka terminal di folder proyek.
3. Periksa versi Python:

   ```bash
   python --version
   ```

   Jika perintah `python` tidak tersedia, coba `py --version`.

4. (Opsional) Pastikan file data tersedia di `Program/Source_Code/data/history.json`. Jika file tersebut dihapus, aplikasi akan membuatnya kembali secara otomatis saat pertama kali mengakses riwayat.

---

## 8. Cara Menjalankan Program

Dari folder akar proyek (`FinalProject_PBO_FIFO`):

```bash
python Program/Source_Code/main.py
```

Atau masuk ke folder kode sumber terlebih dahulu:

```bash
cd Program/Source_Code
python main.py
```

Program akan menampilkan menu utama. Ketik angka menu lalu tekan **Enter**.

### Contoh Sesi Simulasi FIFO

Input:

```text
Urutan halaman CPU: 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5
Jumlah frame RAM   : 3
```

Keluaran:

```text
============================================================
               SIMULASI PAGE REPLACEMENT FIFO
============================================================
Urutan halaman  : 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5
Jumlah frame    : 3

| Page | Frame 1 | Frame 2 | Frame 3 | Status     | Digantikan |
|------|---------|---------|---------|------------|------------|
| 1    | 1       | -       | -       | PAGE FAULT | -          |
| 2    | 1       | 2       | -       | PAGE FAULT | -          |
| 3    | 1       | 2       | 3       | PAGE FAULT | -          |
| 4    | 4       | 2       | 3       | PAGE FAULT | 1          |
| 1    | 4       | 1       | 3       | PAGE FAULT | 2          |
| 2    | 4       | 1       | 2       | PAGE FAULT | 3          |
| 5    | 5       | 1       | 2       | PAGE FAULT | 4          |
| 1    | 5       | 1       | 2       | PAGE HIT   | -          |
| 2    | 5       | 1       | 2       | PAGE HIT   | -          |
| 3    | 5       | 3       | 2       | PAGE FAULT | 1          |
| 4    | 5       | 3       | 4       | PAGE FAULT | 2          |
| 5    | 5       | 3       | 4       | PAGE HIT   | -          |

============================================================
TOTAL PAGE HIT   : 3
TOTAL PAGE FAULT : 9
HIT RATIO        : 25.00%
FAULT RATIO      : 75.00%
============================================================
Simpan hasil simulasi ke riwayat? (y/n): y
Catatan riwayat (opsional, kosongkan jika tidak ada): Contoh soal dari modul
[INFO] Riwayat berhasil disimpan dengan ID SIM-0005.
```

> Kolom **Digantikan** berisi nomor halaman yang dikeluarkan dari frame, atau `-` jika tidak ada penggantian (frame masih kosong atau Page Hit).

### Panduan Menu

| Menu | Langkah | Catatan |
|---|---|---|
| 1 | Masukkan urutan halaman, jumlah frame, lalu jawab `y/n` untuk menyimpan | Jika memilih `y`, isi catatan (boleh kosong). Hasil tetap ditampilkan meskipun tidak disimpan |
| 2 | Langsung menampilkan tabel seluruh riwayat | Ringkasan: ID, waktu, frame, jumlah halaman, hit, fault, rasio, catatan |
| 3 | Masukkan ID, misalnya `SIM-0001` | Menampilkan metadata dan tabel simulasi lengkap dari riwayat |
| 4 | Masukkan ID lalu catatan baru | Catatan kosong akan menghapus catatan. Hasil simulasi tidak diubah |
| 5 | Masukkan ID, lalu konfirmasi `y/n` | Jika `n`, penghapusan dibatalkan |
| 6 | Isi satu atau beberapa kriteria; kosongkan yang tidak dipakai | Semua kriteria digabung dengan AND. Jika semua kosong, seluruh riwayat ditampilkan |
| 7 | Langsung menampilkan statistik | Memakai seluruh riwayat yang tersimpan |
| 0 | Keluar dari aplikasi | |

### Aturan Input

| Data | Aturan | Contoh Valid | Contoh Tidak Valid |
|---|---|---|---|
| Urutan halaman | Bilangan bulat ≥ 0, dipisahkan koma dan/atau spasi, minimal satu halaman, duplikat boleh | `1, 2, 3`, `0 4 5`, `7,7,8` | `1, a, 3`, `1.5`, `-1`, kosong |
| Jumlah frame | Bilangan bulat ≥ 1 | `1`, `3`, `+4` | `0`, `-2`, `2.5`, `abc`, kosong |
| Jumlah Page Fault (filter) | Bilangan bulat ≥ 0 | `0`, `9` | `-1`, `abc` |
| Tanggal (filter) | `DD-MM-YYYY` (utama) atau `YYYY-MM-DD`, harus tanggal kalender yang sah | `31-12-2026`, `2027-01-01` | `31-02-2026`, `abc` |
| ID riwayat | Tidak peka huruf besar/kecil; spasi di awal/akhir diabaikan | `SIM-0001`, `sim-0001` | kosong |
| Catatan | Opsional, maksimal 200 karakter; spasi berlebih dirapikan | `Contoh soal` | 201 karakter |

### Pencarian dan Filter

Menu **6** meminta empat kriteria secara berurutan:

```text
Cari berdasarkan ID (kosongkan = lewati): 
Filter jumlah frame (kosongkan = lewati): 3
Filter jumlah Page Fault (kosongkan = lewati): 
Filter tanggal DD-MM-YYYY (kosongkan = lewati): 
```

Semua kriteria yang diisi harus terpenuhi sekaligus (**AND**). Contoh: `frame = 3` dan `Page Fault = 6` akan menampilkan riwayat dengan 3 frame **dan** 6 Page Fault. Pencarian ID yang tidak ada akan menghasilkan pesan "Tidak ada riwayat yang cocok", bukan error.

### Statistik

| Statistik | Cara Perhitungan |
|---|---|
| Total simulasi | Banyaknya riwayat tersimpan |
| Rata-rata Page Hit | Jumlah seluruh Page Hit ÷ jumlah simulasi |
| Rata-rata Page Fault | Jumlah seluruh Page Fault ÷ jumlah simulasi |
| Page Fault paling sedikit / banyak | Nilai minimum/maksimum `total_page_faults`; jika seri, dipilih riwayat yang lebih dahulu tersimpan |
| Persentase keberhasilan Page Hit | (Total Page Hit ÷ total seluruh permintaan halaman) × 100% |

Jika riwayat kosong, statistik menampilkan nilai 0 dan tanda `-` untuk riwayat fault terkecil/terbesar.

---

## 9. Penanganan Error

| Kondisi | Perilaku Aplikasi |
|---|---|
| Input bukan angka / desimal / kosong | `[ERROR]` dengan pesan spesifik, lalu kembali ke menu |
| Jumlah frame < 1 | `[ERROR] Jumlah frame RAM minimal 1.` |
| Urutan halaman kosong | `[ERROR] Urutan halaman tidak boleh kosong.` |
| Halaman negatif | `[ERROR] Nomor halaman tidak boleh negatif: ...` |
| File `history.json` belum ada | Dibuat otomatis dengan skema kosong (`schema_version: 1`, `records: []`) |
| File JSON rusak / skema salah / total tidak konsisten | `StorageError` ditampilkan sebagai `[ERROR]`; **file tidak ditimpa** agar data tidak hilang |
| Gagal membaca/menulis file | `[ERROR] Gagal membaca/menyimpan ...`; program tetap berjalan |
| ID riwayat tidak ditemukan | `[ERROR] Riwayat dengan ID 'SIM-xxxx' tidak ditemukan.` |
| Jawaban konfirmasi bukan `y/n` | Diminta ulang sampai jawaban dikenali |
| `Ctrl+C` / akhir input (EOF) | Program berhenti dengan rapi disertai pesan |

Penulisan file dilakukan secara **atomik**: data ditulis ke file sementara `history.json.tmp`, di-`fsync`, lalu dipindahkan dengan `os.replace()`. Jika terjadi kegagalan di tengah penulisan, file lama tidak rusak.

---

## 10. Format Data JSON

Lokasi: `Program/Source_Code/data/history.json`

```json
{
  "schema_version": 1,
  "records": [
    {
      "id": "SIM-0001",
      "created_at": "2026-12-30T09:15:00+07:00",
      "note": "Contoh soal modul (3 frame)",
      "algorithm": "FIFO",
      "frame_count": 3,
      "page_sequence": [1, 2, 3],
      "steps": [
        {
          "step": 1,
          "page": 1,
          "frames": [1, null, null],
          "status": "PAGE FAULT",
          "evicted_page": null
        }
      ],
      "total_page_hits": 0,
      "total_page_faults": 1,
      "hit_ratio": 0.0,
      "fault_ratio": 100.0
    }
  ]
}
```

> Cuplikan di atas disederhanakan (`steps` hanya satu langkah) agar mudah dibaca. File sebenarnya menyimpan seluruh langkah simulasi.

Keterangan:

- ID dibuat otomatis dengan format `SIM-0001`, `SIM-0002`, dan seterusnya.
- `created_at` disimpan dalam ISO 8601 lengkap dengan offset zona waktu lokal; presisi detik.
- `steps[].frames` adalah potret seluruh frame setelah langkah diproses; `null` berarti frame kosong dan ditampilkan sebagai `-`.
- `steps[].evicted_page` berisi halaman yang digantikan, atau `null`.
- `total_page_hits`, `total_page_faults`, `hit_ratio`, dan `fault_ratio` disimpan untuk keterbacaan. Saat memuat ulang, total hit/fault **diverifikasi** terhadap `steps`; jika tidak konsisten, file dianggap rusak. Rasio aktif selalu dihitung ulang dari langkah.
- Metadata `schema_version` memungkinkan pengembangan format di masa depan.

### Mengosongkan Data Riwayat

Untuk memulai dari riwayat kosong, hentikan aplikasi lalu ganti isi `Program/Source_Code/data/history.json` dengan:

```json
{
  "schema_version": 1,
  "records": []
}
```

---

## 11. Data Contoh Awal

File `data/history.json` pada paket ini berisi empat simulasi contoh yang valid:

| ID | Waktu | Frame | Urutan Halaman | Hit | Fault | Hit % | Catatan |
|---|---|---|---|---|---|---|---|
| SIM-0001 | 30-12-2026 09:15:00 | 3 | 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5 | 3 | 9 | 25.00% | Contoh soal modul (3 frame) |
| SIM-0002 | 31-12-2026 10:20:00 | 3 | 1, 2, 3, 4, 5, 6 | 0 | 6 | 0.00% | Semua halaman page fault |
| SIM-0003 | 01-01-2027 08:00:00 | 2 | 1, 2, 1, 2, 1, 2 | 4 | 2 | 66.67% | Banyak page hit |
| SIM-0004 | 01-01-2027 08:30:00 | 1 | 7, 7, 8, 8, 7 | 2 | 3 | 40.00% | Simulasi satu frame |

Dengan data tersebut, menu **7 (Statistik)** akan menampilkan: total 4 simulasi, rata-rata 2,25 Page Hit, rata-rata 5,00 Page Fault, fault paling sedikit pada `SIM-0003` (2 fault), fault paling banyak pada `SIM-0001` (9 fault), dan persentase keberhasilan Page Hit `(9 / 29) × 100% = 31,03%`. Data ini juga dipakai untuk mendemonstrasikan filter:

- ID `SIM-0002` → satu riwayat.
- Jumlah frame `3` → `SIM-0001` dan `SIM-0002`.
- Jumlah Page Fault `2` → `SIM-0003`.
- Tanggal `31-12-2026` → `SIM-0002`.
- Kombinasi frame `3` + Page Fault `6` → `SIM-0002`.

---

## 12. Pengujian

Pengujian memakai modul **`unittest`** dari standard library. Seluruh pengujian menggunakan direktori sementara sehingga **tidak mengubah** `data/history.json`.

### Cara Menjalankan Pengujian

```bash
cd Program/Source_Code
python -m unittest discover -s tests -v
```

Atau dari folder akar proyek:

```bash
python -m unittest discover -s Program/Source_Code/tests -t Program/Source_Code -v
```

### Ringkasan Hasil

- **54 unit & integration test** — **semua lulus (OK)**.
- Waktu eksekusi sekitar 1 detik pada mesin pengujian.

| File Pengujian | Jumlah | Cakupan |
|---|---:|---|
| `test_simulation_fifo.py` | 11 | Simulasi FIFO normal (3 hit, 9 fault), semua halaman fault, page hit, urutan FIFO tidak diperbarui saat hit, frame satu, halaman 0, eksekusi ulang, validasi argumen langsung, polimorfisme algoritma, serialisasi langkah |
| `test_validators.py` | 13 | Urutan halaman, jumlah frame, jumlah Page Fault, tanggal, catatan, kontrak `BaseValidator` |
| `test_json_repository.py` | 7 | File belum ada dibuat otomatis, round-trip simpan/baca, ID berikutnya, update/hapus, JSON rusak tidak ditimpa, variasi struktur tidak valid, kegagalan baca/tulis |
| `test_history_service.py` | 7 | Tambah, daftar, ambil, ubah catatan, hapus, ID tidak ditemukan, validasi catatan, propagasi error penyimpanan |
| `test_filters_statistics.py` | 12 | Filter ID, frame, fault, tanggal, kombinasi AND, kriteria kosong, input filter tidak valid, statistik riwayat kosong/berisi, aturan seri, validasi kontrak filter |
| `test_application.py` | 4 | Integrasi menu CLI: input salah berulang tanpa crash, JSON rusak tetap ditangani, alur CRUD + filter + statistik, filter kosong |

### Nilai Acuan FIFO

| Kasus | Urutan Halaman | Frame | Hit | Fault | Hit % | Fault % |
|---|---|---:|---:|---:|---:|---:|
| Contoh soal | `1,2,3,4,1,2,5,1,2,3,4,5` | 3 | 3 | 9 | 25.00% | 75.00% |
| Semua fault | `1,2,3,4,5,6` | 3 | 0 | 6 | 0.00% | 100.00% |
| Banyak hit | `1,2,1,2,1,2` | 2 | 4 | 2 | 66.67% | 33.33% |
| Satu frame | `7,7,8,8,7` | 1 | 2 | 3 | 40.00% | 60.00% |

Untuk contoh soal, halaman yang digantikan berturut-turut adalah `1, 2, 3, 4, 1, 2` pada langkah ke-4, 5, 6, 7, 10, dan 11. Page hit terjadi pada langkah ke-8 (halaman 1), ke-9 (halaman 2), dan ke-12 (halaman 5).

---

## 13. Dokumentasi dan Laporan

- **README.md** (file ini) memuat identitas proyek, anggota, pembagian tugas, fitur, konsep OOP, instalasi, cara menjalankan, format data, dan dokumentasi aplikasi.
- **Laporan/Laporan_Final_Project_PBO.pdf** memuat laporan lengkap: pendahuluan, deskripsi dan fitur, arsitektur dan struktur modular, penjelasan enam konsep PBO, cara menjalankan, hasil pengujian, pembagian tugas empat anggota, penggunaan AI, serta kesimpulan dan saran.

### Penggunaan AI

Dalam pengembangan proyek ini, tim dibantu oleh asisten AI untuk:

1. Menyusun analisis kebutuhan dan rancangan arsitektur/class diagram.
2. Membantu menulis kode modular, komentar, dan pesan kesalahan berbahasa Indonesia.
3. Menyusun skenario pengujian dan dokumentasi (README serta laporan).

Seluruh kode hasil bantuan AI telah diperiksa, dijalankan, dan diuji ulang oleh tim. Keputusan akhir mengenai desain, kode, dan isi laporan tetap berada pada tim penyusun.

---

## 14. Pemecahan Masalah (Troubleshooting)

| Gejala | Penyebab Umum | Solusi |
|---|---|---|
| `python` tidak dikenali | Python belum ada di `PATH` | Gunakan `py`, atau tambahkan instalasi Python ke `PATH` |
| `ModuleNotFoundError` saat menjalankan `main.py` | Menjalankan file dengan cara yang mengubah direktori kerja | Jalankan dari folder `Program/Source_Code` (`python main.py`) atau dari akar proyek (`python Program/Source_Code/main.py`) |
| `ModuleNotFoundError` saat menjalankan test | Perintah test dijalankan dari folder yang salah | Ikuti perintah pada [Bagian 12](#12-pengujian) |
| `[ERROR] File riwayat ... berisi JSON yang rusak` | Isi `history.json` tidak valid | Perbaiki JSON, pulihkan dari cadangan, atau kosongkan dengan skema awal. Aplikasi tidak menimpa file rusak secara otomatis |
| `[ERROR] Gagal menyimpan data riwayat ...` | Folder tidak dapat ditulis, file terkunci program lain, atau path tidak valid | Tutup program yang mengunci file dan periksa izin tulis folder `data` |
| Tabel terlalu lebar | Jumlah frame sangat banyak | Kurangi jumlah frame; tabel akan menyesuaikan lebar secara otomatis |
| Data contoh ingin dihapus | Ingin memulai dari nol | Ganti isi `history.json` dengan skema kosong pada [Bagian 10](#10-format-data-json) |

---

## 15. Ringkasan Alur Program

```text
Mulai
  │
  ▼
Tampilkan menu utama ──► pilihan tidak valid ──► tampilkan error ──┐
  │                                                                 │
  ├─ 1 ─► input halaman & frame ─► validasi ─► Simulation(FIFO).run()
  │        └─ gagal validasi ──► tampilkan error ───────────────────┤
  │        └─ berhasil ─► tampilkan tabel & ringkasan ─► simpan?    │
  │                              ├─ ya ─► HistoryService.create_record()
  │                              └─ tidak ─► selesai                │
  ├─ 2/3 ─► tampilkan riwayat / detail ─────────────────────────────┤
  ├─ 4 ─► ubah catatan ─► simpan JSON ──────────────────────────────┤
  ├─ 5 ─► konfirmasi ─► hapus ─► simpan JSON ───────────────────────┤
  ├─ 6 ─► validasi kriteria ─► CompositeFilter.apply() ─────────────┤
  ├─ 7 ─► StatisticsService.calculate() ─────────────────────────────┤
  └─ 0 ─► selesai ◄──────────────────────────────────────────────────┘
```

Semua kesalahan yang diperkirakan (`AppError`) ditangkap di `Application.run()`, ditampilkan sebagai `[ERROR] ...`, lalu program kembali ke menu. Kesalahan tak terduga juga ditangkap agar aplikasi tidak berhenti mendadak; `Ctrl+C` dan akhir input ditangani dengan rapi di `main.py`.
