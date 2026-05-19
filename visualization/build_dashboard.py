from pathlib import Path
from datetime import datetime

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


PROJECT_ROOT = Path(__file__).resolve().parents[1]

BATCH_FILE = PROJECT_ROOT / "results" / "raw_data" / "batch" / "currency_rates.csv"
REALTIME_FILE = PROJECT_ROOT / "results" / "raw_data" / "realtime" / "currency_rates.csv"

RESULTS_DIR = PROJECT_ROOT / "results"
DASHBOARD_FILE = RESULTS_DIR / "currency_dashboard.png"


def load_data():
    batch_df = pd.read_csv(BATCH_FILE)
    realtime_df = pd.read_csv(REALTIME_FILE)

    df = pd.concat([batch_df, realtime_df], ignore_index=True)
    df = df.drop_duplicates(subset=["source", "record_id"], keep="first")
    df["date"] = pd.to_datetime(df["date"])
    df["rate"] = pd.to_numeric(df["rate"], errors="coerce")
    df = df.dropna(subset=["rate"])

    return df, batch_df, realtime_df


def save_text_report(df):
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = RESULTS_DIR / f"report_{now}.txt"

    batch_df = df[df["source"] == "batch"]
    realtime_df = df[df["source"] == "realtime"]

    max_row = df.loc[df["rate"].idxmax()]
    min_row = df.loc[df["rate"].idxmin()]

    text = f"""Отчет по проекту Big Data: конвейер обработки курса валюты

Дата формирования: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

Общее количество записей: {len(df)}
Количество batch-записей: {len(batch_df)}
Количество realtime-записей: {len(realtime_df)}

Средний курс по всем данным: {df["rate"].mean():.6f}
Минимальный курс: {df["rate"].min():.6f} ({min_row["date"].date()}, источник: {min_row["source"]})
Максимальный курс: {df["rate"].max():.6f} ({max_row["date"].date()}, источник: {max_row["source"]})

Средний курс batch: {batch_df["rate"].mean():.6f}
Минимальный курс batch: {batch_df["rate"].min():.6f}
Максимальный курс batch: {batch_df["rate"].max():.6f}

Средний курс realtime: {realtime_df["rate"].mean():.6f}
Минимальный курс realtime: {realtime_df["rate"].min():.6f}
Максимальный курс realtime: {realtime_df["rate"].max():.6f}

Выявленные закономерности:
1. Исторический batch-набор содержит основную часть данных и используется для базовой аналитики.
2. Realtime-поток имитирует поступление свежих значений курса за последние даты.
3. Максимальные значения курса наблюдаются в январе 2025 года.
4. Kafka позволила объединить исторический и имитируемый потоковый источник в одном топике raw-data.
5. HDFS использовалась для хранения данных с разделением по источникам batch и realtime.
"""

    report_path.write_text(text, encoding="utf-8")
    print(text)
    print(f"Report saved to: {report_path}")

    return report_path


def build_dashboard(df):
    sns.set_theme(style="whitegrid")

    batch_df = df[df["source"] == "batch"].sort_values("date")
    realtime_df = df[df["source"] == "realtime"].sort_values("date")

    plt.figure(figsize=(18, 12))

    plt.subplot(2, 3, 1)
    plt.plot(batch_df["date"], batch_df["rate"], label="batch")
    plt.plot(realtime_df["date"], realtime_df["rate"], marker="o", label="realtime")
    plt.title("Динамика курса валюты")
    plt.xlabel("Дата")
    plt.ylabel("Курс")
    plt.xticks(rotation=45)
    plt.legend()

    plt.subplot(2, 3, 2)
    sns.histplot(data=df, x="rate", hue="source", bins=20, kde=True)
    plt.title("Распределение значений курса")
    plt.xlabel("Курс")
    plt.ylabel("Количество")

    plt.subplot(2, 3, 3)
    source_counts = df["source"].value_counts()
    plt.pie(source_counts.values, labels=source_counts.index, autopct="%1.1f%%")
    plt.title("Доля записей по источникам")

    plt.subplot(2, 3, 4)
    avg_by_source = df.groupby("source")["rate"].mean()
    plt.bar(avg_by_source.index, avg_by_source.values)
    plt.title("Средний курс по источникам")
    plt.xlabel("Источник")
    plt.ylabel("Средний курс")

    plt.subplot(2, 3, 5)
    top10 = df.sort_values("rate", ascending=False).head(10)
    plt.bar(top10["date"].dt.strftime("%Y-%m-%d"), top10["rate"])
    plt.title("Топ-10 максимальных значений курса")
    plt.xlabel("Дата")
    plt.ylabel("Курс")
    plt.xticks(rotation=45)

    plt.subplot(2, 3, 6)
    monthly = batch_df.copy()
    monthly["month"] = monthly["date"].dt.to_period("M").astype(str)
    monthly_avg = monthly.groupby("month")["rate"].mean().reset_index()
    plt.plot(monthly_avg["month"], monthly_avg["rate"], marker="o")
    plt.title("Средний курс по месяцам")
    plt.xlabel("Месяц")
    plt.ylabel("Средний курс")
    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.savefig(DASHBOARD_FILE, dpi=150)
    plt.close()

    print(f"Dashboard saved to: {DASHBOARD_FILE}")


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    df, _, _ = load_data()

    build_dashboard(df)
    save_text_report(df)


if __name__ == "__main__":
    main()