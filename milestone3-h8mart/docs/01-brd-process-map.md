# 01 · BRD dan translasi proses H8Mart

Pemilik: Faatihah Rahmah Suwandi. Versi 10 Desember 2026. Lingkungan: local dan VPS HTTPS. Data, merchant dan pembayaran adalah simulasi.

Pola mengikuti [hands-on P3W3D3](https://github.com/H8-AIEN/hol_phase3_week3_day3/) pada commit `e5d099660539ba65a11b543bc8c54fe4f46f0902`: BRD, as-is, tabel elemen, translasi, titik manusia, to-be dan playback. Kasus garansi di lab tidak dipindahkan menjadi kebutuhan H8Mart. Sumber H8Mart adalah skenario dan guide milestone, bukan wawancara stakeholder yang belum dilakukan.

## 1. BRD ringkas

| Item | Isi H8Mart | Sumber / status |
| --- | --- | --- |
| Masalah bisnis | Stok terlambat/gagal, kompensasi manual, refund dapat ganda, CS menarik data manual, proses berhenti tanpa diketahui. | [Skenario masalah 1–5](../README.md#1-skenario). Lima masalah bersumber, bukan hasil wawancara baru. |
| Tujuan dan ukuran keberhasilan | Stok tanpa duplikat, keputusan order eksplisit, payment tepat sekali pada replay, jawaban terikat data, kegagalan terlihat. Ukuran uji: 205 unique stock keys, HTTP 200/409/503/422, delta payment replay 0, merchant scope tidak bocor. | [Hasil akhir kasus](../README.md#hasil-akhir-yang-harus-bisa-ditunjukkan), [audit dan uji VPS](../evidence/deploy/CLOSEOUT-PROGRESS.md). Penghematan bisnis nyata belum diukur. |
| Stakeholder dan actor | Pelanggan/aplikasi, merchant, Ops, Finance, CS, kurir, pemilik instance. | Skenario dan tabel Satu hari di H8Mart. Kurir merupakan sumber event, bukan pengguna dashboard baru. |
| Volume dan frekuensi | 12 merchant, sync tiap 15 menit, digest 07.00 Asia/Jakarta. Fixture 162 order pada 2026-12-02. Beban bulanan dan gaji masih asumsi ROI. | [Skenario](../README.md#1-skenario), [desain dan ROI](02-desain-solusi-roi.md). Saat assessment schedules sengaja disabled, webhooks tetap published. |
| BR1: order dan stok | Order hanya diterima jika kontrak valid, stok confirmed dan cukup. Equivalent replay mengembalikan hasil lama. Konflik isi order ID 409. | [WF1 guide](../guide/wf1-stock-sync-order-intake.md), tambahan desain confirmation/idempotency pada [safeguards](06-safeguards.md). Tidak ada reservasi/decrement stok. |
| BR2: kompensasi | Voucher telat: 1–15 menit Rp10.000, 16–30 Rp20.000, >30 Rp30.000. Refund hanya failed + captured, nominal stored total. Refund >Rp100.000 perlu Finance. | [WF4 guide](../guide/wf4-compensation-refund.md) menetapkan kebutuhan policy, [policy peserta](wf4-policy.md) menetapkan angka. Angka tersebut pilihan peserta, bukan persetujuan bisnis eksternal. |
| BR3: bantuan dan exception | AI membaca own-shop via MCP. Semua pembelian dan jawaban tidak aman/escalation masuk CS. Retry gagal menghasilkan dead-letter dan Ops alert. | [WF2](../guide/wf2-merchant-data-tools.md), [WF3](../guide/wf3-ai-merchant-assistant.md), [WF5](../guide/wf5-reliability-monitoring.md), [safeguards](06-safeguards.md). |
| Dalam scope | WF1–WF5, supporting delivery/chat/review workflows, PostgreSQL, Mock APIs, MCP, Telegram, Kuma, HTTPS, evidence dan dokumentasi. | [Tugas milestone](../guide/tasks.md). |
| Di luar scope | Uang nyata, checkout lewat chat, reservasi/decrement stok, perubahan harga, rekonsiliasi inventori nyata, prediksi penjualan dan high availability. | Batas solusi peserta. Full restore host baru dan billing token lengkap belum diverifikasi. |

## 2. Process map as-is

Baseline manual adalah rekonstruksi dari skenario H8Mart, **belum divalidasi lewat wawancara**. Detail siapa melakukan klik tertentu merupakan asumsi pemetaan. Lane menunjukkan pemilik aktivitas. Decision S2/O2/F2/A3 memiliki jalur alternatif berlabel.

![Peta as-is](process-maps/process-map-as-is.png)

Sumber editable: [draw.io](process-maps/h8mart-business-process.drawio). Halaman `asis`, `stock`, `finance` dan `merchant` dapat dibuka di diagrams.net. PNG overview meringkas kelompok kode; Mermaid dan tabel di bawah memuat traceability lengkap. PNG adalah diagram desain, bukan screenshot eksekusi.

```mermaid
flowchart TB
 subgraph OPS["Ops: stock dan order"]
 S0([S0 Laporan stok]) --> S1[S1 Ambil dan salin stok manual] --> S2{S2 Laporan dapat dipercaya?}
 S2 -->|Ya| S3[S3 Cocokkan katalog dan catat]
 S2 -->|Tidak| E1[E1 Ops hubungi merchant dan investigasi]
 O0([O0 Order aplikasi]) --> O1[O1 Cek detail manual] --> O2{O2 Stok diketahui dan cukup?}
 S3 -. referensi .-> O2
 O2 -->|Ya| O3([O3 Terima order])
 O2 -->|Tidak| OE[O3 Tolak atau minta koreksi]
 S3 --> R1[R1 Susun digest manual]
 end
 subgraph FIN["Finance: compensation"]
 F0([F0 Event telat atau gagal]) --> F1[F1 Cek order dan hitung nominal manual] --> F2{F2 Refund besar?}
 F2 -->|Ya| F3[F3 Finance review]
 F2 -->|Tidak| F4[F4 Bayar dan salin referensi]
 F3 -->|Setuju| F4
 F3 -->|Tolak| F5([F5 Beri keputusan])
 F4 --> F5
 end
 subgraph CS["CS: merchant support"]
 A0([A0 Pertanyaan merchant]) --> A1[A1 Tarik data manual] --> A2[A2 Tulis jawaban manual] --> A3{A3 Data dan kewenangan cukup?}
 A3 -->|Ya| A5([A5 Kirim jawaban])
 A3 -->|Tidak| A4[A4 CS tindak lanjuti] --> A5
 end
```

## 3. Tabel elemen process map

| Kode | Notasi | Actor baseline | Langkah |
| --- | --- | --- | --- |
| S0 | Start | Merchant / Ops | Laporan stok atau jadwal sinkron |
| S1 | Process | Ops | Mengambil dan merapikan stok merchant |
| S2 | Decision | Ops | Apakah laporan stok dapat dipercaya? |
| S3 | Process | Ops | Mencocokkan katalog dan mencatat ringkasan |
| O0 | Start | Pelanggan / aplikasi | Mengirim order |
| O1 | Process | Ops | Memeriksa kelengkapan order |
| O2 | Decision | Ops | Stok terkonfirmasi dan cukup? |
| O3 | End | Pelanggan / aplikasi | Menerima hasil order |
| F0 | Start | Pelanggan / event | Melaporkan keterlambatan atau order gagal |
| F1 | Process | Ops / Finance | Memeriksa eligibility, nominal dan pengulangan |
| F2 | Decision | Finance | Apakah refund lebih dari Rp100.000? |
| F3 | Process / Human | Finance | Menyetujui atau menolak refund besar |
| F4 | Process | Finance / sistem pembayaran | Membayar sekali dan mencatat referensi |
| F5 | End | Pelanggan / Finance | Menerima keputusan dan notifikasi |
| A0 | Start | Merchant | Bertanya tentang toko sendiri |
| A1 | Process | CS / analyst | Mengambil KPI, alasan batal dan stok |
| A2 | Process / AI | CS / analyst | Menyusun jawaban dari fakta |
| A3 | Decision | CS | Apakah jawaban aman dan cukup? |
| A4 | Process / Human | CS | Menangani pembelian dan pertanyaan yang belum aman |
| A5 | End | Merchant | Menerima jawaban atau nomor tiket |
| E1 | Exception / Human | Ops | Menyelidiki kegagalan dan outcome yang belum pasti |
| R1 | Process | Ops | Menyusun laporan operasi harian |

## 4. Tabel translasi ke workflow yang sudah ada

Kode yang sama digunakan pada peta as-is/to-be dan PRD. Satu kotak dapat mewakili beberapa node. Tabel ini menjelaskan pemetaan bisnis, bukan menambah field ke payload runtime. Nama node mengacu export VPS di `workflows/vps/`.

| Kode | Elemen n8n | Nama node / workflow | Alasan |
| --- | --- | --- | --- |
| S0 | Trigger | WF1: Jadwal Sinkron 15 Menit | Frekuensi tetap, tidak memerlukan interpretasi AI. |
| S1 | HTTP + Code | WF1: Ambil Stok Merchant API; Normalisasi Semua Stok | Merchant dapat gagal sendiri sehingga loop dan retry menjaga toko lain tetap diproses. |
| S2 | Code + SQL + If | WF1: Validate and Save Merchant Stock; Usable Stock Received? | Validasi deterministik membedakan kuantitas tersimpan dari konfirmasi yang sah. |
| S3 | Merge + PostgreSQL | WF1: Gabungkan Stok dan Katalog; Upsert Stok dan Catat Sync Run | SKU perlu product_id dan run summary untuk audit. Save per-shop sudah terjadi di S2. |
| O0 | Webhook Header Auth | WF1: Terima order.created | Event checkout datang dari aplikasi, bukan dari jawaban chat. |
| O1 | Code + If | WF1: Validasi Kontrak Event; Event Valid? | Kuantitas harus bilangan bulat positif sebelum database menerima permintaan. |
| O2 | PostgreSQL + Switch | WF1: Cek Stok dan Catat Idempotent; Routing Keputusan Order | SQL menggabungkan pemeriksaan dan idempotency secara atomik. |
| O3 | Respond to Webhook | WF1: Balas 200 Order Diterima; Balas 409 Stok Kurang; Balas 503 Stok Belum Terkonfirmasi | Pelanggan membutuhkan status bisnis yang berbeda untuk tindakan selanjutnya. |
| F0 | Webhook Header Auth | WF4: Terima Event Kompensasi | Satu kontrak event menjaga validasi dan routing dapat diaudit. |
| F1 | SQL + Code | WF4: Ambil Order dan Event; Kebijakan Voucher dan Refund; Catat Tindakan Idempotent | Nominal berasal dari order tersimpan. Event ulang membaca hasil lama. |
| F2 | If | WF4: Perlu Finance? | Operator > harus eksplisit. Rp100.000 masih otomatis jika seluruh syarat terpenuhi. |
| F3 | Telegram sendAndWait + human decision | WF4: Minta Approval Tim Finance; Simpan Keputusan Finance; Finance Menyetujui? | Akuntabilitas keputusan uang tetap pada Finance yang identitasnya diizinkan. |
| F4 | SQL claim + HTTP | WF4: Recheck and Claim Payment; Panggil Payment Idempotent; Catat Payment Selesai | Pemeriksaan akhir dan stable payment key mencegah pembayaran ulang. |
| F5 | HTTP + response | WF4: Notifikasi Pelanggan; Respond Payment Completed; Respond Stored Action | Status payment dan keberhasilan pengiriman notifikasi harus dibedakan. |
| A0 | Webhook / Telegram Trigger | WF3: Pertanyaan Merchant; WF3b: Telegram Merchant Message | Akses dimulai dari konteks toko tepercaya, bukan toko yang disebut bebas oleh pengguna. |
| A1 | MCP read-only tools | WF2: Tool KPI Merchant; Tool Alasan Batal; Tool Status Stok | Angka berasal dari database terbatas ke merchant, bukan tebakan model. |
| A2 | Agent + structured parser | WF3: Asisten AI Merchant; Parser Jawaban Terstruktur | Bahasa pertanyaan beragam. AI sesuai untuk penjelasan, bukan otorisasi uang. |
| A3 | Code + If | WF3: Validasi dan Guardrail; Perlu Eskalasi? | Rule memeriksa akses, keluaran, confidence dan kebutuhan manusia. |
| A4 | SQL ticket + Telegram + human follow-up | WF3: Buat Tiket CS; Kabari Tim CS | CS perlu menyelesaikan kasus. Tiket tidak berarti pesanan atau refund sudah dibuat. |
| A5 | Respond to Webhook / Telegram reply | WF3: Balas Jawaban Data; Balas Eskalasi | Jawaban menyebut data dan batas tindakan agar pengguna tidak mengira ada transaksi. |
| E1 | Error Trigger + dead-letter + human review | WF5: Error Trigger Pusat; Susun Pesan Alert; Kirim Alert Tim Ops; WF4: Dead Letter Payment | Kegagalan eksekusi sendiri tidak membuktikan pembayaran gagal. Investigasi mendahului retry. |
| R1 | Schedule + SQL + MCP + Telegram | WF1: Hitung KPI Hari Data Terakhir; Cancellation Reasons via MCP; Kirim Digest Tim Ops | Formula dan tanggal data eksplisit menghasilkan laporan yang dapat dibandingkan dengan SQL. |

## 5. Langkah yang sengaja tetap pada manusia

| Kode | Pemilik | Mengapa tetap manusia | Bentuk dalam alur |
| --- | --- | --- | --- |
| F3 | Finance | Refund besar perlu pemilik keputusan yang jelas. AI tidak memiliki hak menyetujui. | Native Telegram sendAndWait di VPS, allowlist sender, keputusan tersimpan dan final eligibility/amount check. |
| A4 | CS | Pertanyaan di luar data dan semua pembelian butuh tindak lanjut operasional. | Ticket `ops.tickets`, pesan grup CS, balasan nomor tiket. Tidak membuat pesanan chat. |
| E1 | Ops/Finance | Timeout payment bisa terjadi setelah provider bertindak. | Alert ber-business-key, ledger review, manual reconciliation dengan key/amount asli. Jangan reset provider untuk mencoba lagi. |

## 6. Process map to-be dan perbedaannya

![Peta to-be](process-maps/process-map-to-be.png)

```mermaid
flowchart TB
 subgraph AUTO["n8n dan database: rule-based"]
 S0([S0 Jadwal Sinkron 15 Menit]) --> S1[S1 Ambil Stok Merchant API] --> S2{S2 Validate and Save Merchant Stock}
 S2 -->|Valid| S3[S3 Gabungkan Stok dan Katalog]
 S2 -->|Invalid atau 3 gagal| E1[E1 Catat failure dan alert Ops]
 O0([O0 Terima order.created]) --> O1[O1 Validasi Kontrak Event] --> O2{O2 Cek Stok dan Catat Idempotent}
 O2 -->|Cukup dan confirmed| O3([O3 Balas 200 Order Diterima])
 O2 -->|Kurang atau unconfirmed| OE[O3 Balas 409 atau 503]
 S3 --> R1[R1 SQL KPI dan Cancellation Reasons via MCP]
 R1 --> DIGEST[Ops menerima digest]
 F0([F0 Terima Event Kompensasi]) --> F1[F1 Kebijakan Voucher dan Refund] --> F2{F2 Perlu Finance?}
 F2 -->|Tidak| F4[F4 Recheck and Claim Payment]
 F4 --> PAY[F4 Panggil Payment Idempotent]
 PAY --> F5([F5 Notifikasi Pelanggan])
 PAY -->|Outcome belum pasti| E1
 X[Workflow execution error] --> WF5[WF5 Error Trigger Pusat] --> E1
 A0([A0 Pertanyaan Merchant]) --> A1[A1 WF2 read-only scoped tools] --> A2[A2 Asisten AI Merchant] --> A3{A3 Perlu Eskalasi?}
 A3 -->|Tidak| A5([A5 Balas Jawaban Data])
 end
 subgraph HUMAN["Manusia: keputusan dan tindak lanjut"]
 F3[F3 Minta Approval Tim Finance]
 A4[A4 Buat Tiket CS dan Kabari Tim CS]
 end
 F2 -->|Ya lebih dari Rp100.000| F3
 F3 -->|Approve| F4
 F3 -->|Decline| REJECT[F5 Rejected tanpa payment]
 A3 -->|Ya atau permintaan pembelian| A4 --> TICKET[A5 Balas Eskalasi]
 classDef human fill:#FDE3D8,stroke:#F06634,color:#183F62
 classDef ai fill:#EBE5FB,stroke:#7655B0,color:#183F62
 class F3,A4,E1 human
 class A2 ai
```

| Kode | Perubahan | Alasan |
| --- | --- | --- |
| S1–S3 | Loop API, retry dan validasi menggantikan copy stok. Save per-shop mendahului Merge/report. | Satu merchant gagal tidak menghilangkan stok valid merchant lain. |
| O1–O3 | Validasi dan keputusan SQL atomik menggantikan pengecekan manual. | Replay serentak harus konsisten dan HTTP dapat ditindaklanjuti aplikasi. |
| F1–F5 | Nominal policy otomatis, F3 tetap manusia, payment memakai claim dan stable key. | Memisahkan hitung nominal, otorisasi dan outcome pembayaran. |
| A1–A5 | MCP menggantikan query manual, A2 memakai AI, A4 tetap CS. | AI menjelaskan fakta dengan akses terbatas. |
| E1/R1 | Log dan alert otomatis. Ops menyelidiki dan membaca digest. | Kegagalan dan tanggal laporan menjadi terlihat. |

## 7. Catatan validasi stakeholder

### 7.1 Playback yang masih memerlukan jawaban bisnis

1. Ops: apakah stale confirmation perlu batas umur saat operasi normal, dan siapa boleh mengaktifkan kembali schedules setelah assessment?
2. Finance: apakah threshold >Rp100.000 dan tier voucher ini disetujui? Siapa pengganti approver jika tidak hadir?
3. Finance: bagaimana SLA, pengingat dan eskalasi approval yang masih pending? Saat ini tidak ada expiry bisnis otomatis.
4. CS: apakah semua pembelian tetap ditangani manusia dan apa target waktu respons tiket?
5. Merchant/Ops: bagaimana rekonsiliasi stok dan reservasi akan dilakukan jika solusi dipakai untuk transaksi nyata?
6. Pemilik proses: berapa volume bulanan, waktu manual per kasus dan biaya tenaga yang benar? ROI belum menggunakan pengukuran lapangan.

### 7.2 Perbedaan sumber dan kebutuhan konfirmasi

Tidak tersedia dua wawancara stakeholder H8Mart. Tidak ada kutipan atau persetujuan narasumber yang dibuat-buat. Sebagai adaptasi lab, berikut perbedaan antara kebutuhan kasus dan pilihan implementasi peserta.

| Hal | Kasus / guide | Implementasi peserta | Dampak / playback |
| --- | --- | --- | --- |
| Angka policy | Meminta policy kompensasi dan threshold | Voucher 10k/20k/30k, refund >100k Finance | Perlu persetujuan Finance sebelum bisnis nyata. |
| Umur stok | Sync berkala dan shortage gate | Confirmation terpisah; freeze tidak meng-expire stok | Cocok assessment. TTL operasi nyata perlu keputusan Ops. |
| Chat pembelian | Asisten merchant berbasis data | Stok dibantu, semua pembelian masuk CS | Batas akses dan komitmen transaksi tetap eksplisit. |
| Jadwal vs monitoring | Jadwal normal serta freeze setelah evidence | Schedule disabled, Kuma tetap dapat Down | Catat intentional pause. Jangan menyajikannya sebagai always-Up. |

### 7.3 Asumsi dan exception terbuka

| Item | Status | Rencana |
| --- | --- | --- |
| Baseline manual dan ROI | Hipotesis dari kasus dan asumsi biaya | Playback, ukur waktu sebelum/sesudah, hitung kembali manfaat. |
| Provider payment kehilangan memory setelah restart | Batas mock diketahui | Review ledger dan provider sebelum retry. Bukan klaim exactly-once lintas reset. |
| Satu VPS dan backup | Backup dan integrity ada, full new-host restore belum diuji | Latihan restore terpisah sebelum production nyata. |
| Token billing | Hanya prompt estimates, completion 0 belum membuktikan biaya output nol | Ambil provider usage lengkap sebelum klaim biaya aktual. |
| Full monitoring UI evidence | History Up/Down ada, sebagian bukti UI belum lengkap | Pertahankan label historical/derived, tambahkan capture bila tersedia. |

## Bukti implementasi dan cara mempresentasikan

[PRD](12-prd-milestone.md), [demo dan speaker notes](../presentation/README.md), [penilaian sementara](13-rubric-review.md), [VPS gallery](../evidence/VPS-SCREENSHOT-GALLERY.md). Stock runs 321/322, Finance outcome aktual dan WF5 1404/1405 membuktikan alur inti. BRD ini mendokumentasikan implementasi yang sudah diuji, tidak mengklaim semua kebutuhan bisnis nyata sudah divalidasi.
