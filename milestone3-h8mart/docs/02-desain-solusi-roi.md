# 02 · Desain Solusi dan ROI

**Nama:** Faatihah Rahmah Suwandi. **Tanggal estimasi:** 4 Desember 2026.

## 1. Arsitektur

```mermaid
flowchart LR
 S[Schedule stok dan digest] --> WF1[WF1 Stock Sync / Intake / Digest]
 O[Webhook order.created] --> WF1
 Q[Webhook pertanyaan] --> WF3[WF3 AI Merchant Assistant]
 WF3 -->|MCP Client Tool| WF2[WF2 read-only tools]
 WF2 --> DB[(PostgreSQL H8Mart)]
 WF1 --> DB
 E[delivery.late / order.failed] --> WF4[WF4 Compensation / Refund]
 WF4 --> F[Finance Telegram]
 F --> CB[Finance decision: local signed Wait or VPS native Telegram button]
 CB --> WF4
 WF4 --> P[Payment dan Notification simulasi]
 WF1 -. gagal .-> WF5[WF5 Error Trigger / Ops]
 WF3 -. gagal .-> WF5
 WF4 -. gagal .-> WF5
```

Updated 10 December 2026: WF1 now calculates KPI with SQL and obtains cancellation reasons for up to three merchants through an actual scoped MCP Client call to WF2. Counts and rates matched independent SQL. The private Telegram adapter is locally simulated and real incoming chat has passed on the VPS. Local Finance uses signed Wait links. The VPS uses native Telegram identity verification and Finance buttons. All webhook callers need Header Auth; MCP stays internal. AI explains facts and does not authorise payments.

Operating instructions: [local guide](07-local-guide.md) and [VPS guide](08-vps-guide.md). The cost tables below preserve the dated 4 December planning assumptions; they are not refreshed price quotes or measured savings.

## 2. Keputusan Pendekatan

| Kode | Keputusan | Data | Pendekatan | Alasan |
| --- | --- | --- | --- | --- |
| D1 | Stok cukup untuk order? | Item dan kuantitas snapshot | Rule-based / SQL | Perbandingan angka dan idempotency harus tepat dan konsisten |
| D2 | KPI dan kesehatan proses wajar? | Count, cancel rate, SLA, umur sync dan durasi | Rule-based | Formula terukur; AI tidak diperlukan untuk mendeteksi zero rows atau proses berhenti |
| D3 | Voucher berapa, refund butuh Finance? | Delay, payment_status, total_amount | Rule-based lalu manusia untuk >Rp100.000 | Nominal dapat diaudit; persetujuan uang besar membutuhkan akuntabilitas manusia |
| D4 | Mengapa order banyak batal? | KPI dan alasan batal via tool MCP | AI untuk ringkasan bahasa | Pertanyaan beragam, tetapi sumber angka dibatasi tool read-only |
| D5 | Jawaban layak dikirim? | Skema output, confidence, data_dipakai, jenis pertanyaan | Rule-based guardrail lalu CS manusia | AI tidak boleh menyatakan persetujuannya sendiri sebagai otorisasi; confidence <0,8 dan keputusan uang dieskalasi |

## 3. ROI Bulanan

Semua volume kerja dan tarif tenaga berikut adalah **asumsi perencanaan**, bukan hasil wawancara atau pengukuran bisnis H8Mart. 22 hari kerja/bulan; tarif Rp75.000/jam. Order seed 162/hari tidak diklaim sebagai proyeksi nyata.

| Komponen | Rumus | Hasil |
| --- | --- | --- |
| Laporan Ops manual | 45 menit × 22 / 60 | 16,5 jam |
| Pertanyaan merchant manual | 300 kasus × 6 menit / 60 | 30 jam |
| Voucher/refund manual | 200 kasus × 4 menit / 60 | 13,33 jam |
| Total manual | 16,5 + 30 + 13,33 | 59,83 jam |
| Kerja manusia setelah automasi | Ops 15 menit × 22 + CS 75 eskalasi × 8 menit + Finance 40 approval × 3 menit; dibagi 60 | 17,5 jam |
| Penghematan waktu | 59,83 − 17,5 | 42,33 jam |
| Penghematan tenaga | 42,33 × Rp75.000 | Rp3.175.000 |
| Budget LLM | 300 pertanyaan × (10.000 input + 4.000 output), seluruh panggilan agent/parser diasumsikan tercakup | 3 juta input; 1,2 juta output |
| Harga gpt-6-luna Standard | $0,10 / juta input + $0,50 / juta output | $0,90 = Rp16.588 |
| Platform dan operasi bulanan | VPS, disk, IPv4, budget backup dan admin; dokumen 03, tidak termasuk LLM | Rp776.294 |
| Total biaya berjalan | Platform + LLM | Rp792.882 |
| **Net benefit** | Penghematan tenaga − seluruh biaya berjalan | **Rp2.382.118/bulan** |
| Setup dan payback | 12 jam × Rp75.000 = Rp900.000; setup / net benefit | **0.38 bulan** |

