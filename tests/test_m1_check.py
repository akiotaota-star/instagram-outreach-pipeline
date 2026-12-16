"""Tests for the M1 readiness check: MCP handshake and missing-tool detection."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("m1_check", ROOT / "m1-claude" / "m1_check.py")
m1_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m1_check)

FAKE_SERVER = """
import json, sys
tools = json.loads(sys.argv[1])
for line in sys.stdin:
    msg = json.loads(line)
    if msg.get("method") == "initialize":
        print(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": {"protocolVersion": "2025-06-18",
              "capabilities": {"tools": {}}, "serverInfo": {"name": "fake", "version": "1"}}}), flush=True)
    elif msg.get("method") == "tools/list":
        print(json.dumps({"jsonrpc": "2.0", "id": msg["id"],
              "result": {"tools": [{"name": n, "inputSchema": {"type": "object"}} for n in tools]}}), flush=True)
"""


class M1CheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.server = Path(self.tmp.name) / "fake_server.py"
        self.server.write_text(FAKE_SERVER)

    def tearDown(self):
        self.tmp.cleanup()

    def command(self, tools):
        return [sys.executable, "-I", "-B", str(self.server), json.dumps(sorted(tools))]

    def test_handshake_returns_tool_names(self):
        self.assertEqual(m1_check.mcp_tools(self.command({"a", "b"})), {"a", "b"})

    def test_all_expected_tools_pass(self):
        status, _, detail = m1_check.check_mcp(self.command(m1_check.EXPECTED_TOOLS))
        self.assertEqual(status, m1_check.OK)
        self.assertIn("11", detail)

    def test_missing_tool_is_reported(self):
        tools = m1_check.EXPECTED_TOOLS - {"kontaktpruefung"}
        status, _, detail = m1_check.check_mcp(self.command(tools))
        self.assertEqual(status, m1_check.MISSING)
        self.assertIn("kontaktpruefung", detail)

    def test_broken_server_is_reported(self):
        status, _, _ = m1_check.check_mcp([sys.executable, "-c", "import sys; sys.exit(3)"])
        self.assertEqual(status, m1_check.MISSING)

    def autostart(self, items, filevault="FileVault is On."):
        return {name: status for status, name, _ in m1_check.check_autostart(items, filevault)}

    def test_autostart_detects_claude_and_openlid(self):
        result = self.autostart("Claude, OpenLid, Spotify\n")
        self.assertEqual(result["Autostart Claude"], m1_check.OK)
        self.assertEqual(result["Autostart OpenLid"], m1_check.OK)

    def test_missing_claude_autostart_fails(self):
        result = self.autostart("OpenLid\n")
        self.assertEqual(result["Autostart Claude"], m1_check.MISSING)

    def test_unreadable_login_items_only_warns(self):
        result = self.autostart("")
        self.assertEqual(result["Autostart Claude"], m1_check.WARN)
        self.assertEqual(result["Autostart OpenLid"], m1_check.WARN)

    def test_filevault_on_warns_about_manual_login(self):
        self.assertEqual(self.autostart("Claude")["Nach Neustart"], m1_check.WARN)
        self.assertEqual(self.autostart("Claude", "FileVault is Off.")["Nach Neustart"], m1_check.OK)

    def test_incomplete_workspace_fails(self):
        status, _, detail = m1_check.check_workspace(Path(self.tmp.name))
        self.assertEqual(status, m1_check.MISSING)
        self.assertIn("CLAUDE.md", detail)


if __name__ == "__main__":
    unittest.main()
