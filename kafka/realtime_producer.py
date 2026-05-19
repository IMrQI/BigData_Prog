import json
import random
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

    df = pd.read_csv(DATASET_PATH).tail(30).reset_index(drop=True)

    print("Realtime producer started. Emulating external website/API polling...")

    sent_count = 0

    for index, row in df.iterrows():
        try:
            base_rate = float(row["Rate"])
            noise = random.uniform(-0.003, 0.003)
            realtime_rate = round(base_rate + noise, 6)

            event = {
                "source": "realtime",
                "event_type": "currency_rate",
                "record_id": int(index) + 1,
                "date": str(row["Date"]),
                "rate": realtime_rate,
                "base_rate": base_rate,
                "sent_at": pd.Timestamp.now().isoformat(),
            }

            producer.send(TOPIC, value=event)
            sent_count += 1

            print(f"Sent realtime event #{sent_count}: {event}")

            time.sleep(1)

        except Exception as error:
            print(f"Realtime producer error: {error}")
            time.sleep(2)

    producer.flush()
    producer.close()

    print(f"Realtime producer finished. Total sent: {sent_count}")


if __name__ == "__main__":
    main()