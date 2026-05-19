import json
import time
from pathlib import Path

import pandas as pd
from kafka import KafkaProducer


TOPIC = "raw-data"
BOOTSTRAP_SERVERS = "localhost:9092"
DATASET_PATH = Path(__file__).resolve().parents[1] / "data" / "dataset.csv"


def main():
    producer = KafkaProducer(
        bootstrap_servers=BOOTSTRAP_SERVERS,
        value_serializer=lambda value: json.dumps(value, ensure_ascii=False).encode("utf-8"),
    )

    df = pd.read_csv(DATASET_PATH)

    print(f"Batch producer started. Rows found: {len(df)}")

    sent_count = 0

    for index, row in df.iterrows():
        event = {
            "source": "batch",
            "event_type": "currency_rate",
            "record_id": int(index) + 1,
            "date": str(row["Date"]),
            "rate": float(row["Rate"]),
            "sent_at": pd.Timestamp.now().isoformat(),
        }

        producer.send(TOPIC, value=event)
        sent_count += 1

        if sent_count <= 5 or sent_count % 50 == 0:
            print(f"Sent batch event #{sent_count}: {event}")

        time.sleep(0.01)

    producer.flush()
    producer.close()

    print(f"Batch producer finished. Total sent: {sent_count}")


if __name__ == "__main__":
    main()