"""Check the static Pages input. Live HTTP and device routing need separate checks."""

import json
import unittest
from pathlib import Path


WELL_KNOWN = Path(__file__).resolve().parents[1] / "site" / ".well-known"

# Review intentional key rotations with mobile maintainers (README, App links).
FINGERPRINTS = [
    "0A:97:98:82:38:DA:32:B7:2B:F6:96:02:17:49:2B:D1:F9:24:5F:45:8A:BC:55:53:95:58:DA:D1:08:7E:44:B2",
    "CD:9C:71:9E:16:1E:98:19:F4:A9:B5:44:8F:35:E4:67:EB:F6:DC:96:9D:AE:37:2D:76:9F:F8:B0:9D:BA:B4:D2",
    "58:60:A6:B4:A8:27:10:64:BA:3E:4C:C0:B0:05:BE:13:EF:D0:EC:FA:72:9F:F0:85:55:6B:FA:50:8A:84:6B:0D",
    "BC:D6:8A:EE:28:1A:15:4A:CF:85:0F:78:7D:03:9E:75:BC:91:7B:6A:54:BA:50:34:1A:4B:AC:2D:70:F2:5D:90",
]


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate JSON field")
    return fields


def read_json(name):
    return json.loads((WELL_KNOWN / name).read_text("utf-8"), object_pairs_hook=unique_fields)


class AppLinks(unittest.TestCase):
    def test_ios_invite_scope(self):
        data = read_json("apple-app-site-association")
        (detail,) = data["applinks"]["details"]
        (component,) = detail["components"]
        component.pop("comment", None)
        self.assertEqual(detail, {
            "appIDs": ["4H4Z446LHS.com.sablers.caly"],
            "components": [{"/": "/i/*"}],
        })

    def test_android_app_and_keys(self):
        (statement,) = read_json("assetlinks.json")
        keys = statement["target"].pop("sha256_cert_fingerprints")
        self.assertIsInstance(keys, list)
        self.assertCountEqual(keys, FINGERPRINTS)
        self.assertEqual(statement, {
            "relation": ["delegate_permission/common.handle_all_urls"],
            "target": {"namespace": "android_app", "package_name": "com.sablers.cale"},
        })


if __name__ == "__main__":
    unittest.main()
