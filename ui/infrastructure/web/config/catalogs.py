import json
from pathlib import Path

CATALOGS_PATH = Path(__file__).with_name("catalogs.json")

with CATALOGS_PATH.open(encoding="utf-8") as catalogs_file:
    _catalogs = json.load(catalogs_file)

TONES: list[str] = _catalogs["agent_tones"]
LANGUAGES: dict[str, str] = _catalogs["agent_languages"]
PROVIDERS: dict[str, str] = _catalogs["agent_providers"]
WEEKDAYS: list[tuple[str, str]] = [
    (day["code"], day["label"]) for day in _catalogs["weekdays"]
]
TENANT_STATUS: dict[str, str] = _catalogs["tenant_status"]
SUBSCRIPTION_STATUS: dict[str, str] = _catalogs["subscription_status"]
