# NIK or KTP Checker for SIPENA

**Final Project AIEN · RMT-002**

**[Tonton atau unduh video demo SIPENA · MP4, 1 menit 24 detik](https://raw.githubusercontent.com/faatihahrs/AIEN-RMT002-FaatihahRahmahSuwandi/main/capstone-sipena/media/demo.mp4)** · [Buka di GitHub](media/demo.mp4)

**[Lihat slide presentasi dengan data sintetis · PDF, 18 halaman](media/slides.pdf)**

Video memperagakan koreksi satu digit NIK, persetujuan HR, laporan Gold, dan pertanyaan lanjutan melalui WhatsApp. Video dan demo terminal memakai dua kumpulan data terpisah yang masing-masing berisi 12 profil sintetis. Hasilnya berbeda karena skenario yang diuji berbeda.

![Contoh percakapan WhatsApp sintetis tentang data yang perlu diperiksa ulang dan tautan ke rincian di SIPENA](media/whatsapp.png)

Bagaimana tim kepegawaian membedakan berkas yang perlu dilengkapi, angka yang perlu diperiksa, dan pasangan NIK–foto yang sudah disetujui? SIPENA membandingkan isian dengan angka pada foto sebelum formulir disimpan. Admin HR kemudian meninjau perubahan. Hanya persetujuan atas **NIK dan isi foto yang sama** yang membuat pasangan itu terverifikasi dalam laporan Gold.

Repositori ini memuat bagian dari proyek yang dapat diuji tanpa akses ke sistem instansi. Seluruh contoh menggunakan data sintetis. Kecocokan angka hanya menunjukkan konsistensi antara isian dan gambar. Pemeriksaan ini tidak membuktikan keaslian KTP, identitas pemilik, atau statusnya di Dukcapil.

## Demo dua menit

Gunakan Python 3.8 atau lebih baru. Dari direktori yang memuat `demo.py`, jalankan dua perintah ini. Demo utama tidak memerlukan internet atau paket tambahan.

```sh
python3 -B demo.py
python3 -B -m unittest -v
```

Di Windows, gunakan `py` bila perintah `python3` tidak tersedia. Perintah pertama mencetak empat bagian JSON. Perintah kedua menjalankan 11 pengujian.

| Tahap | Hasil yang diharapkan pada 12 contoh sintetis |
| --- | --- |
| Bronze | Enam contoh siap dibaca. Dua belum lengkap, dua mempunyai NIK ganda, satu salah format dan satu berkas rusak. |
| Silver | Dari enam contoh, tiga cocok, satu berbeda, dan dua belum terbaca dengan aman. |
| Gold | Satu pasangan terverifikasi, dua menunggu bukti HR dan sembilan perlu tindak lanjut. |
| Simulasi WF6 | Sembilan tindak lanjut terbagi menjadi dua yang perlu dilengkapi dan tujuh yang perlu diperiksa ulang. |

**Coba ubah satu hal.** Di fungsi `examples()` pada `demo.py`, ubah contoh pertama dari `replace(approved, approval=pair(approved))` menjadi `approved`. Jalankan demo kembali. Angka terverifikasi menjadi nol dan jumlah yang menunggu HR menjadi tiga meskipun OCR tetap cocok. Kembalikan baris tersebut sebelum menjalankan pengujian regresi.

## Dua alur dalam aplikasi

```mermaid
flowchart TD
    A[Formulir pegawai] --> B[Periksa NIK dan foto sebelum menyimpan]
    B -->|Berbeda atau tidak terbaca| C[Koreksi isian atau unggah ulang]
    B -->|Cocok dan disimpan| D[Usulan menunggu persetujuan HR]
    D --> E{Keputusan HR}
    E -->|Ditolak| F[Data aktif tetap]
    E -->|Disetujui| G[Perbarui pasangan aktif]
    G --> H[Airflow membaca data aktif dari PostgreSQL]
    I[Pemeriksaan manual] --> H
    H --> J[Bronze · format, duplikasi dan ketersediaan]
    J --> K[Silver · baca angka dan cocokkan bukti HR]
    K --> L{Jumlah konsisten?}
    L -->|Tidak| M[Hentikan publikasi]
    L -->|Ya| N[Gold · ringkasan]
    N --> O[n8n WF6 mengonfirmasi penerimaan]
    O --> P[Dasbor dan jawaban agregat]
    Q[WhatsApp · pengguna berizin] --> R[n8n WF3 · pilih topik laporan]
    R --> P
```

Pada aplikasi, Airflow mengikuti perubahan status pengajuan dan keputusan HR. WF1 dan WF6 mengonfirmasi tahap tersebut. Pemeriksaan data aktif berjalan terpisah setelah persetujuan HR atau saat dipicu manual. Tampilan laporan menunggu konfirmasi WF6.

Untuk pertanyaan seperti **“Berapa yang perlu diperiksa lagi?”**, WF3 menggunakan pencarian topik dan model bahasa lokal untuk memilih kategori. Aplikasi mengambil angkanya dari laporan terkonfirmasi terbaru. Pengguna berwenang membuka rincian pegawai di SIPENA. Teks percakapan dan foto tidak perlu disertakan dalam riwayat WF3.

## Bagian yang dapat diperiksa

| Berkas | Isi dan batas pengujian |
| --- | --- |
| [rules.py](rules.py) | Fungsi inti proyek untuk membaca keluaran Tesseract, mengurutkan 16 kotak digit, menolak hasil bertentangan, merekonsiliasi total dan memecah kategori laporan. Ketergantungan layanan dihilangkan. |
| [demo.py](demo.py) | Dua belas kasus rekaan, simulasi kotak prediksi YOLO, kecocokan pasangan persetujuan dan tanda terima. |
| [test_demo.py](test_demo.py) | Regresi untuk NIK, kepercayaan OCR, geometri digit, konflik, persetujuan, jumlah dan kerahasiaan keluaran. |
| [review_dag.py](orchestration/review_dag.py) | Contoh DAG Airflow 3 dengan lima tugas dan pemicu manual. Hanya jumlah agregat yang diteruskan antartugas. |
| [wf6-synthetic.json](orchestration/wf6-synthetic.json) | Contoh n8n yang diawali Manual Trigger dan memvalidasi ringkasan tetap dari demo. Tidak mengirim pesan. |
| [report.sql](orchestration/report.sql) | Contoh tabel agregat PostgreSQL dan batasan rekonsiliasi. Gunakan hanya pada basis data latihan kosong. |

### OCR lokal pada gambar sintetis

Jika Tesseract 5 dan paket bahasa Inggris `eng` sudah terpasang, jalankan pemeriksaan tambahan berikut.

```sh
python3 -B demo.py --ocr
```

Perintah ini menjalankan Tesseract sungguhan terhadap [teks uji sintetis](fixtures/synthetic.png) dan memeriksa hasil pembacaan. Keluaran yang diharapkan adalah `matched`. File uji memiliki tanda sintetis dan sidik berkasnya diperiksa sebelum OCR. Hasil dapat berbeda menurut versi mesin dan data bahasa. Tidak ada opsi unggah dokumen pribadi.

### Airflow dan n8n secara terpisah

- **Airflow 3** — Tempatkan `demo.py`, `rules.py`, dan `orchestration/review_dag.py` berdampingan di direktori DAG lingkungan latihan. Buka `aien_ktp_synthetic_review`, pilih **Trigger**, lalu periksa hasil tugas `simulate_wf6`. Simulasi berjalan manual tanpa koneksi keluar.
- **n8n** — Di ruang latihan, pilih **Import from File**, buka `orchestration/wf6-synthetic.json`, lalu klik **Execute Workflow**. Node terakhir menghasilkan `digest_ready` dan `delivery_enabled: false`. Ubah angka terverifikasi pada node kedua tanpa mengubah total untuk mencoba penolakan laporan yang tidak seimbang.

Kedua contoh dapat dijalankan sendiri-sendiri. Integrasi antarlayanan, autentikasi, bobot model, aplikasi HR, PostgreSQL operasional, Ollama dan pengiriman WhatsApp tetap berada di lingkungan privat. Demo standar menyimulasikan prediksi model untuk menguji logika keputusan secara konsisten. Hasil dari 12 contoh ini bukan ukuran akurasi model.

## Aturan pembacaan

1. NIK harus terdiri atas 16 digit ASCII. Sistem mempertahankan nol di depan dan menandai seluruh pasangan dengan nomor ganda.
2. Tesseract dan pembaca digit v2 bekerja sebelum melihat angka referensi. Dalam aplikasi, YOLO11n dan YOLO26n membantu menemukan baris NIK.
3. Pembaca v3 hanya mencoba kembali jika baris yang sama terdeteksi, pembacaan utama kurang dari 16 digit, serta tidak ada hasil lengkap atau konflik. Sistem tidak mengisi digit yang hilang dengan angka isian pegawai.
4. Hasil yang bertentangan memerlukan pemeriksaan ulang. Persetujuan kehilangan kecocokan jika angka atau isi berkas berubah.
5. Satu contoh hanya dihitung satu kali. Total Gold harus sama dengan terverifikasi + menunggu HR + perlu tindak lanjut.
