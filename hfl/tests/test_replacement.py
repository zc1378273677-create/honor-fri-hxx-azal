"""A real file exchange in a private fixture. No authorization or system boot tools."""
from hashlib import sha256
import os
from pathlib import Path
import socket
import unittest
from unittest.mock import Mock, patch

from hfl import audit, bls, catalog, entries, fedora, persistence, probe, repair, selection
from hfl import patch as core
from hfl.tests import test_fedora
from hfl.tests.test_entries import BLOB, K, MID, NEXT
from hfl.tests.test_initramfs import TOOLS
from hfl.tests.test_repair import session


# Synthetic Fedora selector fixture, not a bootable configuration. The body
# of 08 matches rhboot/grub2 4f81722a; the RPM does not include tests.
HEADER = """if [ "${next_entry}" ] ; then
   set default="${next_entry}"
   set next_entry=
   save_env next_entry
   set boot_once=true
else
   set default="${saved_entry}"
fi
function savedefault {
  saved_entry="${chosen}"
  save_env saved_entry
}
"""
FALLBACK = """### BEGIN /etc/grub.d/08_fallback_counting ###
insmod increment
if [ -n "${boot_counter}" -a "${boot_success}" = "0" ]; then
  if  [ "${boot_counter}" = "0" -o "${boot_counter}" = "-1" ]; then
    set default=1
    set boot_counter=-1
  else
    decrement boot_counter
  fi
  if [ "${env_block}" ]; then
    save_env -f "${env_block}" boot_counter
  else
    save_env boot_counter
  fi
fi
### END /etc/grub.d/08_fallback_counting ###
"""
BLS = 'insmod blscfg\nblscfg\n'


class Trial:
    def __init__(self):
        h = self.host = test_fedora.FedoraTest()
        h.setUp()
        h.cfg.write_text(HEADER + FALLBACK + BLS)
        self.entry = h.bls / f'honor-050-{MID}-{K}.conf'
        self.backup = probe.parked(self.entry)
        self.parked = probe.parked(h.hook)
        self.archive = h.boot / f'honor-050-{K}.cpio'
        h.select(K, prefix='honor-050-', extra='boot_success=1\nboot_indeterminate=0\n')
        h.hook.write_bytes(b'known legacy test stub')
        h.hook.chmod(0o755)
        h.enterContext(patch.multiple(probe, LEGACY_HOOK=h.hook, HOOK_050=sha256(h.hook.read_bytes()).hexdigest()))
        h.enterContext(patch.object(core, 'H56_CPIO_SHA256', sha256(BLOB).hexdigest()))
        h.enterContext(patch.object(probe, 'host', side_effect=lambda *_: h.host | {'hook': probe.hook()}))
        self.label = h.enterContext(patch.object(fedora, '_label'))
        self.verify = h.enterContext(patch.object(fedora, '_verify_label'))
        self.stock = h.bls / f'{MID}-{K}.conf'
        self.before = h.snapshot()
        self.original = {p: p.stat().st_ino for p in self.before}

    def verify_replaced(self):
        h = self.host
        assert probe.hook() == 'replaced' and not h.hook.exists()
        assert self.parked.stat().st_ino == self.original[h.hook]
        assert self.backup.stat().st_ino == self.original[self.entry]
        assert self.backup.read_bytes() == self.before[self.entry]
        assert self.entry.read_bytes() == bls.render(self.before[self.stock], K, h.profile)[0]
        assert h.image.read_bytes() == BLOB
        assert not h.conf.exists()
        assert len(list(h.bls.glob('*.conf'))) == sum(p.suffix == '.conf' for p in self.before)
        for path in self.before.keys() - {self.entry, h.hook}:
            assert path.read_bytes() == self.before[path] and path.stat().st_ino == self.original[path]

    def verify_restored(self):
        h = self.host
        assert probe.hook() == '0.5.0' and h.snapshot() == self.before
        assert {p: p.stat().st_ino for p in self.before} == self.original


@unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora archive tools')
class ReplacementTest(unittest.TestCase):
    def setUp(self):
        self.t = Trial()
        self.h = self.t.host
        self.addCleanup(self.h.doCleanups)
        self.confirm = Mock(return_value=True)

    def execute(self, action='replace'):
        with session() as channel:
            return repair.converse(channel, action, K, K, self.confirm)

    def test_replace_preserves_saved_id_and_restores_original_inodes(self):
        self.assertEqual(self.execute(), 'applied')
        self.t.verify_replaced()
        self.h.archive.assert_called_once()
        step, scope = self.confirm.call_args.args
        self.assertEqual((step, scope.default_kind), ('replace', '0.5.0'))
        self.assertIn('默认将启动 HFL', scope.describe(step)[1])
        self.assertEqual(self.execute(), 'legacy')
        self.assertEqual(self.execute('install'), 'selection')
        self.assertEqual(self.execute('uninstall-all'), 'selection')
        self.assertEqual(self.confirm.call_count, 1)
        self.assertEqual(self.execute('restore'), 'applied')
        self.assertEqual(self.confirm.call_args.args[1].default_kind, 'hfl')
        self.t.verify_restored()

    def rejected(self, code):
        before = self.h.snapshot()
        self.assertEqual(self.execute(), code)
        self.confirm.assert_not_called()
        self.h.archive.assert_not_called()
        self.assertEqual(self.h.snapshot(), before)
        self.assertNotIn(MID, repair.MESSAGES[code])
        self.assertNotIn('private', repair.MESSAGES[code])

    def test_inactive_fedora_variants_reach_final_confirmation(self):
        older = FALLBACK.partition('  if [ "${env_block}" ]; then')[0] + '  save_env boot_counter\nfi\n'
        self.confirm.return_value = False
        for part in (FALLBACK, older, ''):
            self.h.cfg.write_text(HEADER + part + BLS)
            self.h.select(K, extra='boot_success=0\nboot_counter=\nsave_default=false\n')
            before = self.h.snapshot()
            self.assertEqual(self.execute(), 'cancelled')
            self.assertEqual(self.h.snapshot(), before)
        self.assertEqual(self.confirm.call_count, 3)

    def test_08_comments_never_authorize_an_unconditional_or_additional_selector(self):
        for text in ('set default=1', 'set default=0', 'default=1', 'if true; then set default=1; fi',
                     'set default="${saved_entry}"', 'set default="${next_entry}"'):
            with self.subTest(text=text):
                self.h.cfg.write_text(HEADER + FALLBACK + BLS + '### BEGIN /etc/grub.d/08_fallback_counting ###\n'
                                      + text + '\n### END /etc/grub.d/08_fallback_counting ###\n')
                self.rejected('grub_selectors')
        self.h.run.assert_not_called()

    def test_missing_guard_injected_counter_or_duplicate_block_never_passes(self):
        for part in (FALLBACK.replace(' -a ', ' -o '), FALLBACK.replace('set default=1', 'set default=0'),
                     FALLBACK.replace('  fi\nfi', '  fi'), FALLBACK.replace('decrement boot_counter', 'true'),
                     FALLBACK * 2, 'set boot_counter=0\n' + FALLBACK, FALLBACK + 'set boot_counter=-1\n'):
            self.h.cfg.write_text(HEADER + part + BLS)
            self.rejected('grub_branch')
        self.h.run.assert_not_called()

    def test_active_counter_including_zero_is_a_hard_stop_before_grubby(self):
        for count in ('0', '-1', '3', 'private'):
            for success in ('0', '1'):
                self.h.run.reset_mock()
                self.h.select(K, extra=f'boot_counter={count}\nboot_success={success}\n')
                self.rejected('grub_counter')
                self.assertEqual(self.h.run.call_count, 1)

    def test_specific_environment_and_grubby_failures_do_not_leak_ids(self):
        for extra, code in (('next_entry=private', 'grub_pending'), ('menu_auto_hide=1', 'grub_menu'),
                            ('blsdir=private', 'grub_menu'), ('tuned_params=private', 'grub_extra'),
                            ('save_default=true', 'grub_autosave'), ('saved_entry=private', 'grub_env')):
            self.h.select(K, extra=extra + '\n')
            self.rejected(code)
        self.h.select('private')
        self.rejected('grub_saved')
        self.h.select(K)
        self.h.extra_id = 'id="private"\n'
        self.rejected('grub_default')
        self.h.run.side_effect = OSError('private')
        self.rejected('grub_read')
        def fail_grubby(args, **kw):
            if 'list' not in args:
                raise OSError('private')
            return self.h.tool(args, **kw)
        self.h.run.side_effect = fail_grubby
        self.rejected('grub_tool')

    def test_unknown_exception_code_never_crosses_the_channel(self):
        with patch.object(fedora, '_saved', side_effect=selection.SelectionError('private', code='private')):
            self.rejected('selection')

    def test_activated_counter_during_confirmation_keeps_old_pair(self):
        def activate(*_):
            self.h.select(K, prefix='honor-050-', extra='boot_counter=0\nboot_success=0\n')
            return True
        self.confirm.side_effect = activate
        self.assertEqual(self.execute(), 'failed')
        self.assertEqual(self.h.snapshot(), self.t.before | {self.h.env: self.h.env.read_bytes()})

    def test_verified_inventory_distinguishes_parked_legacy_and_current_hfl(self):
        self.h.env.write_bytes(b'# GRUB Environment Block\n' + self.h.env.read_bytes())
        with patch.object(fedora, '_saved', return_value=self.t.entry.stem):
            self.assertEqual(self.execute(), 'applied')
        data = audit.inspect()
        self.assertEqual(data['versions'][K], {'HFL': 'matched', '0.5.0': 'matched'})
        self.assertEqual(data['saved'], {'release': K, 'kind': 'HFL'})
        self.assertIn('备份', catalog.findings(data, K))
        self.t.backup.write_bytes(b'changed')
        self.assertEqual(audit.inspect()['versions'][K]['0.5.0'], 'mismatch')

    def test_stock_default_and_cancellation_are_non_destructive(self):
        self.h.select(K)
        before = self.h.snapshot()
        self.confirm.return_value = False
        self.assertEqual(self.execute(), 'cancelled')
        self.assertEqual(self.confirm.call_args.args[1].default_kind, 'stock')
        self.assertEqual(self.h.snapshot(), before)
        self.confirm.return_value = True
        self.assertEqual(self.execute(), 'applied')
        self.assertEqual(self.h.env.read_bytes(), before[self.h.env])
        self.assertEqual(self.execute('restore'), 'applied')
        self.assertEqual(self.h.snapshot(), before)

    def test_unknown_hook_shared_legacy_collision_or_different_default_never_confirm(self):
        t, h = self.t, self.h
        for path in (h.hook, t.entry, t.archive, h.image, h.conf, t.backup, t.parked,
                     h.bls / 'foreign.conf', h.boot / f'honor-050-{NEXT}.cpio'):
            with self.subTest(path=path.suffix):
                path.write_bytes(b'# ' + t.archive.name.encode())
                before = h.snapshot()
                self.assertNotEqual(self.execute(), 'applied')
                self.assertEqual(h.snapshot(), before)
                if path in t.before:
                    path.write_bytes(t.before[path])
                else:
                    path.unlink()
        h.select(NEXT)
        self.assertEqual(self.execute(), 'default')
        self.confirm.assert_not_called()

    def test_other_kernel_and_bad_scopes_rejected(self):
        for action in ('replace', 'restore'):
            with self.assertRaises(ValueError):
                repair._validate(action, K, NEXT)
            with self.assertRaises(ValueError):
                repair.Scope(action, K, K, (NEXT,), 'stock', None)
            with self.assertRaises(ValueError):
                repair.Scope(action, K, K, (K,), 'stock', 'add-iommu-pt')
        with entries.locked(self.h.boot):
            self.assertEqual(self.execute(), 'busy')
        self.t.verify_restored()

    def test_saved_id_change_during_prompt_preserves_external_choice(self):
        def change(*_):
            self.h.select(NEXT)
            return True
        self.confirm.side_effect = change
        self.assertEqual(self.execute(), 'failed')
        self.assertEqual(self.h.snapshot(), self.t.before | {self.h.env: self.h.env.read_bytes()})

    def test_no_clobber_if_inode_replaced_with_identical_content(self):
        def change(*_):
            p = self.t.entry
            p.unlink()
            p.write_bytes(self.t.before[p])
            return True
        self.confirm.side_effect = change
        self.assertEqual(self.execute(), 'failed')
        self.assertEqual(self.h.snapshot(), self.t.before)

    def test_exchange_and_label_failure_roll_back(self):
        with patch.object(persistence, '_exchange', side_effect=OSError):
            self.assertEqual(self.execute(), 'failed')
        self.t.verify_restored()
        self.t.label.side_effect = [None, selection.SelectionError('blocked')]
        self.assertEqual(self.execute(), 'failed')
        self.t.verify_restored()

    def test_restore_failure_goes_back_to_complete_trial(self):
        self.assertEqual(self.execute(), 'applied')
        self.t.verify.side_effect = [None, selection.SelectionError('blocked')]
        self.assertEqual(self.execute('restore'), 'failed')
        self.t.verify_replaced()
        self.t.verify.side_effect = None
        self.assertEqual(self.execute('restore'), 'applied')
        self.t.verify_restored()

    def test_tampered_backup_never_reactivated(self):
        self.assertEqual(self.execute(), 'applied')
        self.t.parked.write_bytes(b'foreign')
        before = self.h.snapshot()
        self.assertEqual(self.execute('restore'), 'legacy')
        self.assertEqual(self.h.snapshot(), before)
        self.assertFalse(self.h.hook.exists())


def trial_child():
    """Isolated GTK integration only. Unprivileged host with an inherited Unix socket."""
    assert os.getuid() and os.geteuid() and os.environ['GDK_BACKEND'] == 'broadway'
    test = Trial()
    try:
        with socket.socket(fileno=os.dup(0)) as channel:
            assert repair._caller_matches(channel, os.getuid())
            repair.serve(channel)
        test.verify_replaced()
        assert fedora.apply_entry(K, action='restore', confirm=lambda *_: True)
        test.verify_restored()
    finally:
        test.host.doCleanups()
