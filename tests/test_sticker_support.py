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


    def test_custom_emoji_shortcode_is_converted_to_discord_markup(self):
        from types import SimpleNamespace
        from sticker_support import normalize_custom_emoji_shortcodes

        guild = SimpleNamespace(emojis=[
            SimpleNamespace(name="fysad", id=12345, animated=False, available=True),
            SimpleNamespace(name="fyangle", id=67890, animated=True, available=True),
        ])
        result = normalize_custom_emoji_shortcodes(
            "That is sad :fysad: and animated :fyangle:!", guild
        )
        self.assertEqual(
            result,
            "That is sad <:fysad:12345> and animated <a:fyangle:67890>!",
        )

    def test_unknown_and_existing_emoji_markup_are_preserved(self):
        from types import SimpleNamespace
        from sticker_support import normalize_custom_emoji_shortcodes

        guild = SimpleNamespace(emojis=[
            SimpleNamespace(name="fysad", id=12345, animated=False, available=True),
        ])
        value = "Unknown :not_here: and existing <:fysad:12345>"
        self.assertEqual(normalize_custom_emoji_shortcodes(value, guild), value)


    def test_unavailable_custom_emoji_is_not_emitted(self):
        from types import SimpleNamespace
        from sticker_support import normalize_custom_emoji_shortcodes

        guild = SimpleNamespace(emojis=[
            SimpleNamespace(name="fysad", id=12345, animated=False, available=False),
        ])
        self.assertEqual(
            normalize_custom_emoji_shortcodes(":fysad:", guild),
            ":fysad:",
        )


    def test_shortcode_is_unchanged_without_guild_context(self):
        from sticker_support import normalize_custom_emoji_shortcodes

        self.assertEqual(
            normalize_custom_emoji_shortcodes(":fysad:", None),
            ":fysad:",
        )


if __name__ == "__main__":
    unittest.main()
