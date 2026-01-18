import yaml
from urllib.parse import urlparse

with open("config/tos_allowlist.yaml") as f:
    ALLOWED_DOMAINS = yaml.safe_load(f)["allowed_domains"]

def is_domain_allowed(url: str) -> bool:
    domain = urlparse(url).netloc
    return any(domain.endswith(d) for d in ALLOWED_DOMAINS)
