import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/verifying-sales-leads/scripts"))

from export_review_workbook import write_sales_workbook
from leadlib import finalize_record, validate_campaign
import manage_batches


class ExpansionPartnerTests(unittest.TestCase):
    def setUp(self):
        self.campaign = {
            "id": "germany-partners",
            "objective": "find_expansion_partners",
            "market": {"name": "ドイツ", "keywords": ["Germany"]},
            "partner_requirements": {
                "scope": "業界横断",
                "roles": ["market_entry_support"],
                "market_terms": ["Germany", "Deutschland"],
                "local_required_roles": [],
            },
        }
        self.url = "https://example.com/"
        self.page_text = "We advise on German labelling. We provide market entry support in Germany. Based in Paris."
        self.crawl = {"canonical_url": self.url, "site_status": "active", "pages": [{"url": self.url, "text": self.page_text}]}
        self.assessment = {
            "company_name": "Example",
            "recommendation": "accepted",
            "claims": [
                self.evidence("product", "We advise on German labelling."),
                self.evidence("buyer_role", "We provide market entry support in Germany."),
                self.evidence("target_market", "We provide market entry support in Germany."),
            ],
            "partner": {
                "primary_category": "cross_industry_support",
                "other_categories": [],
                "roles": [{"role": "market_entry_support", **self.evidence("buyer_role", "We provide market entry support in Germany.")}],
                "office_location": "パリ、フランス",
                "market_presence": "cross_border",
                "office_evidence": self.evidence("target_market", "Based in Paris."),
            },
        }

    def evidence(self, claim_type, original):
        return {"type": claim_type, "evidence_url": self.url, "evidence_text_original": original}

    def test_campaign_without_product_and_required_market_terms(self):
        self.assertEqual(validate_campaign(self.campaign), [])
        self.campaign["partner_requirements"]["market_terms"] = []
        self.assertTrue(validate_campaign(self.campaign))

    def test_accepts_cross_border_support_without_case_study(self):
        result = finalize_record(self.crawl, self.assessment, self.campaign)
        self.assertEqual(result["verification_status"], "accepted")
        self.assertEqual(result["partner"]["target_market"], "ドイツ")
        self.assertEqual(result["partner"]["office_location"], "パリ、フランス")

    def test_requires_target_country_inside_evidence(self):
        self.crawl["pages"][0]["text"] += " We support market entry throughout Europe."
        self.assessment["claims"][2] = self.evidence("target_market", "We support market entry throughout Europe.")
        self.assertEqual(finalize_record(self.crawl, self.assessment, self.campaign)["verification_status"], "review")

    def test_local_required_and_non_accepted_recommendation(self):
        self.campaign["partner_requirements"]["local_required_roles"] = ["market_entry_support"]
        self.assertEqual(finalize_record(self.crawl, self.assessment, self.campaign)["verification_status"], "review")
        self.campaign["partner_requirements"]["local_required_roles"] = []
        self.assessment["recommendation"] = "review"
        self.assertEqual(finalize_record(self.crawl, self.assessment, self.campaign)["verification_status"], "review")

    def test_wrong_role_or_missing_role_evidence_goes_to_review(self):
        self.assessment["partner"]["roles"][0]["evidence_text_original"] = "Invented claim"
        self.assertEqual(finalize_record(self.crawl, self.assessment, self.campaign)["verification_status"], "review")

    def test_cross_border_classification_needs_verified_office_evidence(self):
        del self.assessment["partner"]["office_evidence"]
        self.assertEqual(finalize_record(self.crawl, self.assessment, self.campaign)["verification_status"], "review")

    def test_local_classification_needs_evidence_of_local_office(self):
        self.assessment["partner"]["market_presence"] = "local"
        self.assertEqual(finalize_record(self.crawl, self.assessment, self.campaign)["verification_status"], "review")
        self.crawl["pages"][0]["text"] += " Based in Frankfurt am Main, Germany."
        self.assessment["partner"]["office_location"] = "フランクフルト、ドイツ"
        self.assessment["partner"]["office_evidence"] = self.evidence("target_market", "Based in Frankfurt am Main, Germany.")
        self.assertEqual(finalize_record(self.crawl, self.assessment, self.campaign)["verification_status"], "accepted")

    def test_exports_category_tabs_and_empty_list(self):
        result = finalize_record(self.crawl, self.assessment, self.campaign)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "leads.xlsx"
            write_sales_workbook([result, result], path, self.campaign)
            book = load_workbook(path)
            sheet = book["業界横断・進出支援"]
            self.assertEqual(sheet.max_row, 2)
            self.assertIn("パリ、フランス", [cell.value for cell in sheet[2]])
            self.assertIn("ドイツ", [cell.value for cell in sheet[2]])
            book.close()
            write_sales_workbook([], path, self.campaign)
            book = load_workbook(path)
            self.assertEqual(book.active.max_row, 1)
            book.close()

    def test_batch_continues_when_two_sites_belong_to_one_partner(self):
        self.campaign.update(research_mode="batch", target_accepted=2, max_candidates=3, batch_size=2)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def save(name, data):
                path = root / name
                path.write_text(json.dumps(data), encoding="utf-8")
                return path

            run = root / "run"
            manage_batches.initialize(save("campaign.json", self.campaign), run)
            candidates = [{"url": self.url}, {"url": "https://example.de/"}]
            manage_batches.add_candidates(run, save("candidates.json", candidates))
            batch = manage_batches.next_batch(run)
            self.assertEqual(manage_batches.next_batch(run)["status"], "resume_open_batch")
            crawls, assessments = [], []
            for candidate in candidates:
                url = candidate["url"]
                crawl = json.loads(json.dumps(self.crawl).replace(self.url, url))
                assessment = json.loads(json.dumps(self.assessment).replace(self.url, url))
                crawls.append(dict(crawl, candidate=candidate))
                assessments.append(dict(assessment, candidate_url=url))
            summary = manage_batches.complete_batch(
                run, batch["batch_id"], save("crawls.json", crawls), save("assessments.json", assessments)
            )
            self.assertEqual(summary["accepted_available"], 1)
            self.assertFalse(summary["target_met"])
            self.assertEqual(manage_batches.next_batch(run)["status"], "needs_candidates")
            with (run / "leads.csv").open(encoding="utf-8-sig", newline="") as file:
                self.assertEqual([row["対応国"] for row in csv.DictReader(file)], ["ドイツ"])
            book = load_workbook(run / "leads.xlsx")
            self.assertEqual(book["業界横断・進出支援"].max_row, 2)
            book.close()
