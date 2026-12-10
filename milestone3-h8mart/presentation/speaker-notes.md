# Catatan pembicara · H8Mart Milestone 3

Target 8–10 menit. Pilih slide inti jika waktu terbatas. Semua hasil mengacu data fixture dan pengujian, bukan transaksi nyata.

## Slide 1 · Pembukaan

Saya akan menjelaskan kebutuhan bisnis H8Mart, perubahan proses manual menjadi otomasi, keputusan yang tetap pada manusia, lalu bukti hasil pada VPS. Kasus dan pembayaran adalah simulasi.

## Slide 2 · Masalah bisnis H8Mart

Jelaskan bahwa H8Mart adalah kasus fiktif. Masalah bersumber dari README kasus, bukan wawancara baru. https://github.com/faatihahrs/AIEN-RMT002-FaatihahRahmahSuwandi/tree/main/milestone3-h8mart/README.md#1-skenario

## Slide 3 · BRD dan batas produk

Sumber docs/01-brd-process-map.md dan docs/12-prd-milestone.md. Scope di luar produk: uang nyata, reservation/decrement, HA. Jangan menjanjikan hal tersebut.

## Slide 4 · As-is: operasi manual dari skenario

Baseline direkonstruksi dari skenario, belum divalidasi wawancara. Semua kotak oranye menunjukkan pekerjaan manusia. Ya/Tidak adalah cabang keputusan. Detail lengkap kode dan langkah ada di BRD. https://github.com/faatihahrs/AIEN-RMT002-FaatihahRahmahSuwandi/tree/main/milestone3-h8mart/docs/01-brd-process-map.md

## Slide 5 · To-be: stock sync dan order intake

S2 menyimpan per-shop secara atomik. Merge S3 dipakai untuk mapping katalog/report, bukan mengklaim seluruh save baru terjadi setelah Merge. Order menggunakan SQL atomic dan response Switch. Tidak ada reservasi atau decrement stok. Evidence stock 321/322 dan order tests. https://github.com/faatihahrs/AIEN-RMT002-FaatihahRahmahSuwandi/tree/main/milestone3-h8mart/docs/12-prd-milestone.md

## Slide 6 · To-be: kompensasi dan Finance

Operator threshold adalah >100000, sehingga tepat100000 masih auto jika eligible. Refund harus failed dan captured. F3 tetap manusia. Klik Finance bukan bukti payment sukses sampai ledger/reference selesai. On uncertain result Ops harus review sebelum retry. Sumber docs/wf4-policy.md, workflows/vps/wf4-compensation-refund.json.

## Slide 7 · To-be: asisten merchant dan CS

Konteks merchant berasal dari mapping private chat yang terdaftar. AI memanggil tool read-only untuk merchant itu. Pertanyaan toko lain tidak diberikan datanya. Purchase selalu tiket CS. Sumber actual VPS chat dan docs/12-prd-milestone.md.

## Slide 8 · Translasi proses ke n8n

Tabel lengkap setiap kode tersedia di docs/01-brd-process-map.md. Nama di slide merupakan kelompok node, nama exact terdapat dalam tabel BRD dan JSON export.

## Slide 9 · Pemilik keputusan

Lima keputusan minimum terdapat di docs/02-desain-solusi-roi.md. Confidence model hanya routing signal. AI tidak memberi otorisasi refund.

## Slide 10 · PRD: kriteria penerimaan

PRD penuh meliputi user journeys, Given/When/Then, NFR dan release boundaries. Sumber docs/12-prd-milestone.md. Kriteria uji tidak berarti semua traffic produksi nyata sudah diuji.

## Slide 11 · Hasil pengujian VPS

Sumber evidence/deploy/20-vps-initial-functional-tests.json dan closeout records. Rate cancellation15.43%; ontime82.84%. Tanggal laporan adalah hari data terakhir, bukan tanggal hari demo.

## Slide 12 · Finance: keputusan aktual dan replay

Nama fixture tidak menentukan keputusan. Peserta membalik pilihan yang direncanakan dan itu valid: APPROVE ditolak, DECLINE disetujui. Tunjukkan keadaan aktual pada Console, jangan mengubah ledger supaya cocok label. Source evidence/wf4/50-vps-console-refund-outcomes.jpg.

## Slide 13 · WF5: sumber gagal, handler berhasil

Tampilkan empat node hijau. Notification4 memuat business key VPS-WF5-CLOSE-20261210. HTTP500 sumber adalah expected controlled test, bukan kegagalan WF5. Source evidence/wf5/49-vps-evidence-index.md. Test source unpublished dan hook temporary dihapus.

## Slide 14 · Ops menerima alert yang dapat ditindaklanjuti

Screenshot actual Telegram peserta yang sudah direview, bukan receipt API atau gambar contoh. Source evidence/wf5/52-vps-ops-chat-alert.png. Jelaskan error alone tidak membuktikan payment gagal. Payment calls tetap3.

## Slide 15 · Monitoring, akses dan keterbatasan

Kuma latestDown 17:06WIB setelah heartbeatterakhir16:26WIB dan intentionalfreeze. History bukan persentaseuptime. 13estimate records7executions, zero completion field bukan outputgratis. docs/04-readiness-checklist.md, evidence/deploy/37-vps-monitoring-usage-audit.json,39-model-usage-review.md.

## Slide 16 · ROI sebagai hipotesis perencanaan

Sumber docs/02-desain-solusi-roi.md dan03-tco-deployment.md. Pembulatan waktusebenarnya42.3333jam. Realisation25% manfaat membuatnetmendekatinol. Belum ada full actual model billing sehingga ini budgetkonservatif dan hipotesis. Tidak klaim laba/hemat aktual.

## Slide 17 · Rencana demo 8–10 menit

Rehearsal steps rinci di presentation/README.md. Jika liveURL gagal gunakan screenshot berlabel waktu danjelaskankendala. Jangan mengatakan live padacapture. Jangan mengaktifkanschedules untukpresentasi.

## Slide 18 · Keputusan bisnis yang masih perlu validasi

Penutup: tugas ini memakai polaHOLlangsunguntukH8Mart, bukankasusklaimgaransibaru. Presentasi W3D4tidakdinilai, repo+production smoketestmenentukanskor. Sumberhttps://github.com/H8-AIEN/hol_phase3_week3_day3/commit/e5d099660539ba65a11b543bc8c54fe4f46f0902 dan docs/01-brd-process-map.md section7.

## Penutup singkat

Alur inti sudah berjalan dan punya bukti. Pekerjaan berikutnya adalah validasi policy dengan pemilik bisnis, pengukuran waktu dan biaya aktual, serta penguatan operasional sebelum penggunaan dengan data dan pembayaran nyata.
