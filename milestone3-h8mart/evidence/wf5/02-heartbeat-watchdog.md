# Heartbeat and watchdog verification

3 December 2026. Kuma monitor ID 1: H8Mart Stock Monitoring Sync, type Push, interval 1200 seconds.

Controlled status=down push recorded status 0 at 08:34:06 UTC (15:34:06 WIB). Successful WF1 stock sync then sent its own heartbeat: status 1 at 08:34:26 UTC (15:34:26 WIB), message Stock sync succeeded, ping 6628 ms. Verified in Kuma heartbeat table. Both status transitions are evidenced; 20-minute missing-heartbeat expiry was not separately waited out.

Watchdog: isolated test of actual watchdog nodes used a deliberately lowered threshold, read live ops.sync_runs, failed in production execution 120, and invoked central WF5 execution 121 successfully. Test workflow disabled after test. Original WF1 threshold remains 20 minutes and watchdog schedule five minutes.

Heartbeat connects after successful upsert/sync-run insertion and is not called on failed sync. Production token retained only in live n8n; exported JSON contains a placeholder. Importers must replace that placeholder before publishing.
