import unittest

import server
import wsgi


def count_frames(gif):
    i = 38  # header, screen, color table, loop extension
    frames = 0
    while i < len(gif) and gif[i] != 0x3B:
        assert gif[i:i + 2] == b"\x21\xf9"
        i += 8
        assert gif[i] == 0x2C
        i += 11
        while gif[i]:
            i += 1 + gif[i]
        i += 1
        frames += 1
    return frames


class ClockGifTests(unittest.TestCase):
    def test_gif_is_animated(self):
        gif = server.clock_gif({"tz": ["Asia/Kolkata"]})
        self.assertTrue(gif.startswith(b"GIF89a"))
        self.assertIn(b"NETSCAPE2.0", gif)
        self.assertEqual(count_frames(gif), 12)
        self.assertTrue(gif.endswith(b";"))

    def test_wsgi_serves_gif(self):
        status = {}
        environ = {"REQUEST_METHOD": "GET", "PATH_INFO": "/api/clock.gif", "QUERY_STRING": "tz=Asia%2FKolkata"}

        def start(value, headers):
            status["value"] = value
            status["headers"] = dict(headers)

        body = b"".join(wsgi.application(environ, start))
        self.assertEqual(status["value"], "200 OK")
        self.assertEqual(status["headers"]["Content-Type"], "image/gif")
        self.assertTrue(body.startswith(b"GIF89a"))


if __name__ == "__main__":
    unittest.main()
