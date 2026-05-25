"""
Report Worker - QThread-based worker for running bot instances in background threads.
Each worker manages its own Playwright browser instance and processes URLs.
"""

import traceback

from PyQt6.QtCore import QThread, pyqtSignal

from core.bot import PhishingReporter
from core.proxy_manager import ProxyManager
from core.message_manager import MessageManager


class ReportWorker(QThread):
    """
    Background worker thread that reports phishing URLs.

    Each worker:
    - Runs in its own QThread
    - Creates its own Playwright browser instance
    - Processes URLs from the shared list in round-robin fashion
    - Emits signals for GUI updates

    Signals:
        log_message(str, str): Log message with level (message, level)
        report_success(str): Emitted when a URL is successfully reported
        report_fail(str, str): Emitted when a report fails (url, error_message)
        progress(int): Emitted with current progress count
        worker_finished(int): Emitted when worker stops (worker_id)
        worker_error(int, str): Emitted on fatal error (worker_id, error_message)
    """

    log_message = pyqtSignal(str, str)       # message, level
    report_success = pyqtSignal(str)          # url
    report_fail = pyqtSignal(str, str)        # url, error
    progress = pyqtSignal(int)                # count
    worker_finished = pyqtSignal(int)         # worker_id
    worker_error = pyqtSignal(int, str)       # worker_id, error

    def __init__(
        self,
        worker_id: int,
        urls: list[str],
        proxy_string: str,
        anticaptcha_key: str,
        headless: bool,
        message_manager: MessageManager,
        target_count: int = 0,
        custom_message: str = "",
        report_type: str = "Bu sayfa g\u00fcvenli de\u011fil",
        threat_type: str = "Sosyal M\u00fchendislik",
        threat_category: str = "Di\u011fer Kimlik Av\u0131",
        parent=None
    ):
        """
        Initialize the worker.

        Args:
            worker_id: Unique identifier for this worker.
            urls: List of phishing URLs to report.
            proxy_string: Proxy in ip:port:username:password format.
            anticaptcha_key: Anti-Captcha API key.
            headless: Whether to run browser headless.
            message_manager: MessageManager for random report messages.
            target_count: Target number of reports (0 = unlimited).
        """
        super().__init__(parent)
        self.worker_id = worker_id
        self.urls = urls
        self.proxy_string = proxy_string
        self.anticaptcha_key = anticaptcha_key
        self.headless = headless
        self.message_manager = message_manager
        self.target_count = target_count
        self.custom_message = custom_message
        self.report_type = report_type
        self.threat_type = threat_type
        self.threat_category = threat_category

        self._stop_requested = False
        self._reporter: PhishingReporter | None = None
        self._local_count = 0

    def _log(self, message: str, level: str = "INFO"):
        """Emit a log message signal."""
        prefix = f"[T{self.worker_id}]"
        self.log_message.emit(f"{prefix} {message}", level)

    def run(self):
        """Main worker loop - runs in a separate thread."""
        try:
            self._run_internal()
        except Exception as e:
            error_msg = f"Fatal error: {str(e)}\n{traceback.format_exc()}"
            self._log(error_msg, "ERROR")
            self.worker_error.emit(self.worker_id, str(e))
        finally:
            self._cleanup()
            self.worker_finished.emit(self.worker_id)

    def _run_internal(self):
        """Internal run logic with browser setup and report loop."""
        # Setup proxy
        proxy_manager = None
        if self.proxy_string:
            proxy_manager = ProxyManager(self.proxy_string)
            is_valid, msg = proxy_manager.validate()
            if not is_valid:
                self._log(f"Proxy error: {msg}", "ERROR")
                return

        # Create reporter with log callback
        self._reporter = PhishingReporter(
            proxy_manager=proxy_manager,
            headless=self.headless,
            anticaptcha_key=self.anticaptcha_key,
            log_callback=lambda msg: self._log(msg),
        )

        # Start browser
        try:
            self._reporter.start_browser()
        except Exception as e:
            self._log(f"Failed to start browser: {e}", "ERROR")
            return

        self._log("Worker started, beginning report cycle...", "INFO")

        # Round-robin through URLs
        url_index = 0

        while not self._stop_requested:
            # Check if we've reached the target
            if self.target_count > 0 and self._local_count >= self.target_count:
                self._log(
                    f"Target count ({self.target_count}) reached. Stopping.",
                    "SUCCESS"
                )
                break

            # Get next URL (round-robin)
            url = self.urls[url_index % len(self.urls)]
            url_index += 1

            # Get message (custom or random)
            if self.custom_message:
                message = self.custom_message
            else:
                message = self.message_manager.get_random_message()

            # Attempt to report
            try:
                self._log(f"Reporting: {url}", "INFO")
                success = self._reporter.report(
                    url, message,
                    report_type=self.report_type,
                    threat_type=self.threat_type,
                    threat_category=self.threat_category,
                )

                if success:
                    self._local_count += 1
                    self.report_success.emit(url)
                    self.progress.emit(self._local_count)
                    self._log(f"[OK] Success ({self._local_count})", "SUCCESS")
                else:
                    self.report_fail.emit(url, "Submission not confirmed")
                    self._log(f"[!] Report not confirmed for: {url}", "WARNING")

            except Exception as e:
                error_msg = str(e)
                self.report_fail.emit(url, error_msg)
                self._log(f"[X] Error: {error_msg}", "ERROR")

                # If it's a critical browser error, try to restart
                if "browser" in error_msg.lower() or "target" in error_msg.lower():
                    self._log("Attempting to restart browser...", "WARNING")
                    try:
                        self._reporter.close()
                        self._reporter.start_browser()
                        self._log("Browser restarted successfully", "INFO")
                    except Exception as restart_error:
                        self._log(
                            f"Failed to restart browser: {restart_error}", "ERROR"
                        )
                        break

        self._log("Worker stopped", "INFO")

    def _cleanup(self):
        """Clean up browser resources."""
        if self._reporter:
            try:
                self._reporter.close()
            except Exception:
                pass
            self._reporter = None

    def stop(self):
        """Request the worker to stop gracefully."""
        self._stop_requested = True
        self._log("Stop requested...", "WARNING")

    def get_local_count(self) -> int:
        """Get the number of successful reports from this worker."""
        return self._local_count
