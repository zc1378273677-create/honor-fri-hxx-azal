"""FRI-HXX private SCMD RC1 BLS staging. No boot selection."""
import argparse, os, re, subprocess, tempfile
from hashlib import sha256
from pathlib import Path
K='7.3.8-300.fc45.x86_64'
NAME='fri-hxx-scmd-v03-rc1.cpio'
OLD='fri-hxx-azal-v0.2.cpio'
HASH='67e8f6cd577e56e4cc980ae6cb0661127cda2e7d26596b866381ca764b3b50a7'
OLDHASH='c3ed08aa53c55ccb16fd2f705e9b1d2dc964df6330825096eadb4ea71867dcbb'
STOCK='55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287'
V2='c9e8ea7e38bd9440cc0f30de61af39bdb8455e64ea6d09b0a698c4e8c020f281'
V3='a28d3d4d06ae50014f3a252c1c59fa59b45a21755f80a8bb4b92ec6f5c62b450'
TAG='scmd-test-v03-rc1-'
def need(ok,msg):
    if not ok: raise ValueError(msg)
def digest(data):return sha256(data).hexdigest()
def run(*args):return subprocess.check_output(args,text=True,timeout=15).strip()
def render(raw,old=False):
    lines=raw.decode('ascii').split('\n'); seen=set()
    expected={'title':f'Fedora Linux ({K}) 45 (Workstation Edition)','version':K,'linux':'/vmlinuz-'+K,'initrd':f'/initramfs-{K}.img $tuned_initrd','grub_users':'$grub_users','grub_arg':'--unrestricted','grub_class':'fedora'}
    for i,line in enumerate(lines):
        if not line.strip() or line.lstrip().startswith('#'):continue
        parts=list(re.finditer(r'\S+',line)); key=parts[0].group(); val=' '.join(m.group() for m in parts[1:])
        need(key not in seen and key in set(expected)|{'options'},f'Unexpected field line {i+1}')
        seen.add(key)
        if key=='options':need(re.fullmatch(r'root=UUID=[a-fA-F0-9-]{36} ro rootflags=subvol=root rhgb quiet iommu=pt \$tuned_params',val),'Unexpected options')
        else:need(val==expected[key],f'Unexpected {key}')
        if key in ('title','initrd'):
            j=parts[-1].end() if key=='title' else parts[1].start()
            extra=(' [AZAL v0.2 TEST]' if old else ' [SCMD v0.3 RC1 TEST]') if key=='title' else '/'+(OLD if old else NAME)+' '
            lines[i]=line[:j]+extra+line[j:]
    need(len(seen)==8,'Missing fields');return '\n'.join(lines).encode()
def entry(boot,ident,blob,mode,label,verify):
    need(re.fullmatch('[a-f0-9]{32}-'+re.escape(K),ident),'Invalid stock ID')
    folder=boot/'loader/entries'; need(folder.is_dir() and folder.resolve()==folder,'Unexpected BLS path')
    src=folder/(ident+'.conf');need(src.is_file() and not src.is_symlink(),'Missing stock')
    raw=src.read_bytes();test=folder/(TAG+ident+'.conf');image=boot/NAME
    need(digest(blob)==HASH,'Bad RC1 archive');wanted=[(image,blob),(test,render(raw))]
    def matching(path,data):return not path.is_symlink() and path.resolve()==path and path.is_file() and path.read_bytes()==data
    for path,data in wanted:
        need(not path.is_symlink() and (not path.exists() or matching(path,data)),'Foreign file '+str(path))
    def undo(items):
        for path,data in reversed(items):
            need(path in (test,image) and matching(path,data),'Refusing changed file '+str(path));path.unlink()
    if mode=='remove':
        undo([(path,data) for path,data in wanted if path.exists()]);return
    v2=folder/('azal-test-v02-'+ident+'.conf')
    need(matching(v2,render(raw,True)) and digest((boot/OLD).read_bytes())==OLDHASH,'Check v0.2 fallback')
    need(not any(path.exists() for path,_ in wanted),'RC1 already present or partial')
    if mode=='preview':
        print('READ ONLY:',test,image,sep='\n');print(*[l for l in wanted[1][1].decode().splitlines() if l.lstrip().startswith(('title ','initrd '))],sep='\n');return
    need(mode=='install','Invalid mode');created=[]
    try:
        for path,data in wanted:
            with tempfile.NamedTemporaryFile(dir=path.parent,prefix='.rc1-') as t:
                t.write(data);t.flush();os.fsync(t.fileno());os.link(t.name,path);created.append((path,data))
            label(path);need(matching(path,data),'Readback mismatch')
        need(matching(src,raw) and matching(v2,render(raw,True)),'Fallback changed');verify(test.stem)
    except BaseException:
        undo(created);raise

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',nargs='?',default='preview',choices=['preview','install','remove','live']);parser.add_argument('--recovery-tested',action='store_true');a=parser.parse_args()
    need(os.geteuid()==0,'Use administrator terminal');os.environ['PATH']='/usr/sbin:/usr/bin'
    live=digest(Path('/sys/firmware/acpi/tables/DSDT').read_bytes());current={STOCK:'stock',V2:'AZAL v0.2',V3:'SCMD RC1'}.get(live)
    need(current,'Unknown live DSDT');print('Live:',current)
    if a.mode=='live':return
    need(live in (STOCK,V2),'Return to stock or v0.2 first')
    boot=Path('/boot');need(boot.is_mount() and boot.resolve()==boot,'Expected separate /boot')
    ident=Path('/etc/machine-id').read_text().strip()+'-'+K
    def defaults():
        env=dict(x.split('=',1) for x in run('/usr/bin/grub2-editenv','-','list').splitlines() if '=' in x)
        need(env.get('saved_entry')==ident and not any(env.get(k) for k in ('next_entry','prev_saved_entry','blsdir','tuned_initrd')),'Check GRUB saved entry')
        need('id="'+ident+'"' in run('/usr/bin/grubby','--info=DEFAULT').splitlines(),'Stock is not default')
        if a.mode!='remove':need(not env.get('menu_auto_hide'),'GRUB menu hidden')
    defaults()
    if a.mode!='remove':
        for key,val in [('sys_vendor','HONOR'),('product_name','FRI-HXX'),('board_name','FRI-HXX-PCB'),('bios_version','1.15')]:need((Path('/sys/class/dmi/id')/key).read_text().strip()==val,'Wrong '+key)
        need(os.uname().release==K and '[none]' in Path('/sys/kernel/security/lockdown').read_text(),'Kernel mismatch or lockdown')
        need('CONFIG_ACPI_TABLE_UPGRADE=y' in (boot/('config-'+K)).read_text().splitlines(),'Overrides unavailable')
        for item in ['vmlinuz-'+K,'initramfs-'+K+'.img']:need((boot/item).stat().st_size>0,'Missing image')
    if a.mode=='install':need(a.recovery_tested,'Verify manual recovery first')
    def verify(test):
        defaults();all_info=run('/usr/bin/grubby','--info=ALL').splitlines()
        for id_ in (test,ident,'azal-test-v02-'+ident):need(all_info.count('id="'+id_+'"')==1,'Missing or duplicate BLS ID')
    entry(boot,ident,Path(__file__).with_name(NAME).read_bytes(),a.mode,lambda f:run('/usr/bin/restorecon',str(f)),verify)
    print(a.mode,'OK; no boot scheduled')
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,subprocess.SubprocessError) as e:raise SystemExit('STOP: '+str(e))
