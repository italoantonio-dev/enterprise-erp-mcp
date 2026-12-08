import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from enterprise_erp_mcp.auth_config import create_demo_token_entries


class DemoTokenConfigurationTests(unittest.TestCase):
    def test_read_token_gets_read_scope_only(self):
        entries = create_demo_token_entries("r" * 32, None)
        self.assertEqual(entries["r" * 32]["scopes"], ["erp:read"])

    def test_proposal_token_gets_read_and_proposal_scopes(self):
        entries = create_demo_token_entries("r" * 32, "p" * 32)
        self.assertEqual(entries["p" * 32]["scopes"], ["erp:read", "erp:propose"])

    def test_short_tokens_are_rejected(self):
        with self.assertRaises(ValueError):
            create_demo_token_entries("short", None)

    def test_same_token_cannot_have_ambiguous_demo_roles(self):
        token = "x" * 40
        with self.assertRaises(ValueError):
            create_demo_token_entries(token, token)

    def test_missing_tokens_produces_no_usable_credentials(self):
        self.assertEqual(create_demo_token_entries(None, None), {})


if __name__ == "__main__":
    unittest.main()
