import unittest
from datetime import datetime, timedelta, timezone

import server


class ClockZoneTests(unittest.TestCase):
    def test_default_and_utc_aliases(self):
        for value in (None, "", "UTC", "utc", "GMT", "Z"):
            query = {} if value is None else {"tz": [value]}
            self.assertEqual(server.clock_zone(query), timezone.utc)

    def test_iana_zone(self):
        if server.ZoneInfo is None:
            self.skipTest("no zoneinfo here")
        zone = server.clock_zone({"tz": ["Asia/Kolkata"]})
        self.assertEqual(
            datetime(2026, 1, 1, 12, 0, tzinfo=zone).utcoffset(),
            timedelta(hours=5, minutes=30),
        )

    def test_fixed_offsets(self):
        self.assertEqual(
            server.clock_zone({"tz": ["UTC+05:30"]}).utcoffset(None),
            timedelta(hours=5, minutes=30),
        )
        self.assertEqual(
            server.clock_zone({"tz": ["GMT-8"]}).utcoffset(None),
            timedelta(hours=-8),
        )

    def test_unknown_zone_falls_back_to_utc(self):
        self.assertEqual(server.clock_zone({"tz": ["Mars/Olympus"]}), timezone.utc)

    def test_kolkata_without_zoneinfo(self):
        real_zone_info = server.ZoneInfo
        try:
            server.ZoneInfo = None
            zone = server.clock_zone({"tz": ["Asia/Kolkata"]})
            self.assertEqual(zone.utcoffset(None), timedelta(hours=5, minutes=30))
            svg = server.clock_svg({"tz": ["Asia/Kolkata"], "seconds": ["0"]})
            self.assertIn("<svg", svg)
        finally:
            server.ZoneInfo = real_zone_info


if __name__ == "__main__":
    unittest.main()
