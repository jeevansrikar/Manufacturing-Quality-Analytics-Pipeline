"""SQL analysis; writes one CSV folder per question."""
import sys
from pyspark.sql import SparkSession

src, out = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/")
min_parts = int(sys.argv[3]) if len(sys.argv) > 3 else 500
spark = SparkSession.builder.appName("bosch-analysis").getOrCreate()
for t in ("parts", "station_visits"):
    spark.read.parquet(f"{src}/{t}").createOrReplaceTempView(t)

queries = {
"station_risk": f"""
  SELECT v.line, v.station, COUNT(*) AS parts, SUM(p.failed) AS failures,
         ROUND(100 * AVG(p.failed), 3) AS failure_pct,
         ROUND(AVG(p.failed) / (SELECT AVG(failed) FROM parts), 2) AS lift
  FROM station_visits v JOIN parts p USING (part_id)
  GROUP BY v.line, v.station HAVING COUNT(*) >= {min_parts}
  ORDER BY lift DESC""",
"route_risk": f"""
  WITH r AS (SELECT part_id, concat_ws('>', sort_array(collect_set(station))) AS route
             FROM station_visits GROUP BY part_id)
  SELECT route, COUNT(*) AS parts, SUM(failed) AS failures,
         ROUND(100 * AVG(failed), 3) AS failure_pct
  FROM r JOIN parts USING (part_id)
  GROUP BY route HAVING COUNT(*) >= {min_parts}
  ORDER BY failure_pct DESC LIMIT 20""",
"station_gaps": f"""
  WITH g AS (SELECT station, first_time - LAG(last_time) OVER (
               PARTITION BY part_id ORDER BY first_time, station) AS gap
             FROM station_visits)
  SELECT station, COUNT(*) AS moves, ROUND(AVG(gap), 3) AS avg_gap_units
  FROM g WHERE gap IS NOT NULL
  GROUP BY station HAVING COUNT(*) >= {min_parts}
  ORDER BY avg_gap_units DESC""",
}
for name, q in queries.items():
    df = spark.sql(q)
    print(f"== {name}")
    df.show(10, truncate=False)
    df.coalesce(1).write.mode("overwrite").csv(f"{out}/{name}", header=True)
