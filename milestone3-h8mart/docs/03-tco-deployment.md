# 03 · TCO 12 Bulan dan Deployment

**Owner:** Faatihah Rahmah Suwandi. **Historical price-check date:** 4 December 2026.

**Status updated 10 December 2026:** the figures below are the existing dated planning scenario, not new quotes. The deployment table records the older lab installation. Latest safeguards now have current VPS verification; the older deployment table below remains historical. Follow the [local guide](07-local-guide.md) now and the [VPS guide](08-vps-guide.md) for the deployed environment.

## 1. Dasar Harga dan Rumus

- [AWS Price List resmi Sydney](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/ap-southeast-2/index.csv): Linux Shared On-Demand t3.small **$0,0264/jam**, EBS gp3 **$0,096/GB-bulan**. SKU dan rate terpilih disimpan pada evidence/deploy/07-official-aws-price-check.json.
- [IPv4 resmi AWS](https://aws.amazon.com/vpc/pricing/): **$0,005/jam** per alamat. Asumsi 730 jam/bulan, 20 GiB gp3, IOPS/throughput dasar. Compute $19,272 + disk $1,92 + IPv4 $3,65 = **$24,842/bulan**.
- Domain DuckDNS dan Let's Encrypt tidak ditagihkan dalam setup lab. Backup dialokasikan **$1/bulan sebagai budget asumsi**, bukan quote penyimpanan AWS. Transfer keluar, CPU surplus T3 Unlimited, pajak dan paid support belum masuk; tambahkan sesuai pemakaian nyata.
- [n8n Cloud Pro](https://n8n.io/pricing/): **€50/bulan, ditagih tahunan**, 10.000 executions. Starter 2.500 executions tidak diasumsikan cukup. Kredit AI bundel tidak dianggap pengganti key kelas.
- Kurs [BI JISDOR](https://www.bi.go.id/en/statistik/informasi-kurs/transaksi-bi/jisdor/default.aspx) **3 Desember 2026: $1 = Rp18.431**; [ECB](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-usd.en.html) **3 Desember 2026: €1 = $1,0827**. Kurs silang perencanaan €1 = Rp19,955.2437; bukan kurs transaksi bank.
- Tenaga admin **Rp75.000/jam** dan hardware on-prem Rp8 juta merupakan asumsi anggaran, bukan penawaran vendor. LLM sama untuk semua opsi: $0,90/bulan dari dokumen 02. Kredit Free Tier tidak dikurangkan dari TCO agar opsi dapat dibandingkan setelah kredit habis.

| Opsi | Biaya awal | Rumus bulanan | Bulanan | TCO 12 bulan |
| --- | --- | --- | --- | --- |
| Cloud n8n Pro + infrastruktur pendukung | Setup 6 jam = Rp450.000 | €50 + VPS pendukung $25,842 + admin 3 jam + LLM $0,90 | Rp1.715.644 | Rp21.037.728 |
| **Self-hosted EC2 + Compose** | Setup 12 jam = Rp900.000 | Infrastruktur $25,842 + admin 4 jam + LLM $0,90 | **Rp792.882** | **Rp10.414.582** |
| On-prem mini server | Hardware Rp8.000.000 + setup Rp900.000 | 30 W × 24 × 30 / 1000 × Rp1.700/kWh + internet tambahan Rp100.000 + backup $1 + admin 6 jam + LLM $0,90 | Rp621.739 | Rp16.360.867 |

TCO = biaya awal + 12 × biaya bulanan. Angka dibulatkan untuk tampilan; perhitungan memakai presisi penuh. Cadangan hardware kedua, UPS, replacement, dan pajak tidak dihitung, sehingga on-prem bukan penawaran lengkap.

Cloud tetap membutuhkan database bisnis dan Mock API yang dapat diakses SaaS; budget server pendukung tidak dihilangkan. Konektivitas Cloud memerlukan desain akses TLS/allowlist yang berbeda, bukan menyalin hostname Docker privat. Proyeksi Cloud harus di-upgrade bila seluruh executions termasuk tool MCP, webhook, dan watchdog melebihi 10.000/bulan. Angka tersebut adalah skenario biaya, bukan hasil deployment Cloud yang diuji.

## 2. Keputusan

Dipilih satu EC2 self-hosted agar jaringan Docker privat menghubungkan MCP, database, dan API simulasi tanpa membuka database ke internet. Compose dan image pinned sesuai starter mengurangi perubahan saat pemindahan lokal ke VPS. Pilihan paling murah pada asumsi ini bukan jaminan paling murah pada semua volume; biaya waktu admin dan kebutuhan HA dapat membalik keputusan.

Sydney dipakai dengan persetujuan coach untuk **lab data sintetis**. Untuk data pelanggan nyata, lakukan assessment transfer lintas negara dan penyedia AI. [UU 27/2022 Pasal 56](https://jdih.komdigi.go.id/produk_hukum/view/id/832/t/crc32/) memuat urutan persyaratan tingkat pelindungan, pelindungan memadai yang mengikat, dan persetujuan ketika persyaratan sebelumnya tidak terpenuhi. Persetujuan coach bukan pengganti pemeriksaan itu; dokumen ini tidak menyatakan sistem siap untuk data pribadi nyata.

## 3. Historical VPS deployment — not the latest local version

| Item | Implementasi |
| --- | --- |
| Penyedia | AWS EC2 Sydney ap-southeast-2, t3.small, 2 vCPU / 2 GiB; Ubuntu 24.04 x86_64; gp3 20 GiB |
| Services | n8n 2.44.7, runners 2.44.7, PostgreSQL 16.15-alpine, Mock API Node, PostgREST, Kuma, Caddy |
| Environment | DOMAIN_NAME, SSL_EMAIL, N8N_ENCRYPTION_KEY, N8N_RUNNERS_AUTH_TOKEN, PG_*_PASSWORD, MOCK_API_KEY; nilai tidak dipublikasikan |
| Database n8n | SQLite pada n8n_data; PostgreSQL hanya core.* dan ops.* |
| HTTPS | h8mart-aien2frs.duckdns.org, Caddy 2.11.7-alpine, Let's Encrypt |
| Webhook | /webhook/h8mart-order-created; /webhook/h8mart-merchant-question; /webhook/h8mart-compensation; semua Header Auth |
| Akses | SSH My IP; 80/443 publik; MCP publik 403; DB/mock/Kuma loopback atau private network |
| Restart | Start EC2, perbarui DuckDNS bila IP berubah dan SSH My IP, lalu Compose up -d; jangan down -v |
| Backup | Snapshot SQLite n8n/Kuma, pg_dump H8Mart dan .env privat; simpan di luar repo. Target sebelum perubahan dan harian saat penilaian. Jadwal backup otomatis belum dipasang |
| Restore | Uji restore PostgreSQL ke database sementara dan cek integrity SQLite; bukti: evidence/deploy/01-backup-restore-check.json. PostgreSQL cocok 12.541 order/205 stok; dua snapshot SQLite integrity ok. Restore penuh ke host baru belum diklaim |

## 4. Verifikasi dan Evidence

- evidence/deploy/06-https-initial-verification.json: TLS, redirect, port dan workflow import.
- evidence/deploy/12-vps-order-intake-tests.json: request HTTPS dari laptop.
- evidence/deploy/04-finance-decisions-verified.json dan 13-vps-permanent-payment-failure.json: keputusan manusia dan failure path.
- evidence/deploy/: tambahkan screenshot HTTPS, canvas dan docker compose ps milik peserta; assets bawaan bukan bukti deployment peserta.

Tidak ada langganan Cloud atau pembelian hardware yang dilakukan; tabel adalah perbandingan. Repo public sudah dipush ke main dalam folder milestone3-h8mart. Informasi akses penilai tetap dikirim peserta melalui DM privat. Setelah pengumpulan VPS harus hidup sampai instruktur mengonfirmasi penilaian selesai; saat break sebelum pengumpulan server dapat dihentikan atas instruksi peserta.

## Current deployment decision and limits

The intended target remains one self-hosted EC2 instance. Deployment completed after a private backup. Migrations 01–06 and workflow import/publication passed. Existing credentials, encryption key, seeds and payment history were preserved. Future changes must repeat backup and review before import.

Real Telegram chat and native Finance buttons need public HTTPS and one receiver for the bot. The deployed merchant receiver now cooperatively handles native Finance callbacks; the older Finance receiver is unpublished. Local signed Wait links do not verify the Telegram sender independently.

Current public HTTPS and real Telegram functions passed. Full-host restore, final screenshot completeness and assessor handoff remain separately tracked. Historical backup checks are limited evidence, and an automatic daily backup job is not claimed as installed. Prices, exchange rates and legal references above retain their historical date; they do not certify current costs or suitability for real personal data.

## Final monitoring and usage audit — 10 December 2026

[Audit 37](../evidence/deploy/37-vps-monitoring-usage-audit.json) confirms all required workflows active, WF1–WF4 linked to WF5, no waiting executions, and healthy service containers. Kuma contains Up/Down history; the latest Down follows the intentional schedule freeze and is explained in [monitoring notes](../evidence/wf5/54-vps-monitoring-audit.md). Saved AI records contain prompt estimates only; complete completion/billing measurement is unavailable. See [usage review](../evidence/deploy/39-model-usage-review.md). Dated ROI/TCO costs remain assumptions.
