"""Engine tests. No network, no model calls: pure logic only."""

import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from engine import captions, config, episode as episode_mod, script, timeline, voice  # noqa: E402


def sample_episode():
    return {
        "episode_id": "otr_test",
        "title": "United Are A Car Crash",
        "format": "long",
        "presenters": ["danny", "marcus"],
        "turns": [
            {"id": 1, "speaker": "danny", "section": "hook", "text": "United are a car crash.",
             "emotion": "sarcastic", "stage": "", "visual_query": "football stadium", "source_ids": ["s1"]},
            {"id": 2, "speaker": "marcus", "section": "counter", "text": "That is a headline, not an argument.",
             "emotion": "dry", "stage": "laugh", "visual_query": "football crowd", "source_ids": []},
            {"id": 3, "speaker": "danny", "section": "verdict", "text": "They are still a car crash.",
             "emotion": "angry", "stage": "interrupt", "visual_query": "football stadium", "source_ids": []},
        ],
    }


class ConfigTests(unittest.TestCase):
    def test_brand_is_off_the_record(self):
        self.assertEqual(config.branding()["brand"], "OFF THE RECORD")

    def test_palette_tokens_resolve(self):
        self.assertEqual(config.colour("amber"), "#F2A65A")
        self.assertEqual(config.colour("blue"), "#318CE7")

    def test_voice_provider_is_gemini_only(self):
        self.assertEqual(config.voices()["engine"], "gemini")
        self.assertEqual(config.settings()["voice"]["provider"], "gemini")

    def test_presenters_load(self):
        people = config.presenters()
        self.assertIn("danny", people)
        self.assertIn("marcus", people)
        self.assertNotEqual(people["danny"]["voice"], people["marcus"]["voice"])


class EpisodeTests(unittest.TestCase):
    def test_valid_episode_passes(self):
        self.assertEqual(episode_mod.validate(sample_episode()), [])

    def test_duplicate_ids_rejected(self):
        doc = sample_episode()
        doc["turns"][1]["id"] = 1
        self.assertTrue(any("duplicate" in e for e in episode_mod.validate(doc)))

    def test_unknown_speaker_rejected(self):
        doc = sample_episode()
        doc["turns"][0]["speaker"] = "zoe"
        self.assertTrue(any("not in presenters" in e for e in episode_mod.validate(doc)))

    def test_missing_text_rejected(self):
        doc = sample_episode()
        doc["turns"][0]["text"] = ""
        self.assertTrue(any("missing text" in e for e in episode_mod.validate(doc)))

    def test_one_speaker_warns(self):
        doc = sample_episode()
        for turn in doc["turns"]:
            turn["speaker"] = "danny"
        self.assertIn("only one speaker in the whole episode", episode_mod.quality(doc))

    def test_stats_counts_reactions(self):
        stats = episode_mod.stats(sample_episode())
        self.assertEqual(stats["turns"], 3)
        self.assertEqual(stats["interruptions"], 1)
        self.assertEqual(stats["reactions"], 1)


class ScriptTests(unittest.TestCase):
    def test_speakers_map_to_danny_and_marcus(self):
        raw = {
            "title": "Test",
            "turns": [
                {"speaker": "a", "text": "United are done.", "stage": ""},
                {"speaker": "b", "text": "They are not.", "stage": "laugh"},
            ],
            "outro": {"speaker": "b", "text": "Bye."},
        }
        brief = {"topic": "United", "central_question": "Are they done?", "facts": []}
        doc = script.from_writer_script(raw, brief)
        self.assertEqual([t["speaker"] for t in doc["turns"]], ["danny", "marcus"])
        self.assertEqual(doc["turns"][1]["emotion"], "amused")
        self.assertEqual(episode_mod.validate(doc), [])

    def test_single_label_is_corrected_to_alternate(self):
        raw = {"title": "T", "turns": [
            {"speaker": "Marcus", "text": "One."},
            {"speaker": "Marcus", "text": "Two."},
            {"speaker": "Marcus", "text": "Three."},
        ]}
        brief = {"topic": "T", "central_question": "Q?", "facts": []}
        doc = script.from_writer_script(raw, brief)
        self.assertEqual([t["speaker"] for t in doc["turns"]], ["danny", "marcus", "danny"])

    def test_visual_query_matches_transfer_story(self):
        self.assertIn("transfer", script.visual_query_for("United agree fee for striker"))

    def test_prompt_renders_with_a_brief(self):
        brief = {"topic": "T", "central_question": "Q?", "facts": [
            {"source_id": "s1", "headline": "H", "sport": "football",
             "source": "BBC", "summary": "S", "url": "u", "published": ""}]}
        prompt = script.build_prompt(brief, focus="United")
        self.assertIn("OFF THE RECORD", prompt)
        self.assertIn("EDITORIAL FOCUS: United", prompt)

    def test_sections_span_the_episode(self):
        self.assertEqual(script._section_for(0, 10), "hook")
        self.assertEqual(script._section_for(9, 10), "verdict")


class CaptionTests(unittest.TestCase):
    def test_colours_are_bgr(self):
        self.assertEqual(captions._ass_colour("#F2A65A"), "5AA6F2")
        self.assertEqual(captions._ass_colour("#318CE7"), "E78C31")

    def test_captions_never_drop_words(self):
        text = "United have turned rebuilding into a business model and nobody upstairs notices"
        ass = captions.build({"segments": [{"id": 1, "speaker": "danny", "start": 0,
                                            "duration": 4, "text": text}]})
        body = [line for line in ass.splitlines() if line.startswith("Dialogue")][0]
        spoken = body.rsplit(",,", 1)[1].replace("\\N", " ")
        self.assertEqual(" ".join(spoken.split()), text)

    def test_speaker_style_is_used(self):
        ass = captions.build({"segments": [
            {"id": 1, "speaker": "marcus", "start": 0, "duration": 2, "text": "No."}]})
        self.assertIn(",Marcus,", ass)


class TimelineTests(unittest.TestCase):
    def test_broll_appears_after_six_seconds(self):
        doc = sample_episode()
        timings = {"segments": [
            {"id": 1, "speaker": "danny", "start": 0, "duration": 8, "text": "a"},
            {"id": 2, "speaker": "marcus", "start": 8, "duration": 8, "text": "b"},
            {"id": 3, "speaker": "danny", "start": 16, "duration": 5, "text": "c"},
        ]}
        plan = timeline.build(doc, timings)
        types = [scene["type"] for scene in plan["scenes"]]
        self.assertEqual(types[0], "debate")
        self.assertTrue({"broll", "tactical"} & set(types))
        self.assertEqual(plan["duration"], 21.0)


class VoiceTests(unittest.TestCase):
    def test_take_body_names_both_hosts(self):
        body = voice.take_body("model", [
            {"speaker": "danny", "text": "Hello", "stage": ""},
            {"speaker": "marcus", "text": "No", "stage": "laugh"},
        ])
        speakers = body["generation_config"]["speech_config"]["speakers"]
        self.assertEqual([s["speaker"] for s in speakers], ["Danny", "Marcus"])
        self.assertIn("laughing", body["input"][0]["content"][1]["annotations"][0]["style"])

    def test_timings_are_contiguous(self):
        turns = [{"speaker": "danny", "text": "one two three"}, {"speaker": "marcus", "text": "four"}]
        segments = voice.estimate_timings(turns, 10.0)
        self.assertAlmostEqual(segments[0]["start"], 0.0)
        self.assertAlmostEqual(segments[-1]["start"] + segments[-1]["duration"], 10.0, places=3)


if __name__ == "__main__":
    unittest.main()
