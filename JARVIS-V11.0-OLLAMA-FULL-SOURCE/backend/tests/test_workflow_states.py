import unittest

from app.services.workflow import approval_transition_allowed, task_state_is_terminal, retry_allowed, progress_counts, project_transition_allowed


class ApprovalTransitionTests(unittest.TestCase):
    def test_pending_can_be_approved_or_rejected(self):
        self.assertTrue(approval_transition_allowed("pending", "approved"))
        self.assertTrue(approval_transition_allowed("pending", "rejected"))

    def test_decisions_cannot_be_reversed_or_replayed(self):
        for state in ("approved", "rejected", "executing", "executed", "failed", "cancelled"):
            with self.subTest(state=state):
                self.assertFalse(approval_transition_allowed(state, "approved"))
                self.assertFalse(approval_transition_allowed(state, "rejected"))

    def test_execution_is_one_way(self):
        self.assertTrue(approval_transition_allowed("approved", "executing"))
        self.assertTrue(approval_transition_allowed("executing", "executed"))
        self.assertTrue(approval_transition_allowed("executing", "failed"))
        self.assertFalse(approval_transition_allowed("executed", "executing"))
        self.assertFalse(approval_transition_allowed("failed", "executing"))

    def test_terminal_task_states(self):
        self.assertTrue(task_state_is_terminal("done"))
        self.assertTrue(task_state_is_terminal("cancelled"))
        self.assertFalse(task_state_is_terminal("blocked"))
        self.assertFalse(task_state_is_terminal("awaiting_verification"))

    def test_repair_attempts_are_bounded(self):
        self.assertTrue(retry_allowed(0))
        self.assertTrue(retry_allowed(2))
        self.assertFalse(retry_allowed(3))
        self.assertFalse(retry_allowed(-1))
        self.assertFalse(retry_allowed(0, 0))

    def test_project_pause_resume_cancel_transitions(self):
        self.assertTrue(project_transition_allowed("working", "paused"))
        self.assertTrue(project_transition_allowed("paused", "waiting"))
        self.assertTrue(project_transition_allowed("waiting", "cancelled"))
        self.assertFalse(project_transition_allowed("completed", "working"))
        self.assertFalse(project_transition_allowed("cancelled", "waiting"))
        self.assertFalse(project_transition_allowed("blocked", "working"))

    def test_progress_counts_do_not_hide_waiting_or_blocked_tasks(self):
        class T:
            def __init__(self, status): self.status = status
        counts = progress_counts([T("todo"), T("in_progress"), T("awaiting_verification"), T("blocked"), T("done")])
        self.assertEqual(counts["total"], 5)
        self.assertEqual(counts["done"], 1)
        self.assertEqual(counts["blocked"], 1)
        self.assertEqual(counts["awaiting_verification"], 1)


if __name__ == "__main__":
    unittest.main()
