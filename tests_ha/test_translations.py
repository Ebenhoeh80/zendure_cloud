"""Every sensor has a name in every shipped language, and no translation key is orphaned."""

import json
import pathlib

from custom_components.zendure_cloud.sensor import SENSORS

COMPONENT = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "zendure_cloud"


def _load(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_every_sensor_has_a_name_in_every_language():
    for language in ("strings.json", "translations/en.json", "translations/de.json"):
        names = _load(COMPONENT / language)["entity"]["sensor"]
        missing = sorted(d.key for d in SENSORS if d.key not in names)
        assert missing == [], f"{language} lacks names for {missing}"


def test_no_orphaned_sensor_names():
    keys = {d.key for d in SENSORS}
    for language in ("strings.json", "translations/en.json", "translations/de.json"):
        names = _load(COMPONENT / language)["entity"]["sensor"]
        assert sorted(set(names) - keys) == [], language
