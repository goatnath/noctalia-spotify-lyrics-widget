import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


class PlayerStateTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        source = Path(__file__).resolve().parents[1] / "spotify_lyrics_daemon.py"
        spec = importlib.util.spec_from_file_location("lyrics_daemon", source)
        self.module = importlib.util.module_from_spec(spec)
        with patch("pathlib.Path.home", return_value=Path(directory.name)), patch.dict(
            sys.modules, {"syncedlyrics": Mock()}
        ):
            spec.loader.exec_module(self.module)
        self.daemon = self.module.SpotifyLyricsDaemon()

    def test_metadata_keeps_exact_instance_and_empty_fields(self):
        fields = ["spotify.instance42", "Paused", "", "曲 ||| 🎵", "", ""]
        replies = [b"firefox.instance99\nspotify.instance42\n", ("\x1f".join(fields) + "\n").encode()]
        with patch.object(self.module.subprocess, "check_output", side_effect=replies) as calls:
            player = self.daemon.get_player_status()
        self.assertEqual(calls.call_args.args[0][2], "spotify.instance42")
        self.assertEqual(player["player"], fields[0])
        self.assertEqual(player["title"], fields[3])
        self.assertEqual(player["position_ms"], 0)
        self.assertEqual(player["artist"], "")

    def test_playing_and_stopped_snapshots(self):
        player = dict(player="spotify.instance42", title="Song", artist="Artist",
                      position_ms=0, art_path="", status="Playing")
        for reported_player in [player, None]:
            with (
                self.subTest(player=reported_player),
                patch.object(self.daemon, "get_player_status", return_value=reported_player),
                patch.object(self.daemon, "get_parsed_lyrics", return_value=[]),
                patch.object(self.module.time, "sleep", side_effect=StopIteration),
                self.assertRaises(StopIteration),
            ):
                self.daemon.run()
            snapshot = json.loads(self.module.CURRENT_STATE_FILE.read_text())
            if reported_player:
                self.assertEqual(snapshot["player"], player["player"])
            else:
                self.assertEqual(snapshot, {"status": "Stopped"})
