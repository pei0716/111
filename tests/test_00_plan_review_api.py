import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException


PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from api.files import (
    archive_consent_conversation,
    confirm_consent_conversation,
    confirm_plan_risk_indicator,
    edit_consent_conversation,
    review_anesthesia_plan,
    run_analysis_task,
    task_storage,
)
from models.schemas import (
    AnesthesiaPlanReviewRequest,
    AnalysisStatus,
    ConversationArchiveRequest,
    ConversationConfirmRequest,
    ConversationEditRequest,
    IndicatorConfirmationDecision,
    IndicatorConfirmationRequest,
    ReviewDecision,
)
from services.module_service import (
    module_four_service,
    module_five_service,
    module_one_service,
    module_three_service,
    module_two_service,
)


class AnalysisTaskApiTests(unittest.IsolatedAsyncioTestCase):
    async def test_analysis_task_runs_all_five_modules_and_stores_results(self):
        task_id = "five-module-task"
        assessment = {"patient": "assessment"}
        portrait = {"patient": "risk"}
        plan = {"plan": "recommendation"}
        plan_risk = {"indicators": [{"id": "IND-001"}]}
        conversation = {"workflow": {"status": "draft"}}
        task_storage[task_id] = {"status": AnalysisStatus.PROCESSING}

        try:
            with (
                patch.object(
                    module_one_service,
                    "parse_files",
                    AsyncMock(return_value=assessment),
                ),
                patch.object(
                    module_two_service,
                    "analyze_risk",
                    AsyncMock(return_value=portrait),
                ) as analyze_risk,
                patch.object(
                    module_three_service,
                    "recommend_plan",
                    AsyncMock(return_value=plan),
                ) as recommend_plan,
                patch.object(
                    module_four_service,
                    "analyze_plan_risks",
                    AsyncMock(return_value=plan_risk),
                ) as analyze_plan_risks,
                patch.object(
                    module_five_service,
                    "generate_conversation",
                    AsyncMock(return_value=conversation),
                ) as generate_conversation,
            ):
                await run_analysis_task(task_id, ["patient.pdf"])

            analyze_risk.assert_awaited_once_with(assessment)
            recommend_plan.assert_awaited_once_with(portrait)
            analyze_plan_risks.assert_awaited_once_with(portrait, plan)
            generate_conversation.assert_awaited_once_with(portrait, plan, plan_risk)
            self.assertEqual(AnalysisStatus.COMPLETED, task_storage[task_id]["status"])
            self.assertIs(plan_risk, task_storage[task_id]["plan_risk_analysis"])
            self.assertIs(conversation, task_storage[task_id]["consent_conversation"])
        finally:
            task_storage.pop(task_id, None)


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


class ConversationWorkflowApiTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.task_id = "conversation-workflow-task"
        task_storage[self.task_id] = {
            "status": AnalysisStatus.COMPLETED,
            "consent_conversation": {
                "summary": "原摘要",
                "opening_statement": "原开场",
                "conversation_sections": [],
                "closing_checklist": ["原确认项"],
                "workflow": {
                    "status": "confirmed",
                    "version": 1,
                    "confirmed_by": "原确认医生",
                },
            },
        }

    def tearDown(self):
        task_storage.pop(self.task_id, None)

    async def test_edit_confirm_and_archive_workflow(self):
        edit_request = ConversationEditRequest(
            editor_name=" 王医生 ",
            editor_id=" A2001 ",
            summary="个体化谈话摘要",
            opening_statement="谈话开场",
            conversation_sections=[{
                "key": "patient_specific_risks",
                "label": "患者个体化风险",
                "items": [{
                    "id": "TALK-001",
                    "topic": "高血压风险",
                    "professional_version": "诱导期血流动力学波动风险",
                    "plain_language_version": "麻醉开始时血压可能出现明显波动",
                    "discussion_points": ["确认平时血压"],
                    "source_refs": ["IND-003"],
                }],
            }],
            closing_checklist=["确认患者理解"],
        )

        with patch.object(module_five_service, "save_conversation") as save:
            edited = await edit_consent_conversation(self.task_id, edit_request)
            self.assertEqual("draft", edited.consent_conversation["workflow"]["status"])
            self.assertEqual(2, edited.consent_conversation["workflow"]["version"])
            self.assertIsNone(edited.consent_conversation["workflow"]["confirmed_by"])

            confirmed = await confirm_consent_conversation(
                self.task_id,
                ConversationConfirmRequest(reviewer_name="王医生", comments="已完成核对"),
            )
            self.assertEqual("confirmed", confirmed.consent_conversation["workflow"]["status"])

            archived = await archive_consent_conversation(
                self.task_id,
                ConversationArchiveRequest(archiver_name="王医生"),
            )
            self.assertEqual("archived", archived.consent_conversation["workflow"]["status"])
            self.assertEqual(3, save.call_count)

    async def test_draft_cannot_be_archived(self):
        task_storage[self.task_id]["consent_conversation"]["workflow"]["status"] = "draft"

        with self.assertRaises(HTTPException) as context:
            await archive_consent_conversation(
                self.task_id,
                ConversationArchiveRequest(archiver_name="王医生"),
            )
        self.assertEqual(409, context.exception.status_code)

    async def test_whitespace_talk_content_is_rejected(self):
        request = ConversationEditRequest(
            editor_name="王医生",
            summary="个体化谈话摘要",
            opening_statement="谈话开场",
            conversation_sections=[{
                "key": "patient_specific_risks",
                "label": "患者个体化风险",
                "items": [{
                    "id": "TALK-001",
                    "topic": "高血压风险",
                    "professional_version": "诱导期血流动力学波动风险",
                    "plain_language_version": "   ",
                    "discussion_points": ["确认平时血压"],
                    "source_refs": ["IND-003"],
                }],
            }],
            closing_checklist=["确认患者理解"],
        )

        with self.assertRaises(HTTPException) as context:
            await edit_consent_conversation(self.task_id, request)
        self.assertEqual(400, context.exception.status_code)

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

    async def test_indicator_confirmation_updates_closed_loop_statistics(self):
        task_id = "indicator-test-task"
        task_storage[task_id] = {
            "status": AnalysisStatus.COMPLETED,
            "plan_risk_analysis": {
                "indicators": [{
                    "id": "IND-001",
                    "doctor_confirmation": {"status": "pending"},
                }],
                "statistics": {
                    "total": 1,
                    "high_priority": 1,
                    "pending": 1,
                    "confirmed": 0,
                    "adjustment_required": 0,
                    "not_applicable": 0,
                },
            },
        }
        request = IndicatorConfirmationRequest(
            reviewer_name="李医生",
            decision=IndicatorConfirmationDecision.ADJUSTMENT_REQUIRED,
            comments="调整监测方案",
        )

        try:
            with patch.object(module_four_service, "save_analysis") as save_analysis:
                response = await confirm_plan_risk_indicator(task_id, "IND-001", request)

            analysis = response.plan_risk_analysis
            confirmation = analysis["indicators"][0]["doctor_confirmation"]
            self.assertEqual("adjustment_required", confirmation["status"])
            self.assertEqual("李医生", confirmation["reviewer_name"])
            self.assertEqual(0, analysis["statistics"]["pending"])
            self.assertEqual(1, analysis["statistics"]["adjustment_required"])
            save_analysis.assert_called_once_with(analysis)
        finally:
            task_storage.pop(task_id, None)


if __name__ == "__main__":
    unittest.main()
