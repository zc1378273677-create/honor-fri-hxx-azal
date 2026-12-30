"""Fedora auto-hide: private 1 KiB blocks and simulated tools, no host boot access."""
from dataclasses import asdict
import fcntl
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import Mock, patch

from hfl import boot, entries, fedora, persistence, probe, repair
from hfl.changes import GRUB_MENU, MenuChoice
from hfl.tests.test_initramfs import TOOLS
from hfl.tests.test_repair import session
from hfl.tests.test_replacement import Trial, HEADER, FALLBACK, BLS, K, MID, NEXT


# Minimal commands from Fedora 00_header, 10_reset_boot_success and 12_menu_auto_hide.
TIMER = '''if [ -s $prefix/grubenv ]; then
  load_env
fi
if [ x$feature_timeout_style = xy ] ; then
  set timeout_style=menu
  set timeout=5
else
  set timeout=5
fi
'''
AUTO = '''if [ "${boot_success}" = "1" -o "${boot_indeterminate}" = "1" ]; then
  set menu_hide_ok=1
else
  set menu_hide_ok=0
fi
if [ x$feature_timeout_style = xy ] ; then
  if [ "${menu_show_once}" ]; then
    unset menu_show_once
    if [ "${env_block}" ]; then
      save_env -f "${env_block}" menu_show_once
    else
      save_env menu_show_once
    fi
    set timeout_style=menu
    set timeout=60
  elif [ "${menu_auto_hide}" -a "${menu_hide_ok}" = "1" ]; then
    set orig_timeout_style=${timeout_style}
    set orig_timeout=${timeout}
    if [ "${fastboot}" = "1" ]; then
      set timeout_style=menu
      set timeout=0
    else
      set timeout_style=hidden
      set timeout=1
    fi
  fi
fi
'''
OTHER_OS = '''if [ "${orig_timeout_style}" -a "${menu_auto_hide}" != "2" ]; then
  set timeout_style=${orig_timeout_style}
  set timeout=${orig_timeout}
fi
'''
CONFIG = HEADER + TIMER + FALLBACK + BLS + AUTO
BASE = f'saved_entry=honor-050-{MID}-{K}\nboot_success=1\nboot_indeterminate=0\nprivate_data=private\n'


def block(content):
    return ('# GRUB Environment Block\n' + content).encode().ljust(1024, b'#')


class MenuHost:
    """Same simulated disk as a completed HFL trial. No system executables are run for GRUB."""
    def __init__(self):
        self.trial = Trial()
        h = self.h = self.trial.host
        assert fedora.apply_entry(K, action='replace', confirm=lambda *_: True)
        h.cfg.write_text(CONFIG)
        h.env.write_bytes(block(BASE))
        h.env.chmod(0o600)
        self.loader = h.enterContext(patch.object(boot, 'loader', return_value='GRUB'))
        self.edits = []
        self.tamper = ''
        self.before = h.snapshot()
        h.run.side_effect = self.tool

    def tool(self, args, **kw):
        program, source, op, *values = args
        fd, = kw['pass_fds']
        fd_path = f'/proc/self/fd/{fd}'
        if program == '/usr/bin/grubby':
            assert source == '--env=' + fd_path and op in ('--info=ALL', '--info=DEFAULT')
            assert fcntl.fcntl(fd, fcntl.F_GET_SEALS) & fcntl.F_SEAL_WRITE
            content = os.pread(fd, 1025, 0).split(b'\n', 1)[1].rstrip(b'#').decode()
            saved = next(line.partition('=')[2] for line in content.splitlines() if line.startswith('saved_entry='))
            ids = [p.stem for p in self.h.bls.glob('*.conf')] if op == '--info=ALL' else [saved]
            return subprocess.CompletedProcess(args, 0, stdout=''.join(f'id="{key}"\n' for key in ids))
        assert program == '/usr/bin/grub2-editenv' and source == fd_path
        assert 'memfd:hfl-menu' in os.readlink(source) or (op == 'list' and 'memfd:hfl-grubenv' in os.readlink(source))
        raw = os.pread(fd, 1025, 0)
        assert len(raw) == 1024 and raw.startswith(b'# GRUB Environment Block\n')
        content = raw.split(b'\n', 1)[1].rstrip(b'#').decode()
        if op == 'list':
            assert not values and fcntl.fcntl(fd, fcntl.F_GET_SEALS) & fcntl.F_SEAL_WRITE
            return subprocess.CompletedProcess(args, 0, stdout=content)
        key, = values
        if key.startswith('saved_entry='):
            assert op == 'set' and key in {f'saved_entry={tag}{MID}-{release}' for tag in ('', 'hfl-', 'honor-050-')
                                           for release in (K, NEXT)}
            text = ''.join((key + '\n' if line.startswith('saved_entry=') else line)
                           for line in content.splitlines(True))
        else:
            assert (op, key) in (('set', 'menu_auto_hide=1'), ('set', 'menu_auto_hide=2'), ('unset', 'menu_auto_hide'),
                                 ('set', 'menu_show_once=1'))
            text = ''.join(line for line in content.splitlines(True) if not line.startswith(key.partition('=')[0] + '='))
            if op == 'set':
                text += key + '\n'
        self.edits.append((op, key))
        if self.tamper:
            text = text.replace('saved_entry=', 'changed_entry=')
        with open(source, 'wb') as stream:
            stream.write(block(text))
        return subprocess.CompletedProcess(args, 0, stdout='')

    def execute(self, confirm):
        with session() as channel:
            return repair.converse(channel, GRUB_MENU, K, K, confirm)


@unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora archive tools')
class GrubMenuTest(unittest.TestCase):
    def setUp(self):
        self.host = MenuHost()
        self.h = self.host.h
        self.addCleanup(self.h.doCleanups)
        self.consent = Mock(return_value=True)

    def execute(self):
        return self.host.execute(self.consent)

    def test_hide_show_roundtrip_preserves_defaults_and_the_whole_trial(self):
        original_mode = self.h.env.stat().st_mode
        self.assertEqual(self.execute(), 'applied')
        self.consent.assert_called_once_with(GRUB_MENU, MenuChoice(K, True, 5, False, False))
        self.assertEqual(self.h.snapshot(), self.host.before | {self.h.env: block(BASE + 'menu_auto_hide=1\n')})
        self.assertEqual(self.h.env.stat().st_mode, original_mode)
        self.assertEqual(self.execute(), 'applied')
        self.assertEqual(self.consent.call_args.args[1], MenuChoice(K, False, 5, False, False))
        self.assertEqual(self.host.edits, [('set', 'menu_auto_hide=1'), ('unset', 'menu_auto_hide')])
        self.assertEqual(self.h.snapshot(), self.host.before)

    def test_original_repair_guard_and_restore_work_after_reenabling_the_menu(self):
        def restore():
            with session() as channel:
                return repair.converse(channel, 'restore', K, K, self.consent)
        self.assertEqual(self.execute(), 'applied')
        self.assertEqual(restore(), 'grub_menu')
        self.assertEqual(probe.hook(), 'replaced')
        self.assertEqual(self.execute(), 'applied')
        self.assertEqual(restore(), 'applied')
        self.assertEqual(probe.hook(), '0.5.0')
        self.assertEqual(self.h.env.read_bytes(), self.host.before[self.h.env])
        self.assertEqual(self.host.trial.entry.read_bytes(), self.host.trial.before[self.host.trial.entry])

    def test_auto_hidden_zero_is_not_show_and_one_shot_is_preserved(self):
        extra = 'menu_show_once=1\nnext_entry=private\nmenu_show_once_timeout=4\n'
        self.h.env.write_bytes(block(BASE + extra + 'menu_auto_hide=0\n'))
        self.assertEqual(self.execute(), 'applied')
        self.assertEqual(self.consent.call_args.args[1], MenuChoice(K, False, 5, False, True))
        self.assertEqual(self.h.env.read_bytes(), block(BASE + extra))

    def test_multiboot_detected_before_using_two_not_one(self):
        self.h.cfg.write_text(CONFIG + OTHER_OS)
        self.h.env.write_bytes(block(BASE + 'menu_auto_hide=1\n'))
        self.assertEqual(self.execute(), 'applied')
        self.assertEqual(self.consent.call_args.args[1], MenuChoice(K, True, 5, True, False))
        self.assertEqual(self.h.env.read_bytes(), block(BASE + 'menu_auto_hide=2\n'))
        self.assertEqual(self.execute(), 'applied')
        self.assertEqual(self.h.env.read_bytes(), block(BASE))

    def test_reject_unsupported_layout_and_keep_escape_path(self):
        for cfg in (CONFIG.replace('set timeout=5', 'set timeout=0'), CONFIG.replace('load_env', ''),
                    CONFIG.replace('timeout_style=hidden', 'timeout_style=menu'), HEADER+BLS,
                    CONFIG.replace('set timeout=1\n', 'set timeout=0\n')):
            self.h.cfg.write_text(cfg)
            self.assertEqual(self.execute(), 'menu_layout')
        self.h.cfg.write_text(CONFIG)
        for line, status in (('boot_counter=0', 'menu_recovery'), ('fastboot=1', 'menu_recovery'),
                             ('env_block=private', 'menu_layout'), ('menu_auto_hide=unknown', 'menu_layout'),
                             ('saved_entry=private', 'grub_env')):
            self.h.env.write_bytes(block(BASE + line + '\n'))
            self.assertEqual(self.execute(), status)
        self.h.env.write_bytes(block(BASE))
        with patch.object(probe, 'hook', return_value='0.5.0'):
            self.assertEqual(self.execute(), 'menu_hook')
        self.host.loader.return_value = 'systemd-boot'
        self.assertEqual(self.execute(), 'menu_layout')
        self.consent.assert_not_called()
        self.assertFalse(self.host.edits)

    def test_cancel_no_write_and_no_disclosure_even_with_extra_client_fields(self):
        self.consent.return_value = False
        self.assertEqual(self.execute(), 'cancelled')
        with session() as channel:
            repair._send(channel, action=GRUB_MENU, protocol=repair.PROTOCOL, running=K, target=K)
            prompt = repair._receive(channel)
            self.assertNotIn('private', str(prompt))
            self.assertNotIn(MID, str(prompt))
            repair._send(channel, nonce=prompt['nonce'], accept=True, saved_entry='private')
            self.assertEqual(repair._receive(channel), {'status': 'cancelled'})
        self.assertEqual(self.h.snapshot(), self.host.before)
        self.assertFalse(self.host.edits)

    def test_lock_missing_environment_or_symlink_never_created(self):
        with entries.locked(self.h.boot):
            self.assertEqual(self.execute(), 'busy')
        self.h.env.unlink()
        self.assertNotEqual(self.execute(), 'applied')
        self.assertFalse(self.h.env.exists())
        self.h.env.symlink_to(self.h.cfg)
        self.assertNotEqual(self.execute(), 'applied')
        self.assertEqual(self.h.cfg.read_text(), CONFIG)
        self.consent.assert_not_called()

    def test_recheck_during_confirmation_then_no_overwrite(self):
        def change(*_):
            self.h.env.write_bytes(block(BASE.replace('boot_success=1', 'boot_success=0')))
            return True
        self.consent.side_effect = change
        self.assertEqual(self.execute(), 'failed')
        self.assertIn(b'boot_success=0', self.h.env.read_bytes())
        self.assertFalse(self.host.edits)

    def test_reject_editor_side_effects_before_staging(self):
        self.host.tamper = True
        with patch.object(persistence, '_exchange') as exchange:
            self.assertEqual(self.execute(), 'failed')
            exchange.assert_not_called()
        self.assertEqual(self.h.snapshot(), self.host.before)

    def test_publication_label_failure_restores_same_environment_inode(self):
        ino = self.h.env.stat().st_ino
        self.host.trial.verify.side_effect = [None, OSError('private')]
        self.assertEqual(self.execute(), 'failed')
        self.assertEqual(self.h.env.stat().st_ino, ino)
        self.assertEqual(self.h.snapshot(), self.host.before)

    def test_choice_protocol_only_permits_current_kernel_and_an_exact_boolean(self):
        with self.assertRaises(ValueError):
            repair._validate(GRUB_MENU, K, NEXT)
        choice = MenuChoice(K, True, 5, False, False)
        for extra in ({'shown': 1}, {'seconds': False}, {'seconds': 0}, {'running': NEXT}, {'default': 'private'}):
            message = dict(step=GRUB_MENU, nonce='0'*32, scope=asdict(choice) | extra)
            with self.assertRaises(ValueError):
                repair._prompt(message, GRUB_MENU, K, K, None)
