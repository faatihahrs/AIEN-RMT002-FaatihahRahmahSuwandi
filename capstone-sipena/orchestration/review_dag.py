"""Airflow 3 example. Manual only, no network. XCom contains aggregate counts."""
from datetime import datetime, timezone

from airflow.sdk import dag, task
from demo import bronze, digest, examples, silver
from rules import reconcile


@dag(dag_id="aien_ktp_synthetic_review", schedule=None, catchup=False,
     start_date=datetime(2026, 1, 1, tzinfo=timezone.utc), max_active_runs=1)
def review():
    @task
    def build_bronze():
        return bronze(examples())[0]

    @task
    def check_silver(first):
        current, eligible = bronze(examples())
        if current != first:
            raise ValueError("Sumber uji berubah")
        return silver(eligible)

    @task
    def quality_gate(first, second):
        return reconcile(first, second)

    @task
    def publish_gold(counts):
        return {"simulation": True, "gold": counts}

    @task
    def simulate_wf6(first, second, published):
        return digest(first, second, published["gold"], confirmed=published["simulation"] is True)

    first = build_bronze()
    second = check_silver(first)
    simulate_wf6(first, second, publish_gold(quality_gate(first, second)))


review()
