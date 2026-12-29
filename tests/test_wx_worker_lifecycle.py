from __future__ import annotations

import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
FRAME = ROOT / "rbl-ide" / "wx-ui" / "src" / "main_frame.cpp"
WORKER = ROOT / "rbl-ide" / "worker" / "rbl-studio-worker.rs"


class WxWorkerLifecycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.frame = FRAME.read_text(encoding="utf-8")
        cls.worker = WORKER.read_text(encoding="utf-8")

    def test_destructor_drains_worker_pipes_before_hard_kill_fallback(self) -> None:
        start = self.frame.index("MainFrame::~MainFrame()")
        end = self.frame.index("void MainFrame::OpenStartupFile", start)
        destructor = self.frame[start:end]
        shutdown = destructor.index('SendWorkerRequest("{\\"command\\":\\"shutdown\\"}")')
        drain = destructor.index("PollWorker();", shutdown)
        hard_kill = destructor.index("wxProcess::Kill(worker_pid_, wxSIGKILL, wxKILL_CHILDREN)")
        stop_timer = destructor.index("worker_timer_.Stop()", hard_kill)
        self.assertLess(shutdown, drain)
        self.assertLess(drain, hard_kill)
        self.assertLess(hard_kill, stop_timer)
        self.assertIn("std::chrono::seconds(5)", destructor)

    def test_restart_has_bounded_hard_kill_fallback_while_polling(self) -> None:
        restart = self.frame.index("void MainFrame::RestartWorker()")
        restart_end = self.frame.index("bool MainFrame::SendWorkerLine", restart)
        self.assertIn("worker_shutdown_deadline_", self.frame[restart:restart_end])
        poll = self.frame.index("void MainFrame::PollWorker()")
        poll_end = self.frame.index("void MainFrame::HandleWorkerEvent", poll)
        poll_body = self.frame[poll:poll_end]
        self.assertIn("restart_worker_pending_ && !worker_shutdown_kill_sent_", poll_body)
        self.assertIn("wxProcess::Kill(worker_pid_, wxSIGKILL, wxKILL_CHILDREN)", poll_body)

    def test_startup_ready_handshake_has_a_bounded_deadline(self) -> None:
        start = self.frame.index("void MainFrame::StartWorker()")
        start_end = self.frame.index("void MainFrame::RestartWorker()", start)
        start_body = self.frame[start:start_end]
        self.assertIn("std::chrono::seconds(15)", start_body)
        self.assertIn("worker_startup_deadline_ = std::chrono::steady_clock::now()", start_body)
        self.assertLess(start_body.index("worker_timer_.Start(25)"), start_body.index("worker_startup_deadline_ = std::chrono::steady_clock::now()"))

        poll = self.frame.index("void MainFrame::PollWorker()")
        poll_end = self.frame.index("void MainFrame::HandleWorkerEvent", poll)
        poll_body = self.frame[poll:poll_end]
        self.assertIn("std::chrono::steady_clock::now() >= worker_startup_deadline_", poll_body)
        self.assertIn("no ready handshake received within 15 seconds", poll_body)
        self.assertIn("wxProcess::Kill(worker_pid_, wxSIGKILL, wxKILL_CHILDREN)", poll_body)

    def test_poll_timer_start_failure_terminates_worker_before_initialize(self) -> None:
        start = self.frame.index("void MainFrame::StartWorker()")
        start_end = self.frame.index("void MainFrame::RestartWorker()", start)
        start_body = self.frame[start:start_end]
        timer_failure = start_body.index("if (!timer_started)")
        failure_end = start_body.index("worker_startup_deadline_ = std::chrono::steady_clock::now()", timer_failure)
        failure_body = start_body[timer_failure:failure_end]
        self.assertIn("wxProcess::Kill(worker_pid_, wxSIGKILL, wxKILL_CHILDREN)", failure_body)
        self.assertIn("worker_timer_.Stop()", failure_body)
        self.assertIn("return;", failure_body)
        self.assertNotIn('SendWorkerRequest("{\\"command\\":\\"initialize', failure_body)

    def test_startup_deadline_is_cleared_on_ready_exit_restart_and_destruction(self) -> None:
        destructor = self.frame[self.frame.index("MainFrame::~MainFrame()"):self.frame.index("void MainFrame::OpenStartupFile")]
        restart = self.frame[self.frame.index("void MainFrame::RestartWorker()"):self.frame.index("bool MainFrame::SendWorkerLine")]
        ready = self.frame[self.frame.index('if (event == "ready")'):self.frame.index('} else if (event == "output")')]
        exit_handler = self.frame[self.frame.index("void MainFrame::OnWorkerExit"):self.frame.index("void MainFrame::OnFrameClose")]
        self.assertIn("worker_startup_deadline_ = {}", destructor)
        self.assertIn("worker_startup_deadline_ = {}", restart)
        self.assertIn("worker_startup_deadline_ = {}", ready)
        self.assertIn("worker_startup_deadline_ = {}", exit_handler)

    def test_protocol_requests_pause_before_control_reserve_is_consumed(self) -> None:
        self.assertIn("fn ready_request_receiver(", self.worker)
        self.assertIn("output_queue_has_control_reserve(pending_output_len)", self.worker)
        self.assertIn("ready_request_receiver(&request_rx, pending_output.len())", self.worker)
        self.assertIn("recv(request_rx_ready)", self.worker)

    def test_bounded_backpressure_discards_only_output_payloads(self) -> None:
        self.assertIn("fn is_output_event(value: &Value) -> bool", self.worker)
        self.assertIn("let mut output_backpressure_degraded = false;", self.worker)
        self.assertIn("fn record_dropped_output(", self.worker)
        self.assertIn("fn output_truncated_event(", self.worker)
        self.assertIn("dropped_output_frames", self.worker)
        self.assertIn("dropped_output_bytes", self.worker)
        self.assertIn("reset_output_backpressure_if_drained", self.worker)
        self.assertIn('"event": "bye"', self.worker)
        self.assertIn("if !output_broken", self.worker)

    def test_gui_reports_worker_output_truncation(self) -> None:
        handler_start = self.frame.index("void MainFrame::HandleWorkerEvent")
        handler = self.frame[handler_start:self.frame.index("void MainFrame::SendStdin", handler_start)]
        self.assertIn('event == "output_truncated"', handler)
        self.assertIn('JsonNumberField(line, "dropped_frames")', handler)
        self.assertIn('JsonNumberField(line, "dropped_bytes")', handler)
        self.assertIn("output was truncated under UI backpressure", handler)
        self.assertIn("active_output_truncated_ = true;", handler)
        self.assertIn('output_was_truncated ? "Output truncated"', handler)

    def test_vbs_launcher_hides_only_the_script_host_not_the_ide(self) -> None:
        launcher = (ROOT / "RBLStudio.vbs").read_text(encoding="utf-8")
        self.assertIn("shell.Run args, 1, False", launcher)
        self.assertNotIn("shell.Run args, 0, False", launcher)
        self.assertIn("QuoteWindowsArgument(WScript.Arguments(i))", launcher)

    def test_gui_worker_poll_has_per_turn_byte_and_frame_budgets(self) -> None:
        poll = self.frame.index("void MainFrame::PollWorker()")
        poll_end = self.frame.index("void MainFrame::HandleWorkerEvent", poll)
        body = self.frame[poll:poll_end]
        self.assertIn("max_worker_poll_bytes", body)
        self.assertIn("max_worker_poll_frames", body)
        self.assertIn("worker_poll_bytes < max_worker_poll_bytes", body)
        self.assertIn("parsed_worker_frames < max_worker_poll_frames", body)
        self.assertNotIn("while (stream->CanRead())", body)
        parse_loop = body.index("std::size_t parsed_worker_frames = 0;")
        post_parse_guard = body.index("if (worker_buffer_.size() > max_worker_frame &&", parse_loop)
        guard_end = body.index("flush_output_batch();", post_parse_guard)
        self.assertIn("worker_buffer_.find('\\n') == std::string::npos", body[post_parse_guard:guard_end])

    def test_worker_owns_temporary_snapshot_lifecycle(self) -> None:
        self.assertNotIn("snapshot_file", self.worker)
        self.assertNotIn("remove_file(&path)", self.worker)
        self.assertIn("snapshot: request.snapshot", self.worker)
        self.assertIn("ProcessEvent::SnapshotCreated", (ROOT / "rbl-ide" / "worker" / "process.rs").read_text(encoding="utf-8"))
        self.assertIn("JsonEscape(FromUtf8(source_snapshot))", self.frame)

    def test_gui_frame_limit_includes_ndjson_delimiter_and_stdin(self) -> None:
        self.assertIn('#include "worker_frame_limits.hpp"', self.frame)
        self.assertIn("MaxFrameBytes = 36U * 1024U * 1024U", (ROOT / "rbl-ide" / "wx-ui" / "include" / "worker_frame_limits.hpp").read_text(encoding="utf-8"))
        send_start = self.frame.index("bool MainFrame::SendWorkerLine(")
        send_end = self.frame.index("bool MainFrame::SendWorkerRequest(", send_start)
        self.assertIn('ToUtf8(line + "\\n")', self.frame[send_start:send_end])
        self.assertIn("FrameFits(bytes.size())", self.frame[send_start:send_end])
        task_start = self.frame.index("void MainFrame::StartTask(")
        task_end = self.frame.index("void MainFrame::PollWorker(", task_start)
        self.assertIn("JsonPayloadFitsFrame(request.ToUTF8().length())", self.frame[task_start:task_end])
        stdin_start = self.frame.index("void MainFrame::SendStdinLine(")
        stdin_end = self.frame.index("void MainFrame::SendStdinEof()", stdin_start)
        self.assertIn("JsonPayloadFitsFrame(request.ToUTF8().length())", self.frame[stdin_start:stdin_end])

    def test_gui_stdin_limit_matches_worker_and_retains_oversized_input(self) -> None:
        self.assertIn("MaxStdinLineBytes = 16U * 1024U", (ROOT / "rbl-ide" / "wx-ui" / "include" / "worker_frame_limits.hpp").read_text(encoding="utf-8"))
        stdin_start = self.frame.index("void MainFrame::SendStdinLine(")
        stdin_end = self.frame.index("void MainFrame::SendStdinEof()", stdin_start)
        body = self.frame[stdin_start:stdin_end]
        guard = body.index("StdinLineFits(line.ToUTF8().length())")
        request = body.index("const auto request =")
        self.assertLess(guard, request)
        self.assertIn("; retype it", body[guard:request])
        self.assertIn("line.len() > 16 * 1024", self.worker)
        self.assertIn("MAX_FRAME_BYTES: u64 = 36 * 1024 * 1024", self.worker)
        self.assertIn("frame_exceeds_limit(frame.len())", self.worker)

    def test_task_events_require_matching_request_id(self) -> None:
        poll = self.frame.index("void MainFrame::PollWorker()")
        poll_body = self.frame[poll:self.frame.index("void MainFrame::HandleWorkerEvent", poll)]
        self.assertIn('JsonNumberField(event_line, "request_id")', poll_body)
        self.assertLess(
            poll_body.index('JsonNumberField(event_line, "request_id")'),
            poll_body.index("output_batch +="),
        )
        handler_start = self.frame.index("void MainFrame::HandleWorkerEvent")
        handler = self.frame[handler_start:self.frame.index("void MainFrame::SendStdin", handler_start)]
        self.assertIn('event == "stdin_eof_accepted"', handler)
        self.assertIn("!active_task_event", handler)
        self.assertLess(handler.index("!active_task_event"), handler.index("active_snapshot_path_ ="))
        guard = handler[handler.index("!active_task_event") - 400:handler.index("!active_task_event")]
        for guarded in ('"output"', '"output_truncated"', '"snapshot_created"', '"started"', '"stdin_accepted"', '"stdin_eof_accepted"', '"finished"'):
            self.assertIn(guarded, guard)
        after_guard = handler[handler.index("!active_task_event"):]
        self.assertIn("return;", after_guard[:after_guard.index('event == "output"')])

    def test_reopen_pops_closed_entry_only_after_successful_open(self) -> None:
        self.assertIn("bool MainFrame::OpenDocumentPath(", self.frame)
        start = self.frame.index("void MainFrame::OnReopenClosedTab(")
        body = self.frame[start:self.frame.index("void MainFrame::OnFindInFiles(", start)]
        self.assertIn("if (OpenDocumentPath(", body)
        open_call = body.index("if (OpenDocumentPath(")
        self.assertLess(open_call, body.index("recently_closed_.pop_back()", open_call))
        self.assertEqual(body.count("recently_closed_.pop_back()"), 2)
        self.assertIn("kept in the reopen list", body)
        self.assertLess(open_call, body.index("kept in the reopen list"))

    def test_open_checks_already_open_before_reading_disk(self) -> None:
        start = self.frame.index("bool MainFrame::OpenDocumentPath(")
        body = self.frame[start:self.frame.index("bool MainFrame::SaveDocument(", start)]
        self.assertLess(
            body.index("for (const auto& [page, document] : documents_)"),
            body.index("ReadFileNoFollow("),
        )
        dedup = body[body.index("for (const auto& [page, document] : documents_)"):body.index("ReadFileNoFollow(")]
        self.assertIn("QueryFileIdentityNoFollow(path, current_identity", dedup)
        self.assertIn("QueryFileIdentity(path, current_identity", dedup)

    def test_autocheck_rearms_while_task_running(self) -> None:
        start = self.frame.index("void MainFrame::OnAutoCheckTimer(")
        body = self.frame[start:self.frame.index("void MainFrame::UpdateFolding(", start)]
        self.assertIn("task_running_", body)
        self.assertLess(body.index("task_running_"), body.index("auto_check_timer_.StartOnce(editor_auto_check_delay_ms_)"))
        self.assertLess(body.index("auto_check_timer_.StartOnce(editor_auto_check_delay_ms_)"), body.index("auto_check_editor_ = nullptr"))

    def test_problems_cleared_for_non_compiler_tasks_too(self) -> None:
        start = self.frame.index("void MainFrame::StartTask(")
        body = self.frame[start:self.frame.index("void MainFrame::PollWorker(", start)]
        self.assertGreaterEqual(body.count("problems_->DeleteAllItems();"), 3)
        before_editor_lookup = body[:body.index("auto* editor = CurrentEditor()")]
        self.assertGreaterEqual(before_editor_lookup.count("problems_->DeleteAllItems();"), 2)

    def test_worker_stderr_drain_has_per_turn_budget(self) -> None:
        poll = self.frame.index("void MainFrame::PollWorker()")
        poll_body = self.frame[poll:self.frame.index("void MainFrame::HandleWorkerEvent", poll)]
        self.assertIn("while (error_stream->CanRead() &&", poll_body)
        self.assertIn("error_bytes_read < max_worker_poll_bytes", poll_body)
        self.assertIn("error_bytes_read += count", poll_body)

    def test_legacy_settings_migration_caps_file_size(self) -> None:
        self.assertIn("!legacy_size_error && legacy_size <= 1024U * 1024U", self.frame)
        self.assertLess(
            self.frame.index("legacy_size <= 1024U * 1024U"),
            self.frame.index("std::istreambuf_iterator<char>(legacy_file)"),
        )

    def test_status_bar_custom_pane_mirrors_native(self) -> None:
        self.assertIn("void MainFrame::SetStatusText(const wxString& text, int number)", self.frame)
        self.assertIn("DrawStatusPanel", self.frame)
        self.assertIn("status_texts_", self.frame)
        self.assertIn('Name("status-pane")', self.frame)
        self.assertIn("status->Hide()", self.frame)

    def test_windows_directory_chain_uses_synchronous_relative_opens(self) -> None:
        self.assertIn('#include "windows_path_parts.hpp"', self.frame)
        start = self.frame.index("bool LockWindowsDirectoryChain(")
        end = self.frame.index("std::filesystem::path UniqueWindowsSiblingPath", start)
        body = self.frame[start:end]
        self.assertIn("split_absolute_directory_path(directory.native(), path_parts)", body)
        self.assertNotIn("directory.root_path()", body)
        self.assertNotIn("directory.relative_path()", body)
        self.assertIn("CreateFileW(path_parts.root.c_str()", body)
        self.assertIn("attributes.RootDirectory = guard.handles.back()", body)
        self.assertIn("FILE_OPEN_REPARSE_POINT | FILE_SYNCHRONOUS_IO_NONALERT", body)
        self.assertIn("FILE_SHARE_READ | FILE_SHARE_WRITE", body)


if __name__ == "__main__":
    unittest.main()
