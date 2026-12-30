"""Exercise both ends of the development transaction; never launch pkexec or use /boot."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import asdict
import os
from pathlib import Path
import socket
import subprocess
import unittest
from unittest.mock import Mock, patch
import xml.etree.ElementTree as ET

from hfl import fedora, repair
from hfl.tests import test_fedora
from hfl.tests.test_entries import BLOB, K, MID, NEXT
from hfl.tests.test_initramfs import TOOLS


ROOT = Path(__file__).resolve().parents[2]


@contextmanager
def session():
    local, remote = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
    with ThreadPoolExecutor(max_workers=1) as pool, remote, local:
        local.settimeout(4)
        task = pool.submit(repair.serve, remote)
        yield local
        task.result(timeout=4)


class PackageTest(unittest.TestCase):
    def test_uninstalled_source_never_asks_for_privileges(self):
        with patch.object(subprocess, 'Popen') as launch:
            self.assertFalse(repair.available())
            self.assertEqual(repair.request('install', K, K, Mock()), 'unavailable')
            launch.assert_not_called()
        self.assertEqual(repair.main(0), 2)

    def test_peer_must_be_the_authenticated_uid_on_a_private_message_socket(self):
        for kind in (socket.SOCK_STREAM, socket.SOCK_SEQPACKET):
            left, right = socket.socketpair(socket.AF_UNIX, kind)
            with left, right:
                self.assertEqual(repair._caller_matches(left, os.getuid()), kind == socket.SOCK_SEQPACKET)
                self.assertFalse(repair._caller_matches(left, os.getuid() + 1))

    def test_fresh_admin_consent_only_fixed_writer(self):
        path = ROOT / 'hfl/packaging' / repair.POLICY.name
        action, = ET.parse(path).getroot().findall('action')
        self.assertEqual(action.attrib['id'] + '.policy', path.name)
        self.assertEqual({node.tag: node.text for node in action.find('defaults')},
                         {'allow_active': 'auth_admin', 'allow_inactive': 'no', 'allow_any': 'no'})
        annotation, = action.findall('annotate')
        self.assertEqual(annotation.attrib, {'key': 'org.freedesktop.policykit.exec.path'})
        self.assertEqual(annotation.text, str(repair.HELPER))

    def test_invalid_request_has_no_path_or_approval_channel(self):
        data = dict(protocol=repair.PROTOCOL, action='install', running=K, target=K)
        with patch.object(repair.os, 'uname', return_value=Mock(release=K)), patch.object(fedora, 'apply_entry') as apply:
            for change in [dict(action='uninstall'), dict(target=NEXT), dict(action='remove'),
                           dict(action='update', target='../private'), dict(running=NEXT),
                           dict(accept=True), dict(path='private'), dict(protocol='old')]:
                with self.subTest(change=change), session() as local:
                    repair._send(local, **(data | change))
                    self.assertEqual(repair._receive(local), {'status': 'blocked'})
            for raw in [b'X' * (repair.MAX_PACKET + 1), b'{"action":"x","action":"install"}', b'\xff']:
                with session() as local:
                    local.send(raw)
                    self.assertEqual(repair._receive(local), {'status': 'blocked'})
            apply.assert_not_called()

    def test_cancelled_or_denied_authentication_cannot_be_a_success(self):
        for code, result in [(126, 'cancelled'), (127, 'denied'), (1, 'failed')]:
            with (patch.object(repair, 'available', return_value=True), patch.object(subprocess, 'Popen') as proc):
                proc.return_value.__enter__.return_value.wait.return_value = code
                self.assertEqual(repair.request('install', K, K, Mock()), result)
                self.assertEqual(proc.call_args.args[0], ['/usr/bin/pkexec', '--disable-internal-agent',
                                                          '/usr/libexec/hfl-repair'])


@unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora archive tools')
class RepairTest(unittest.TestCase):
    def setUp(self):
        self.host = test_fedora.FedoraTest()
        self.addCleanup(self.host.doCleanups)
        self.host.setUp()
        self.before = self.host.fresh()
        self.confirm = Mock(return_value=True)

    def execute(self, action='install', target=K):
        with session() as local:
            return repair.converse(local, action, K, target, self.confirm)

    def test_install_noop_update_remove_all_restores_exact_input(self):
        host = self.host
        self.assertEqual(self.execute(), 'applied')
        self.assertEqual(host.image.read_bytes(), BLOB)
        self.assertIn(b'[HFL 0.6.0]', host.conf.read_bytes())
        self.assertIn(b'iommu=pt', host.cmdline.read_bytes())
        self.assertEqual(self.execute(), 'unchanged')
        host.select(NEXT)
        self.assertEqual(self.execute('update', NEXT), 'applied')
        host.select(K)
        self.assertEqual(self.execute('remove', NEXT), 'applied')
        self.assertTrue(host.image.is_file())
        self.assertEqual(self.execute('uninstall-all'), 'applied')
        self.assertEqual(host.snapshot(), self.before)
        self.assertEqual([call.args[0] for call in self.confirm.call_args_list],
                         ['install', 'add-iommu-pt', 'update', 'remove', 'uninstall-all', 'revert-iommu-pt'])

    def test_final_consent_does_not_override_new_conflicts_or_report_success(self):
        def consent(step, scope):
            if step == 'add-iommu-pt':
                self.host.hook.write_bytes(b'0.5.0')
            return True

        self.confirm.side_effect = consent
        self.assertEqual(self.execute(), 'failed')
        self.assertNotIn(self.host.image, self.host.snapshot())
        self.assertEqual(self.host.snapshot(), self.before | {self.host.hook: b'0.5.0'})

    def test_cancel_or_disconnected_client_never_writes(self):
        for answer in (False, None, 1, 'yes'):
            self.confirm.side_effect = [True, answer]
            self.assertEqual(self.execute(), 'cancelled')
            self.assertEqual(self.host.snapshot(), self.before)
        with session() as local:
            repair._send(local, protocol=repair.PROTOCOL, action='install', running=K, target=K)
            self.assertEqual(repair._receive(local)['step'], 'install')
            local.shutdown(socket.SHUT_WR)
            self.assertEqual(repair._receive(local), {'status': 'blocked'})
        self.assertEqual(self.host.snapshot(), self.before)

    def test_no_replay_of_first_consent_or_unexpected_fields(self):
        for extra in (False, True):
            with session() as local:
                repair._send(local, protocol=repair.PROTOCOL, action='install', running=K, target=K)
                first = repair._receive(local)
                self.assertNotIn(MID, str(first))
                self.assertNotIn('root=', str(first))
                self.assertNotIn(str(self.host.boot), str(first))
                repair._send(local, nonce=first['nonce'], accept=True)
                second = repair._receive(local)
                self.assertNotEqual(second['nonce'], first['nonce'])
                self.assertEqual(second['scope'], first['scope'])
                if extra:
                    repair._send(local, nonce=second['nonce'], accept=True, path='forbidden')
                else:
                    repair._send(local, nonce=first['nonce'], accept=True)
                self.assertEqual(repair._receive(local), {'status': 'cancelled'})
            self.assertEqual(self.host.snapshot(), self.before)

    def test_legacy_hook_is_a_hard_stop_before_any_prompt(self):
        self.host.hook.write_bytes(b'0.5.0')
        self.assertEqual(self.execute(), 'selection')
        self.confirm.assert_not_called()
        self.host.run.assert_not_called()
        self.assertFalse(self.host.image.exists())

    def test_wrong_kernel_or_changed_second_prompt_rejected(self):
        scope = self.host.expected(parameter='add-iommu-pt')
        fields = asdict(scope) | {'affected': [K]}
        message = dict(step='install', scope=fields, nonce='0' * 32)
        for msg in [message | {'step': 'update'}, message | {'scope': fields | {'target': NEXT}},
                    message | {'nonce': 'private'}, message | {'command': 'private'}]:
            with self.assertRaises(ValueError):
                repair._prompt(msg, 'install', K, K, None)
        with self.assertRaises(ValueError):
            repair._prompt(message | {'step': 'add-iommu-pt', 'scope': fields | {'default_kind': 'hfl'}},
                           'install', K, K, scope)


def unprivileged_child():
    """Child of the private GTK test only. Same fd 0 transport, no admin authority."""
    assert os.getuid() and os.geteuid() and os.environ['GDK_BACKEND'] == 'broadway'
    host = test_fedora.FedoraTest()
    try:
        host.setUp()
        before = host.fresh()
        with socket.socket(fileno=os.dup(0)) as channel:
            assert repair._caller_matches(channel, os.getuid())
            repair.serve(channel)
        assert host.image.read_bytes() == BLOB
        assert host.conf.read_bytes().count(b'iommu=pt') == 1
        assert host.env.read_bytes() == before[host.env]
        assert b'iommu=pt' in host.cmdline.read_bytes()
    finally:
        host.doCleanups()
