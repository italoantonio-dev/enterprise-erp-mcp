import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from enterprise_erp_mcp.service import (
    get_sales_order,
    list_erp_domains,
    propose_order_status_change,
    search_sales_orders,
)


class SyntheticERPServiceTests(unittest.TestCase):
    def test_domain_catalog_is_read_only_demo_metadata(self):
        domains = list_erp_domains()
        self.assertIn("sales_orders", domains)
        self.assertTrue(all(item["synthetic"] for item in domains.values()))

    def test_search_filters_by_status_and_caps_results(self):
        orders = search_sales_orders(status="open", limit=1)
        self.assertEqual(len(orders), 1)
        self.assertEqual(orders[0]["status"], "open")
        self.assertIn("SO-DEMO-", orders[0]["order_id"])

    def test_search_rejects_unknown_status_and_out_of_range_limit(self):
        with self.assertRaises(ValueError):
            search_sales_orders(status="shipped")
        with self.assertRaises(ValueError):
            search_sales_orders(limit=0)

    def test_order_lookup_returns_only_synthetic_order_or_none(self):
        order = get_sales_order("SO-DEMO-1001")
        self.assertIsNotNone(order)
        self.assertTrue(order["synthetic"])
        self.assertIsNone(get_sales_order("REAL-CUSTOMER-ORDER"))

    def test_proposal_does_not_change_the_order(self):
        before = get_sales_order("SO-DEMO-1001")
        proposal = propose_order_status_change("SO-DEMO-1001", "closed", "synthetic demo request")
        after = get_sales_order("SO-DEMO-1001")
        self.assertEqual(proposal["status"], "pending_human_approval")
        self.assertEqual(before, after)

    def test_proposal_requires_existing_demo_order_and_valid_status(self):
        with self.assertRaises(ValueError):
            propose_order_status_change("SO-DEMO-9999", "closed", "demo")
        with self.assertRaises(ValueError):
            propose_order_status_change("SO-DEMO-1001", "shipped", "demo")


if __name__ == "__main__":
    unittest.main()
