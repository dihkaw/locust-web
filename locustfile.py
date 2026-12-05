import os, json, random
import locust.stats
from locust import HttpUser, task, between

# flush CSV lebih sering supaya grafik langsung di web app tidak tertinggal
locust.stats.CSV_STATS_FLUSH_INTERVAL_SEC = 2

PATHS = json.loads(os.getenv("LT_PATHS", '["/"]')) or ["/"]
METHOD = os.getenv("LT_METHOD", "GET")
HEADERS = json.loads(os.getenv("LT_HEADERS", "{}"))
BODY = os.getenv("LT_BODY", "")
TIMEOUT = float(os.getenv("LT_TIMEOUT", "30"))
WMIN = float(os.getenv("LT_WAIT_MIN", "1"))
WMAX = max(WMIN, float(os.getenv("LT_WAIT_MAX", "3")))


class WebUser(HttpUser):
    wait_time = between(WMIN, WMAX)

    def on_start(self):
        self.client.headers.update(HEADERS)

    @task
    def hit(self):
        path = random.choice(PATHS)
        kw = {"data": BODY} if BODY and METHOD in ("POST", "PUT") else {}
        with self.client.request(METHOD, path, name=path, timeout=TIMEOUT, catch_response=True, **kw) as r:
            if r.status_code == 0:
                r.failure(f"Koneksi gagal: {str(getattr(r, 'error', ''))[:120]}")
            elif r.status_code >= 400:
                r.failure(f"HTTP {r.status_code}")
            else:
                r.success()
