import csv
import json
import time
from pathlib import Path

from kafka import KafkaConsumer


TOPIC = "raw-data"
BOOTSTRAP_SERVERS = "localhost:9092"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "results" / "raw_data"


def ensure_dirs():
    (OUTPUT_DIR / "batch").mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "realtime").mkdir(parents=True, exist_ok=True)


def append_event_to_csv(event):
    source = event.get("source", "unknown")
    output_file = OUTPUT_DIR / source / "currency_rates.csv"

    file_exists = output_file.exists()

    with output_file.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "source",
                "event_type",
                "record_id",
                "date",
                "rate",
                "base_rate",
                "sent_at",
            ],
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow({
            "source": event.get("source", ""),
            "event_type": event.get("event_type", ""),
            "record_id": event.get("record_id", ""),
            "date": event.get("date", ""),
            "rate": event.get("rate", ""),
            "base_rate": event.get("base_rate", ""),
            "sent_at": event.get("sent_at", ""),
        })


def main():
    ensure_dirs()

    consumer = KafkaConsumer(
        TOPIC,
        bootstrap_servers=BOOTSTRAP_SERVERS,
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        group_id=f"project-local-consumer-{int(time.time())}",
        value_deserializer=lambda value: json.loads(value.decode("utf-8")),
        consumer_timeout_ms=15000,
    )

    print("Consumer started. Reading messages from Kafka topic raw-data...")

    total = 0
    batch_count = 0
    realtime_count = 0

    for message in consumer:
        event = message.value
        append_event_to_csv(event)

        total += 1

        if event.get("source") == "batch":
            batch_count += 1
        elif event.get("source") == "realtime":
            realtime_count += 1

        if total <= 5 or total % 50 == 0:
            print(f"Saved event #{total}: {event}")

    print("Consumer finished.")
    print(f"Total messages saved: {total}")
    print(f"Batch messages: {batch_count}")
    print(f"Realtime messages: {realtime_count}")
    print(f"Output folder: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()