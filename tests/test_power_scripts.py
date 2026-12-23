"""Regression checks for power_scripts/: python3 tests/test_power_scripts.py (stdlib only)."""

import sys
import tempfile
import types
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent.parent / "power_scripts"))
sys.modules["cups"] = types.ModuleType("cups")  # pycups is only in the image

import printer_idle  # noqa: E402
import printer_power_on  # noqa: E402


class Cups:
    jobs = {}

    def getPrinters(self):
        return {"HP": {}, "MyHP": {}}

    def getJobs(self, which_jobs):
        return self.jobs

    def getJobAttributes(self, jid):
        return self.jobs[jid]


def job(printer, when):
    return {"job-printer-uri": f"ipp://localhost/printers/{printer}", "time-at-completed": when}


class IdleTest(unittest.TestCase):
    def setUp(self):
        printer_idle.cups.Connection = Cups
        Cups.jobs = {}

    def test_another_printer_with_the_same_suffix_does_not_count(self):
        Cups.jobs = {1: job("MyHP", int(datetime.now().timestamp()))}
        self.assertIsNone(printer_idle.PrinterIdle("HP", 60).last_job_time)

    def test_failed_webhook_is_retried_and_does_not_skip_the_next_printer(self):
        sent, status = [], [500]

        def send(url, name, *args):
            sent.append(name)
            return types.SimpleNamespace(status=status[0])

        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(printer_idle, "Path", lambda p: Path(tmp) / Path(p).name), \
                mock.patch.object(printer_idle, "send_webhook", send), \
                mock.patch.dict("os.environ", PRINTER_IDLE_PRINTERS="HP,MyHP", PRINTER_IDLE_WEBHOOK_URL="http://x"):
            printer_idle.main()
            self.assertEqual(sent, ["HP", "MyHP"])
            status[0] = 204  # any 2xx is delivered
            printer_idle.main()  # the undelivered state goes out again
            printer_idle.main()  # delivered and unchanged: nothing to send
            self.assertEqual(sent, ["HP", "MyHP"] * 2)


class PowerOnTest(unittest.TestCase):
    def test_powered_off_printer_is_unavailable_not_a_crash(self):
        with mock.patch("socket.create_connection", side_effect=OSError(113, "No route to host")):
            self.assertFalse(printer_power_on.is_printer_available("printer"))

    def test_webhook_keeps_its_query_string(self):
        with mock.patch("http.client.HTTPConnection") as conn:
            printer_power_on.send_webhook("http://host/hook?token=1", "HP")
        self.assertEqual(conn.return_value.request.call_args.args[1], "/hook?token=1")


if __name__ == "__main__":
    unittest.main()
