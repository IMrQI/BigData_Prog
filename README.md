# Конвейер обработки данных курса валюты

## Описание проекта

Проект реализует полный конвейер обработки данных: от сбора исторического датасета до потоковой передачи через Apache Kafka, сохранения в HDFS, аналитики средствами Hadoop и построения визуализаций.

В качестве исходных данных используется датасет из лабораторной работы №1: `dataset.csv`, содержащий дату и курс выбранной валюты.

## Архитектура

dataset.csv / realtime emulation  
→ Apache Kafka topic `raw-data`  
→ Kafka Consumer  
→ HDFS `/user/cloudera/raw_data/`  
→ MapReduce / Hive / Pig  
→ Python dashboard + text report

## Используемые технологии

- Python 3
- Apache Kafka 4.2.0
- Hadoop / HDFS
- MapReduce
- Hive
- Pig
- pandas
- matplotlib
- seaborn
- numpy

## Структура проекта

```text
scraper/              скрипты сбора или подготовки данных
kafka/                batch producer, realtime producer, consumer
hadoop/               mapper, reducer, Pig/Hive-скрипты
visualization/        построение dashboard и текстового отчёта
utils/                вспомогательные файлы
data/                 пример исходного dataset.csv
results/              результаты обработки, графики и отчёты