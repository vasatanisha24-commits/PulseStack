import subprocess
import threading
from unittest import TestCase
from unittest.mock import Mock
from launcher import wait_ready,supervise,terminate


class LauncherTests(TestCase):
    def test_backend_readiness(self):
        process=Mock();process.poll.return_value=None
        check=Mock(side_effect=[False,True])
        self.assertTrue(wait_ready(process,check=check,timeout=10,pause=lambda _:None))
        self.assertEqual(check.call_count,2)

    def test_early_exit_and_deadline(self):
        process=Mock();process.poll.return_value=1
        self.assertFalse(wait_ready(process,check=lambda:True))
        process.poll.return_value=None
        clock=Mock(side_effect=[0,0,2])
        self.assertFalse(wait_ready(process,check=lambda:False,timeout=1,clock=clock,pause=lambda _:None))

    def test_shutdown_and_child_exit(self):
        a,b=Mock(),Mock();a.poll.return_value=None;b.poll.return_value=1
        self.assertEqual(supervise([a,b],threading.Event()),1)
        stopped=threading.Event();stopped.set()
        self.assertEqual(supervise([a],stopped),0)
        a.wait.side_effect=[subprocess.TimeoutExpired('app',0),0]
        terminate([a,b],timeout=0)
        a.terminate.assert_called_once();a.kill.assert_called_once();b.terminate.assert_not_called()
