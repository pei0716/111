import tempfile
import unittest
from pathlib import Path

from backend.services.training_service import TrainingService


class ManagementTrainingCaseTests(unittest.TestCase):
    def test_update_persists_and_unpublishes_case_from_training_list(self):
        service = TrainingService()
        with tempfile.TemporaryDirectory() as directory:
            service._storage_file = Path(directory) / "managed_training_cases.json"
            original = service.get_managed_case("difficult-airway")
            original["publication_status"] = "draft"
            updated = service.update_managed_case("difficult-airway", original)

            self.assertEqual("draft", updated["publication_status"])
            self.assertNotIn(
                "difficult-airway",
                {case["id"] for case in service.list_cases()},
            )
            reloaded = TrainingService()
            reloaded._storage_file = service._storage_file
            reloaded._cases = reloaded._load_cases()
            self.assertEqual(
                "draft",
                reloaded.get_managed_case("difficult-airway")["publication_status"],
            )

    def test_update_rejects_recommended_option_outside_question(self):
        service = TrainingService()
        case = service.get_managed_case("difficult-airway")
        case["questions"][0]["recommended_option"] = "UNKNOWN"

        with self.assertRaisesRegex(ValueError, "推荐选项"):
            service.update_managed_case("difficult-airway", case)


if __name__ == "__main__":
    unittest.main()
