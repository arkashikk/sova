import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from pathlib import Path
from hashlib import sha256


USER_AGENT = "SOVA-learning/0.1 (https://github.com/arkashikk/sova)"


def fetch_bytes(url: str) -> bytes:
    cache_dir = Path(".cache/http")
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_key = sha256(url.encode("utf-8")).hexdigest()
    cache_file = cache_dir / cache_key

    if cache_file.is_file():
        print("Из кэша")
        return cache_file.read_bytes()

    request = Request(url, headers={'User-Agent': USER_AGENT})
    max_attempts = 3

    for attempt in range(1, max_attempts+1):
        try:
            with urlopen(request, timeout=5) as response:
                print("HTTP", response.status, response.headers.get("Content-Type"))
                body = response.read()
                cache_file.write_bytes(body)
                return body

        except HTTPError as error:
            if error.code not in (502, 503, 504) or attempt == max_attempts:
                raise
            print(f"Попытка {attempt}: HTTP {error.code}")
            error.close()

        except (TimeoutError, URLError) as error:
            reason = getattr(error, 'reason', error)
            if not isinstance(reason, TimeoutError) or attempt == max_attempts:
                raise
            print(f"Попытка {attempt}: истёк таймаут")

        time.sleep(attempt)