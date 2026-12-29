"""Reshape wide Bosch CSVs into long Parquet tables, with data checks."""
import sys
from pyspark.sql import SparkSession, functions as F

src, out = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/")
spark = (SparkSession.builder.appName("bosch-pipeline")
         .config("spark.sql.shuffle.partitions", "16").getOrCreate())

def read(name):
    return spark.read.csv(f"{src}/{name}", header=True)

def to_long(df, cols):
    long = df.unpivot(["Id"], cols, "feature", "value").where("value IS NOT NULL")
    p = F.split("feature", "_")
    return long.select(
        F.col("Id").cast("long").alias("part_id"),
        p[0].alias("line"),
        F.expr("cast(substring(split(feature, '_')[1], 2) as int)").alias("station"),
        "feature",
        F.col("value").cast("double").alias("value"))

num, date = read("train_numeric.csv"), read("train_date.csv")
parts = num.select(F.col("Id").cast("long").alias("part_id"),
                   F.col("Response").cast("int").alias("failed"))

# Checks: unique IDs, valid labels, same parts in both files
assert parts.count() == parts.select("part_id").distinct().count(), "duplicate part IDs"
assert parts.where("failed IS NULL OR failed NOT IN (0, 1)").count() == 0, "bad Response"
ids_d = date.select(F.col("Id").cast("long").alias("part_id"))
assert ids_d.count() == ids_d.distinct().count(), "duplicate IDs in date file"
assert parts.select("part_id").exceptAll(ids_d).count() == 0, "parts missing from date file"
assert ids_d.exceptAll(parts.select("part_id")).count() == 0, "extra parts in date file"

meas = to_long(num, [c for c in num.columns if c not in ("Id", "Response")])
visits = (to_long(date, [c for c in date.columns if c != "Id"])
          .groupBy("part_id", "line", "station")
          .agg(F.min("value").alias("first_time"), F.max("value").alias("last_time")))

parts.write.mode("overwrite").parquet(f"{out}/parts")
meas.write.mode("overwrite").partitionBy("line").parquet(f"{out}/measurements")
visits.write.mode("overwrite").partitionBy("line").parquet(f"{out}/station_visits")

for t in ("parts", "measurements", "station_visits"):
    print(f"{t}: {spark.read.parquet(f'{out}/{t}').count():,} rows")
