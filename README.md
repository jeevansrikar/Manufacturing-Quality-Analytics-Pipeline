# Manufacturing Quality Analytics (Bosch)
**Question:** which stations and routes should a quality team inspect first?

`CSV -> HDFS -> PySpark (wide to long, checks) -> Parquet -> Hive / Spark SQL`

## Run (needs Docker)
1. Download `train_numeric.csv.zip` and `train_date.csv.zip` from the Kaggle competition
   "Bosch Production Line Performance" and unzip them.
2. Take the same first 100,000 parts from each (Git Bash on Windows, or Linux/macOS), from the project folder:

       head -n 100001 /path/to/train_numeric.csv > data/train_numeric.csv
       head -n 100001 /path/to/train_date.csv > data/train_date.csv

3. Start and load HDFS (on Git Bash, first run `export MSYS_NO_PATHCONV=1`):

       docker compose up -d
       docker compose exec namenode hdfs dfs -mkdir -p /bosch/raw
       docker compose exec namenode hdfs dfs -put -f /data/train_numeric.csv /data/train_date.csv /bosch/raw/

4. Process, analyse, create Hive tables:

       docker compose exec spark /opt/spark/bin/spark-submit --driver-memory 4g /app/src/pipeline.py hdfs://namenode:8020/bosch/raw hdfs://namenode:8020/bosch/silver
       docker compose exec spark /opt/spark/bin/spark-submit /app/src/analysis.py hdfs://namenode:8020/bosch/silver file:///app/results
       docker compose exec hive beeline -u jdbc:hive2://localhost:10000 -f /sql/hive_tables.sql

## Limits
- The first 100,000 rows are a convenience sample, not a random one.
- Station and route results are associations, not proven causes.
- Timestamps are anonymised units.

## Results
Sample: first 100,000 parts, 568 failures (0.57%).

| Station | Parts | Failures | Failure rate | vs average |
|---|---|---|---|---|
| L3 S32 | 2,091 | 100 | 4.78% | 8.4x |
| L1 S24 | 15,239 | 138 | 0.91% | 1.6x |
| L2 S26 | 18,232 | 145 | 0.80% | 1.4x |

**Recommendation:** inspect L3 S32 first. This is an association, not proof of cause.

Longest average waits were before stations 28, 26, 38 and 27 (anonymised time units).
