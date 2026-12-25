import concurrent.futures
import time

import requests

API_URL = "http://localhost:8000/analyze_img"
IMAGE_URL = "https://cdn.galleries.smcloud.net/thumbs/gf-o5Hh-cdBx-xdMB_ludzie-praca-odpoczynek-9-j.webp"


def send_request():
    start = time.perf_counter()
    resp = requests.post(API_URL, json={"url": IMAGE_URL}, timeout=30)
    return resp.status_code, time.perf_counter() - start


def test_concurrency(n: int):
    print(f"\n=== {n} równoczesnych żądań ===")
    with concurrent.futures.ThreadPoolExecutor(max_workers=n) as ex:
        results = list(ex.map(lambda _: send_request(), range(n)))
    times = [r[1] for r in results]
    print(f"Średni czas odpowiedzi: {sum(times)/len(times):.3f}s")
    print(f"Maksymalny czas:        {max(times):.3f}s")
    print(f"Kody HTTP:              {set(r[0] for r in results)}")


if __name__ == "__main__":
    for n in (10, 20, 30):
        test_concurrency(n)
        time.sleep(2)