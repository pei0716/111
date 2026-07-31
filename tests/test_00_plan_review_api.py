import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException


PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from api.files import review_anesthesia_plan, task_storage
from models.schemas import AnesthesiaPlanReviewRequest, AnalysisStatus, ReviewDecision
from services.module_service import module_three_service


class PlanReviewApiTests(unittest.IsolatedAsyncioTestCase):
    async def test_doctor_review_updates_plan_and_persists_it(self):
        task_id = "review-test-task"
        task_storage[task_id] = {
            "status": AnalysisStatus.COMPLETED,
            "anesthesia_plan": {"review": {"status": "pending"}},
        }
        request = AnesthesiaPlanReviewRequest(
            reviewer_name=" 张医生 ",
            reviewer_id=" A1001 ",
            decision=ReviewDecision.APPROVED,
            comments=" 同意该辅助推荐 ",
        )

        try:
            with patch.object(module_three_service, "save_plan") as save_plan:
                response = await review_anesthesia_plan(task_id, request)

            review = response.anesthesia_plan["review"]
            self.assertEqual("approved", review["status"])
            self.assertEqual("张医生", review["reviewer_name"])
            self.assertEqual("A1001", review["reviewer_id"])
            self.assertEqual("同意该辅助推荐", review["comments"])
            self.assertIsNotNone(review["reviewed_at"])
            save_plan.assert_called_once_with(response.anesthesia_plan)
        finally:
            task_storage.pop(task_id, None)

    async def test_revision_requires_comments(self):
        task_id = "revision-test-task"
        task_storage[task_id] = {
            "status": AnalysisStatus.COMPLETED,
            "anesthesia_plan": {"review": {"status": "pending"}},
        }
        request = AnesthesiaPlanReviewRequest(
            reviewer_name="张医生",
            decision=ReviewDecision.REVISION_REQUIRED,
        )

        try:
            with self.assertRaises(HTTPException) as context:
                await review_anesthesia_plan(task_id, request)
            self.assertEqual(400, context.exception.status_code)
        finally:
            task_storage.pop(task_id, None)


if __name__ == "__main__":
    unittest.main()
