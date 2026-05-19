DROP TABLE IF EXISTS currency_rates_batch;
DROP TABLE IF EXISTS currency_rates_realtime;

CREATE EXTERNAL TABLE currency_rates_batch (
    source STRING,
    event_type STRING,
    record_id INT,
    rate_date STRING,
    rate DOUBLE,
    base_rate DOUBLE,
    sent_at STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/user/cloudera/raw_data/batch'
TBLPROPERTIES ("skip.header.line.count"="1");

CREATE EXTERNAL TABLE currency_rates_realtime (
    source STRING,
    event_type STRING,
    record_id INT,
    rate_date STRING,
    rate DOUBLE,
    base_rate DOUBLE,
    sent_at STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/user/cloudera/raw_data/realtime'
TBLPROPERTIES ("skip.header.line.count"="1");

SELECT source, COUNT(*) AS records_count, AVG(rate) AS avg_rate, MIN(rate) AS min_rate, MAX(rate) AS max_rate
FROM currency_rates_batch
GROUP BY source;

SELECT source, COUNT(*) AS records_count, AVG(rate) AS avg_rate, MIN(rate) AS min_rate, MAX(rate) AS max_rate
FROM currency_rates_realtime
GROUP BY source;

SELECT rate_date, rate
FROM currency_rates_batch
ORDER BY rate DESC
LIMIT 10;