Harga dari [model resmi OpenAI](https://developers.openai.com/api/docs/models/gpt-6-luna), diperiksa 4 Desember 2026. Kurs USD/IDR Rp18.431 dari [JISDOR 3 Desember 2026](https://www.bi.go.id/en/statistik/informasi-kurs/transaksi-bi/jisdor/default.aspx). Tidak mengasumsikan diskon cache atau kredit kelas. Pajak dan perubahan kurs tidak termasuk.

Token n8n yang ditemukan pada pengujian awal adalah **tokenUsageEstimate**: 8.784 prompt token dari 16 catatan panggilan, completionTokens=0. Nilai nol itu bukan bukti output gratis/tidak ada output. Karena usage aktual lengkap belum diperoleh, proyeksi tetap memakai budget konservatif di atas; syarat nilai penuh pengukuran token aktual belum diklaim.

Risiko: waktu per kasus bisa jauh lebih kecil; hanya 25% penghematan yang terealisasi berarti Rp793.750 benefit kotor dan net Rp868. Jika volume token naik 10×, LLM menjadi Rp165.879 dan net menjadi Rp2.232.827. Jika penghematan tenaga nol, biaya berjalan menjadi kerugian bulanan; tidak ada payback positif.

## 4. Risiko dan Batas

| Risiko | Dampak | Mitigasi dan batas tersisa |
| --- | --- | --- |
| AI mengarang angka / mengikuti catatan pelanggan | Jawaban atau janji salah | Tool read-only, parser, batas merchant, tiket CS; 10 dev cases lab bukan jaminan umum |
| Refund ganda | Duplikasi uang | Unique idempotency key dan ledger; pending approval tidak memanggil Payment |
| API gagal/lambat | Stok stale atau proses terhenti | Retry, per-merchant continuation, dead-letter, watchdog/heartbeat |
| Credential masuk log | Akses API tidak sah | Ringkasan alert aman; credential mock pernah terekspos lalu dirotasi dan pesan disunting |
| Satu VPS | Downtime dan kehilangan data | Volume persisten, backup/restore probe, prosedur restart; belum HA |
| Replay tindakan gagal | Order belum terselesaikan | Investigasi Ops manual; replay aman otomatis belum tersedia |

## Local design review — 10 December 2026

- Stock rules check confirmation separately from saved quantity. Unconfirmed stock returns 503; an intentional schedule freeze does not expire previously confirmed shops.
- Scoped database capabilities restrict the tools to the authenticated shop. The assistant explains confirmed stock before handing every purchasing request to CS. No chat order or reservation is created.
- Atomic claims and stable keys protect repeats. Eligibility and amount are checked again immediately before payment. Unexpected mismatches and uncertain delivery stop for review.
- The estimate of 75 CS cases per month is an assumption. The new purchasing handoff can increase it: each additional eight-minute CS case costs Rp10,000 at the assumed wage. Recalculate savings using actual volume before claiming realised ROI.
- `tokenUsageEstimate` is not complete billing evidence. The existing budget and sensitivity figures remain estimates; no actual invoice or complete token-cost measurement is claimed.
- Latest local evidence is in [readiness](04-readiness-checklist.md). Current VPS HTTPS, real private Telegram and native Finance callbacks passed; see deployment evidence 16–36.

## Final monitoring and usage audit — 10 December 2026

[Audit 37](../evidence/deploy/37-vps-monitoring-usage-audit.json) confirms all required workflows active, WF1–WF4 linked to WF5, no waiting executions, and healthy service containers. Kuma contains Up/Down history; the latest Down follows the intentional schedule freeze and is explained in [monitoring notes](../evidence/wf5/54-vps-monitoring-audit.md). Saved AI records contain prompt estimates only; complete completion/billing measurement is unavailable. See [usage review](../evidence/deploy/39-model-usage-review.md). Dated ROI/TCO costs remain assumptions.
