import httpx
from urllib.parse import urlsplit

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

    with httpx.Client(
        timeout=10,
        follow_redirects=False,
        trust_env=False
    ) as client:
        response = client.request(method, url)

        return {
            "status_code": response.status_code,
            "is_available": 200 <= response.status_code < 400,
            "error_message": None
        }
