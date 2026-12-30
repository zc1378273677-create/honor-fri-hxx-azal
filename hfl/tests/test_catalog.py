"""Use the existing temporary BLS tree. Never open a real archive or request permissions."""
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from hfl import audit, bls, catalog, entries, fedora, kernels, probe, verification
from hfl import __main__ as cli
from hfl import patch as core
from .test_entries import BLOB, EntryFiles, K, MID, NEXT


K8 = '7.3.8-300.fc45.x86_64'
K9 = '7.3.9-300.fc45.x86_64'


class CatalogTest(EntryFiles):
    def setUp(self):
        super().setUp()
        self.machine = self.boot / 'machine-id'
        self.machine.write_text(MID + '\n')
        self.hook = self.boot / 'hook'
        self.hook.write_bytes(b'test plug-in')
        self.grub = self.boot / 'grub2/grubenv'
        self.grub.parent.mkdir()
        self.grub.write_text(f'# GRUB Environment Block\nsaved_entry=honor-050-{MID}-{K}\n######')
        self.versions = {K9: {}, K: {}, K8: {}}
        self.enterContext(patch.multiple(fedora, BOOT=self.boot, MACHINE_ID=self.machine))
        self.enterContext(patch.multiple(probe, LEGACY_HOOK=self.hook, HOOK_050=sha256(self.hook.read_bytes()).hexdigest()))
        self.enterContext(patch.object(fedora, '_require_host'))
        self.enterContext(patch.object(fedora, '_run', side_effect=AssertionError('no boot tools')))
        self.enterContext(patch.object(fedora.os, 'uname', return_value=SimpleNamespace(release=K)))
        self.installed = self.enterContext(patch.object(kernels, 'installed', return_value=self.versions))
        self.enterContext(patch.object(core, 'H56_CPIO_SHA256', sha256(BLOB).hexdigest()))
        self.enterContext(patch.object(audit, 'OLD_SHA256', sha256(b'old test').hexdigest()))
        self.stock = (self.bls / f'{MID}-{K}.conf').read_bytes()
        self.entry = self.bls / f'honor-050-{MID}-{K}.conf'
        self.archive = self.boot / f'honor-050-{K}.cpio'
        for release, tag, name in ((K8, '042pre1', '0.4.2-pre.1'), (K9, '042', '0.4.2')):
            raw = self.stock.replace(K.encode(), release.encode())
            (self.bls / f'{MID}-{release}.conf').write_bytes(raw)
            image = f'honor-{tag}-{release}.cpio'
            (self.boot / image).write_bytes(b'old test')
            fields = bls.fields(raw)
            fields['title'] += f' [HONOR {name} TDX TEST]'
            fields['initrd'] = '/' + image + ' ' + fields['initrd']
            fields['options'] = 'initcall_blacklist=tdx_enable ' + fields['options']
            entry = ''.join(f'{key} {value}\n' for key, value in fields.items())
            (self.bls / f'honor-{tag}-{MID}-{release}.conf').write_text(entry)

    def public(self):
        return catalog.inventory(K, '0.5.0', catalog.observe(self.versions, self.boot))

    def test_public_catalog_never_reads_archives_or_collects_firmware(self):
        with (patch.object(Path, 'open', side_effect=AssertionError('must only stat')),
              patch.object(probe, 'collect', side_effect=AssertionError('no reprobe'))):
            data = self.public()
            self.assertEqual(list(data['versions']), [K, K9, K8])
            self.assertEqual(data['versions'][K], {'0.5.0': 'visible'})
            self.assertIn('早于', catalog.findings(data, K8))
            self.assertNotIn('缺少', catalog.findings(data, K9))
            self.assertIn('不重复安装', catalog.summary(data)[1])
            self.versions[NEXT] = {}
            self.assertIn('新内核未见', catalog.summary(self.public())[1])
            with self.assertRaises(ValueError):
                catalog.observe(['../private'], self.boot)
        self.archive.unlink()
        self.archive.symlink_to('missing')
        self.assertEqual(self.public()['versions'][K]['0.5.0'], 'ambiguous')

    def test_per_kernel_audit_compares_stock_legacy_and_hfl_not_the_running_boot(self):
        self.conf.write_bytes(bls.render(self.stock, K, self.profile)[0])
        self.image.write_bytes(BLOB)
        before = self.snapshot()
        report = audit.inspect()
        self.assertEqual(report['versions'], {K: {'0.5.0': 'matched', 'HFL': 'matched'},
                                              K9: {'0.4.2': 'matched'}, K8: {'0.4.2-pre.1': 'matched'}})
        self.assertEqual(report['saved'], {'release': K, 'kind': '0.5.0'})
        self.assertEqual(verification.decode(json.dumps(report), self.public()), report)
        self.assertIn('并存', catalog.summary(report)[1])
        self.assertFalse(report['can_write'])
        text = catalog.brief(report) + json.dumps(report)
        for token in ('UUID', MID, 'root=', BLOB.decode(), str(self.boot), 'private'):
            self.assertNotIn(token, text)
        self.assertEqual(self.snapshot(), before)

    def test_parked_plugin_alone_cannot_make_two_independent_entries_a_trial(self):
        self.hook.rename(probe.parked(self.hook))
        self.conf.write_bytes(bls.render(self.stock, K, self.profile)[0])
        self.image.write_bytes(BLOB)
        result = audit.inspect()
        self.assertEqual(result['versions'][K]['0.5.0'], 'ambiguous')
        self.assertNotIn('回退备份', catalog.description(result, K))
        self.assertIn('待核对', catalog.saved_text(result))

    def test_partial_shared_and_mismatched_pairs_are_not_labeled_as_missing_updates(self):
        def status():
            return audit.inspect()['versions'][K]['0.5.0']
        original = self.entry.read_bytes()
        self.entry.unlink()
        self.assertEqual(status(), 'no-entry')
        self.entry.write_bytes(original.replace(b'iommu=pt', b'iommu=off'))
        self.assertEqual(status(), 'mismatch')
        self.entry.write_bytes(original)
        self.archive.write_bytes(b'foreign')
        self.assertEqual(status(), 'mismatch')
        self.archive.unlink()
        self.assertEqual(status(), 'no-archive')
        self.archive.write_bytes(BLOB)
        (self.bls / 'extra.conf').write_text('# ' + self.archive.name)
        self.assertEqual(status(), 'shared')
        (self.bls / f'{MID}-{K}.conf').unlink()
        self.assertEqual(status(), 'no-stock')

    def test_ambiguous_grub_variables_hide_saved_selection_but_do_not_erase_history(self):
        original = self.grub.read_bytes()
        for extra in (b'next_entry=private', b'saved_entry=unknown', b'foo=\\'):
            self.grub.write_bytes(original + b'\n' + extra + b'\n')
            report = audit.inspect()
            self.assertIsNone(report['saved'])
            self.assertIn('匹配', catalog.summary(report)[1])
        self.grub.unlink()
        self.assertIsNone(audit.inspect()['saved'])
        self.assertFalse(self.grub.exists())

    def test_lock_and_external_replacement_abort_the_observation(self):
        with entries.locked(self.boot), self.assertRaises(BlockingIOError):
            audit.inspect()
        original = audit._pair

        def replace(*args):
            self.archive.write_bytes(BLOB)
            return original(*args)
        with patch.object(audit, '_pair', side_effect=replace), self.assertRaisesRegex(ValueError, '系统状态'):
            audit.inspect()
        self.installed.side_effect = [self.versions, {K: {}}]
        with self.assertRaises(ValueError):
            audit.inspect()

    def test_cli_opt_in_only_fixed_path_and_strict_redacted_reply(self):
        data = self.public()
        checked = audit.inspect()
        result = SimpleNamespace(returncode=0, stdout=json.dumps(checked).encode())
        with (patch.object(catalog, 'collect', return_value=data), patch.object(verification, 'available', return_value=True),
              patch.object(verification.subprocess, 'run', return_value=result) as execute,
              redirect_stdout(io.StringIO()) as output):
            self.assertEqual(cli.main(['kernels']), 0)
            self.assertIn('0.4.2-pre.1', output.getvalue())
            execute.assert_not_called()
            self.assertEqual(cli.main(['kernels', '--verify', '--json']), 0)
            self.assertEqual(execute.call_args.args[0], ['/usr/bin/pkexec', '--disable-internal-agent',
                                                        '/usr/libexec/hfl-verify'])
            self.assertEqual(json.loads(output.getvalue().splitlines()[-1]), checked)
            result.returncode = 126
            with self.assertRaisesRegex(verification.Unavailable, '取消'):
                verification.request(data)
            for invalid in (checked | {'can_write': True}, checked | {'saved': {'raw': 'private'}},
                            checked | {'running': NEXT}, checked | {'versions': {K: {}}},
                            checked | {'hook': 'absent'}, checked | {'extra': True}, data):
                with self.assertRaises(ValueError):
                    verification.decode(json.dumps(invalid), data)
            with self.assertRaises(ValueError):
                verification.decode(b'{"mode":"kernels","mode":"kernels"}', data)
