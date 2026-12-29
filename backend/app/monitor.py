import os
import httpx
from time import perf_counter
from urllib.parse import urlsplit
from dotenv import load_dotenv

load_dotenv()

ALLOWED_HOSTS = {
    "example.com",
    "httpbin.org",
    "jsonplaceholder.typicode.com",
    "api.github.com"
}


def validate_target(url):
    target = urlsplit(url)

    if (
        target.scheme != "https"
        or target.hostname not in ALLOWED_HOSTS
        or target.username is not None
        or target.password is not None
        or target.port not in (None, 443)
    ):
        raise ValueError("Monitoring target is not approved")


def check_endpoint(url, method="GET"):
    validate_target(url)

    start_time = perf_counter()
    timeout = float(os.getenv("REQUEST_TIMEOUT", "10"))

    try:
        with httpx.Client(
            timeout=timeout,
            follow_redirects=False,
            trust_env=False
        ) as client:
            response = client.request(method, url)

            return {
                "status_code": response.status_code,
                "response_time": round(
                    (perf_counter() - start_time) * 1000, 2
                ),
                "is_available": 200 <= response.status_code < 400,
                "error_message": None
            }

    except httpx.TimeoutException:
        error = "Request timed out"

    except httpx.RequestError:
        error = "Network connection failed"

    return {
        "status_code": None,
        "response_time": round(
            (perf_counter() - start_time) * 1000, 2
        ),
        "is_available": False,
        "error_message": error
    }
