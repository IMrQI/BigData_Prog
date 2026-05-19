batch_rates = LOAD '/user/cloudera/raw_data/batch/currency_rates.csv'
USING PigStorage(',')
AS (
    source:chararray,
    event_type:chararray,
    record_id:int,
    rate_date:chararray,
    rate:double,
    base_rate:double,
    sent_at:chararray
);

clean_batch = FILTER batch_rates BY source != 'source';

ordered_rates = ORDER clean_batch BY rate DESC;

top10_rates = LIMIT ordered_rates 10;

result = FOREACH top10_rates GENERATE
    rate_date AS rate_date,
    rate AS rate;

STORE result INTO '/user/cloudera/results_currency_pig';

DUMP result;