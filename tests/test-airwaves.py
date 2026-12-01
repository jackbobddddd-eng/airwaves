#!/usr/bin/env python3
"""Tests for airwaves: no network needed except the two live-source checks,
which skip when the connection is down."""
import importlib.machinery
import importlib.util
import os
import subprocess
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOOL = os.path.join(ROOT, "airwaves")

def read_source():
    with open(TOOL) as fh:
        return fh.read()


spec = importlib.util.spec_from_loader(
    "airwaves_mod",
    importlib.machinery.SourceFileLoader("airwaves_mod", TOOL))
aw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aw)


class TestParsing(unittest.TestCase):
    def test_help_exits_zero(self):
        self.assertEqual(subprocess.run([TOOL, "--help"],
                                        capture_output=True).returncode, 0)

    def test_unknown_command_exits_two(self):
        self.assertEqual(subprocess.run([TOOL, "nonsense"],
                                        capture_output=True).returncode, 2)

    def test_camera_sources_declare_terms(self):
        for key, src in aw.CAMERA_SOURCES.items():
            self.assertIn("terms", src, f"{key} has no terms link")
            self.assertTrue(src["terms"].startswith("http"))

    def test_every_source_has_a_name_and_description(self):
        for key, src in aw.CAMERA_SOURCES.items():
            self.assertTrue(src["name"])
            self.assertTrue(src["what"])


class TestNoAttackSurface(unittest.TestCase):
    """The whole point: this tool reads public directories and talks on a LAN.
    It must never scan, guess credentials, or touch anyone's device."""

    def test_no_port_scanning(self):
        src = read_source()
        for banned in ("nmap", "masscan", "connect_ex", "portscan",
                       "SYN", "syn_scan"):
            self.assertNotIn(banned, src, f"found {banned} in the source")

    def test_no_credential_guessing(self):
        src = read_source().lower()
        for banned in ("admin:admin", "default_password", "bruteforce",
                       "wordlist", "password_list"):
            self.assertNotIn(banned, src, f"found {banned}")

    def test_no_radio_transmission(self):
        """Multicast on a LAN is fine; ham/marine/aviation bands are not."""
        src = read_source().lower()
        for banned in ("rpitx", "hackrf", "rtl_sdr", "soapy", "gnuradio",
                       "frequency"):
            self.assertNotIn(banned, src, f"found {banned}")

    def test_multicast_is_administratively_scoped(self):
        """239.0.0.0/8 is site-local. Anything else could leave the LAN."""
        first_octet = int(aw.TALKIE_GROUP.split(".")[0])
        self.assertTrue(239 <= first_octet <= 239,
                        f"{aw.TALKIE_GROUP} is not administratively scoped")

    def test_ttl_is_one(self):
        """TTL 1 keeps every packet on the local link."""
        src = read_source()
        self.assertIn("IP_MULTICAST_TTL, 1", src)


class TestTalkieSocket(unittest.TestCase):
    def test_two_sockets_can_bind(self):
        """Two copies of the tool on one Mac must both bind, or testing
        before involving a second computer is impossible."""
        a = aw.talkie_socket()
        try:
            b = aw.talkie_socket()
            b.close()
        finally:
            a.close()

    def test_messages_round_trip(self):
        sender = aw.talkie_socket()
        receiver = aw.talkie_socket()
        receiver.settimeout(2.0)
        try:
            msg = aw.TALKIE_MAGIC + b'{"from":"tester","text":"ping"}'
            sender.sendto(msg, (aw.TALKIE_GROUP, aw.TALKIE_PORT))
            data, _ = receiver.recvfrom(2048)
            self.assertTrue(data.startswith(aw.TALKIE_MAGIC))
            self.assertIn(b"ping", data)
        finally:
            sender.close()
            receiver.close()


class TestLiveSources(unittest.TestCase):
    """The two real sources. Skipped when there is no connection."""

    def test_caltrans_returns_cameras(self):
        try:
            cams = aw.cams_caltrans(limit=2, district="3")
        except Exception as exc:
            self.skipTest(f"no connection: {exc}")
        if not cams:
            self.skipTest("Caltrans returned nothing (offline?)")
        self.assertGreaterEqual(len(cams), 1)
        cam = cams[0][1]
        self.assertIn("imageData", cam)
        url = cam["imageData"]["static"]["currentImageURL"]
        self.assertTrue(url.startswith("https://"), url)

    def test_radio_returns_stations(self):
        try:
            stations = aw.radio_search("jazz", limit=3)
        except Exception as exc:
            self.skipTest(f"no connection: {exc}")
        self.assertGreaterEqual(len(stations), 1)
        self.assertTrue(any(s.get("url_resolved") for s in stations))


if __name__ == "__main__":
    unittest.main(verbosity=2)
