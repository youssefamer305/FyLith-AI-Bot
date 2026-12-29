import json
import unittest

from sticker_support import sticker_metadata, summarize_lottie_json


class StickerSupportTests(unittest.TestCase):
    def test_sticker_metadata_includes_description_tags_and_format(self):
        class Format:
            name = "lottie"

        class Sticker:
            id = 123
            name = "hello"
            description = "A waving character"
            tags = "wave, hello"
            format = Format()

        result = sticker_metadata(Sticker())
        self.assertIn("A waving character", result)
        self.assertIn("wave, hello", result)
        self.assertIn("lottie", result)
        self.assertIn("123", result)

    def test_lottie_summary_extracts_canvas_and_text(self):
        payload = {
            "w": 512, "h": 512, "fr": 30, "ip": 0, "op": 60,
            "layers": [{"nm": "Main character", "t": {"d": {"k": [
                {"s": {"t": "HELLO!"}}
            ]}}}],
        }
        result = summarize_lottie_json(json.dumps(payload).encode())
        self.assertIn("512x512", result)
        self.assertIn("2.00s", result)
        self.assertIn("HELLO!", result)
        self.assertIn("Main character", result)

    def test_invalid_lottie_payload_is_handled(self):
        self.assertIn("could not be parsed", summarize_lottie_json(b"not json"))


if __name__ == "__main__":
    unittest.main()
