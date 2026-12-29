CREATE EXTERNAL TABLE IF NOT EXISTS parts (part_id BIGINT, failed INT)
STORED AS PARQUET LOCATION 'hdfs://namenode:8020/bosch/silver/parts';

CREATE EXTERNAL TABLE IF NOT EXISTS measurements (part_id BIGINT, station INT, feature STRING, value DOUBLE)
PARTITIONED BY (line STRING) STORED AS PARQUET LOCATION 'hdfs://namenode:8020/bosch/silver/measurements';

CREATE EXTERNAL TABLE IF NOT EXISTS station_visits (part_id BIGINT, station INT, first_time DOUBLE, last_time DOUBLE)
PARTITIONED BY (line STRING) STORED AS PARQUET LOCATION 'hdfs://namenode:8020/bosch/silver/station_visits';

MSCK REPAIR TABLE measurements;
MSCK REPAIR TABLE station_visits;

SELECT COUNT(*), SUM(failed) FROM parts;
