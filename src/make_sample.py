"""Writes SYNTHETIC files shaped like Bosch train_numeric/train_date, for testing only."""
import csv, random
random.seed(42)
stations = [("L0", 0), ("L0", 1), ("L1", 24), ("L3", 29), ("L3", 30)]
nf = [f"{l}_S{s}_F{i}" for l, s in stations for i in (0, 2)]
dt = [f"{l}_S{s}_D{i}" for l, s in stations for i in (1, 3)]
with open("data/train_numeric.csv", "w", newline="") as a, open("data/train_date.csv", "w", newline="") as b:
    n, d = csv.writer(a), csv.writer(b)
    n.writerow(["Id"] + nf + ["Response"])
    d.writerow(["Id"] + dt)
    for pid in range(1, 2001):
        seen = [random.random() < 0.6 for _ in stations]
        t = random.uniform(0, 1000)
        times = []
        for v in seen:
            t += random.uniform(0.01, 2)
            times += [f"{t:.2f}"] * 2 if v else ["", ""]
        vals = [f"{random.uniform(-0.3, 0.3):.3f}" if v else "" for v in seen for _ in range(2)]
        fail = int(random.random() < (0.05 if seen[3] else 0.01))
        n.writerow([pid] + vals + [fail])
        d.writerow([pid] + times)
