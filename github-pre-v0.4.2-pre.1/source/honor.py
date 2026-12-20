"""HONOR FRI-HXX Fedora experimental boot profile. Python 3.10+."""
from pathlib import Path
import argparse, hashlib, os, re, subprocess, tempfile

VERSION='0.4.2-pre.1'
KERNEL='7.3.8-300.fc45.x86_64'
TDX='initcall_blacklist=tdx_enable'
SSDT13='94e5e29eeef07fd84502e981038fdd22ace2b804bfd04d2c40ecdd69b7c67674'
ARCHIVE='f4d47add1e692b863be76b0ed85d9f3dfcfca48f6ceffa4a5a3ba137038a3478'
STOCK='55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287'
PATCHED='a28d3d4d06ae50014f3a252c1c59fa59b45a21755f80a8bb4b92ec6f5c62b450'
DMI={'sys_vendor':'HONOR','product_name':'FRI-HXX','board_name':'FRI-HXX-PCB','bios_version':'1.15'}
TAG='honor-042pre1-'
BOOT=Path('/boot')
LIVE=Path('/sys/firmware/acpi/tables/DSDT')

def need(ok,msg):
    if not ok: raise ValueError(msg)

def sha(data):return hashlib.sha256(data).hexdigest()

def seal(data,rev):
    x=bytearray(data); x[4:8]=len(x).to_bytes(4,'little'); x[24:28]=rev.to_bytes(4,'little')
    x[9]=(x[9]-sum(x))%256
    return bytes(x)

def build(stock):
    need(sha(stock)==STOCK,'需要匹配的原厂 DSDT。请先从未覆盖的原厂条目启动。')
    x=bytearray(stock)
    for i in (0x5a8,0x5be,0x5d4,0x762):
        need(x[i:i+4]==b'SCMD','Unexpected SCMD reference'); x[i]=ord('Z')
    x+=b'\x10\x1e\x5c\x2f\x03_SB_PCI0GP17\x5b\x82\x0cAZAL\x08_ADR\x0a\x06'
    x+=b'\x10\x12\x5c_SB_\x14\x0bSCMD\x00\x5cZCMD'
    result=seal(x,4)
    need(sha(result)==PATCHED and sum(result)%256==0,'Unexpected candidate')
    return result

def cpio(aml):
    out=bytearray()
    items=[(n,0o40755,b'') for n in ('kernel','kernel/firmware','kernel/firmware/acpi')]
    items += [('kernel/firmware/acpi/DSDT.aml',0o100600,aml),('TRAILER!!!',0,b'')]
    for num,(name,mode,body) in enumerate(items,1):
        fields=(num,mode,0,0,2 if mode==0o40755 else 1,0,len(body),0,0,0,0,len(name)+1,0)
        out.extend(('070701'+''.join(f'{v:08x}' for v in fields)+name+'\0').encode())
        out.extend(bytes(-len(out)%4));out.extend(body);out.extend(bytes(-len(out)%4))
    return bytes(out)+bytes(-len(out)%512)

def check_platform(k,cpu,config,tdx,symbols=()):
    need(k==KERNEL,'Unsupported kernel')
    vendors=set(re.findall(r'^vendor_id\s*:\s*(\S+)',cpu,re.M))
    need(vendors=={'AuthenticAMD'},'AuthenticAMD required')
    need('CONFIG_ACPI_TABLE_UPGRADE=y' in config,'Kernel missing ACPI override')
    if tdx:
        need('CONFIG_KALLSYMS=y' in config,'KALLSYMS required')
        need(sum(line.split()[1:]==['t','tdx_enable'] for line in symbols)==1,
             'Expected exactly one local tdx_enable symbol')

def keys(words):
    return [w.partition('=')[0].lower().replace('-','_') for w in words]

def render(raw,k,tdx=False):
    need(k==KERNEL,'Unsupported kernel')
    need(all(c in (9,10) or 32<=c<127 for c in raw),'Nonstandard BLS encoding')
    text=raw.decode(); fields={}; lines=text.splitlines(keepends=True)
    for i,line in enumerate(lines):
        if not line.strip() or line.lstrip().startswith('#'):continue
        parts=line.split(None,1)
        need(len(parts)==2,'Missing BLS value')
        key,val=parts
        need(key not in fields and key in ('title','version','linux','initrd','options','grub_users','grub_arg','grub_class','sort-key','machine-id'),'Unsupported or repeated BLS field')
        fields[key]=(i,val.strip())
    def value(key):return fields.get(key,(-1,''))[1]
    need(value('version')==k and value('linux')=='/vmlinuz-'+k and value('title').startswith('Fedora ') and 'TEST]' not in value('title'),'Not an original Fedora entry')
    init=value('initrd').split(); image='/initramfs-'+k+'.img'
    need(init in ([image],[image,'$tuned_initrd']),'Unexpected initrd chain; no stacking')
    opts=value('options'); words=opts.split()
    plain=words[:-1] if words[-1:]==['$tuned_params'] else words
    need(keys(plain).count('root')==1 and any(re.fullmatch('root=.+',w) for w in plain),'Expected one root device')
    need(all(re.fullmatch(r'[a-zA-Z0-9_.:+,/@=-]+',w) and w!='--' for w in plain),'Unsupported options')
    blocked={'iommu','iommu.passthrough','amd_iommu','intel_iommu','iommu.strict','acpi',
             'acpi_no_static_ssdt','initcall_blacklist','initrd','noinitrd','acpi_rsdp'}
    io=[w for w,key in zip(plain,keys(plain)) if key in blocked]
    need(io in ([],['iommu=pt']),'Conflicting IOMMU, ACPI, initrd or initcall policy')
    name=TAG+k+'.cpio'
    title=value('title')+' [HONOR '+VERSION+(' TDX' if tdx else '')+' TEST]'
    options=(TDX+' ' if tdx else '')+('' if io else 'iommu=pt ')+opts
    for key,v in [('title',title),('initrd','/'+name+' '+value('initrd')),('options',options)]:
        idx=fields[key][0];lines[idx]=key+' '+v+'\n'
    return ''.join(lines).encode(),name,('preserved' if io else 'added')

def run(*args):return subprocess.check_output(args,text=True,timeout=15).strip()

def paths(boot,k,ident,tdx=False):
    need(re.fullmatch('[0-9a-f]{32}-'+re.escape(k),ident),'Stock BLS ID mismatch')
    folder=boot/'loader/entries';need(folder.is_dir() and folder.resolve()==folder,'BLS directory')
    source=folder/(ident+'.conf');need(source.is_file() and not source.is_symlink(),'Stock entry unavailable')
    raw=source.read_bytes();entry,name,policy=render(raw,k,tdx)
    return source,raw,boot/name,folder/(TAG+ident+'.conf'),entry,policy

def owned(path,data):
    return not path.is_symlink() and path.resolve()==path and path.is_file() and path.read_bytes()==data

def independent(image,test):
    for other in test.parent.iterdir():
        if other!=test and other.suffix=='.conf':
            need(not other.is_symlink() and other.is_file(),'Unexpected BLS path')
            need(image.name.encode() not in other.read_bytes(),'Another BLS references this archive')

def change(boot,k,ident,stock,action,label,verify,tdx=False):
    source,raw,image,test,entry,policy=paths(boot,k,ident,tdx)
    archive=cpio(build(stock))
    need(sha(archive)==ARCHIVE,'Unexpected archive digest')
    independent(image,test)
    if action=='remove' and owned(test,render(raw,k,True)[0]):
        entry=render(raw,k,True)[0]
    items=[(image,archive),(test,entry)]
    for f,b in items:
        need(not f.is_symlink() and (not f.exists() or owned(f,b)),'Foreign file: '+f.name)
    def undo(pairs):
        for f,b in reversed(pairs):
            if f==image:
                need(not test.exists() and not test.is_symlink(),'Entry remains; preserving archive')
                independent(image,test)
            need(f in (test,image) and f.name.startswith(TAG) and owned(f,b),'Changed target');f.unlink()
    if action=='remove':
        undo([(f,b) for f,b in items if f.exists()]);return
    need(not any(f.exists() for f,b in items),'Entry exists or partial installation')
    print('ACPI: AZAL + SCMD; iommu=pt:',policy,'; kernel:',k,'; initrd:',image.name)
    print('TDX:',TDX if tdx else 'unchanged','; CPIO SHA256:',sha(archive))
    print(next(s for s in entry.decode().splitlines() if s.startswith('title ')))
    if action=='preview':return
    need(action=='install','Bad action');made=[]
    try:
        for f,b in items:
            with tempfile.NamedTemporaryFile(dir=f.parent,prefix='.honor-stage-') as tmp:
                tmp.write(b);tmp.flush();os.fsync(tmp.fileno());os.link(tmp.name,f);made.append((f,b))
            label(f);need(owned(f,b),'Read-back mismatch')
        need(owned(source,raw),'Source changed');verify(test.stem)
        need(all(owned(f,b) for f,b in items),'Installed files changed')
    except BaseException:
        undo(made);raise

def installed(boot,k,ident):
    _,raw,image,test,entry,_=paths(boot,k,ident)
    if not any(p.exists() or p.is_symlink() for p in (image,test)):
        return 'absent'
    if not image.is_symlink() and image.resolve()==image and image.is_file() and sha(image.read_bytes())==ARCHIVE:
        if owned(test,entry):return 'base (matched)'
        if owned(test,render(raw,k,True)[0]):return 'TDX (matched)'
    return 'partial or modified; inspect before boot'

def evidence(log):
    lines=log.splitlines()
    if not any(s.startswith('Linux version ') for s in lines):
        return 'incomplete boot log; unknown'
    errors=lines.count('virt/tdx: TDX not supported by the host platform')
    skipped='initcall tdx_enable blacklisted' in lines
    return f'explicit skip={skipped}; native target errors={errors}'

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=['preview','install','status','remove'],default='preview',nargs='?')
    ap.add_argument('--accept-dma-risk',action='store_true');ap.add_argument('--recovery-tested',action='store_true')
    ap.add_argument('--tdx',action='store_true',help='Skip tdx_enable (preview/install only; AMD only)')
    ap.add_argument('--version',action='version',version=VERSION)
    a=ap.parse_args();os.environ['PATH']='/usr/sbin:/usr/bin'
    need(not a.tdx or a.action in ('preview','install'),'--tdx only for preview/install')
    need(os.geteuid()==0,'Run using sudo /usr/bin/python3 -I -B')
    for key,val in DMI.items():need((Path('/sys/class/dmi/id')/key).read_text().strip()==val,'Wrong '+key)
    k=os.uname().release;live=LIVE.read_bytes();ident=Path('/etc/machine-id').read_text().strip()+'-'+k
    words=Path('/proc/cmdline').read_text().split()
    if a.action=='status':
        print('DSDT:',{STOCK:'stock',PATCHED:'AZAL+SCMD (same AML as v0.3 RC1)'}.get(sha(live),'other'))
        print('Running:',k,'iommu=pt:',words.count('iommu=pt'),'TDX option:',words.count(TDX),
              'blacklist keys:',keys(words).count('initcall_blacklist'))
        print('TDX:',evidence(run('/usr/bin/journalctl','-b','-k','-o','cat','--no-pager')))
        print('Running parameters and AML do not identify the selected menu entry.')
        need(BOOT.is_mount() and BOOT.resolve()==BOOT,'Separate /boot required')
        print('Installed for this kernel:',installed(BOOT,k,ident));return
    need(sha(live)==STOCK and 'initcall_blacklist' not in keys(words),'Boot the original unmodified entry first')
    need(BOOT.is_mount() and BOOT.resolve()==BOOT,'Separate /boot required')
    def defaults():
        env=dict(x.split('=',1) for x in run('/usr/bin/grub2-editenv','-','list').splitlines() if '=' in x)
        need(env.get('saved_entry')==ident and not any(env.get(x) for x in ('next_entry','prev_saved_entry','blsdir','tuned_initrd','tuned_params')),'Check stock default, pending entry and tuned customizations')
        need('id="'+ident+'"' in run('/usr/bin/grubby','--info=DEFAULT').splitlines(),'Default ID mismatch')
        if a.action!='remove':need(not env.get('menu_auto_hide'),'Verify visible GRUB menu first')
    defaults()
    if a.action!='remove':
        secure=Path('/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c').read_bytes()
        need(len(secure)==5 and secure[4]==0,'Secure Boot enabled or unknown; do not lower security')
        need('[none]' in Path('/sys/kernel/security/lockdown').read_text(),'Kernel lockdown: unsupported')
        need(k==KERNEL,'Unsupported kernel')
        need(sha((LIVE.parent/'SSDT13').read_bytes())==SSDT13,'SSDT13 mismatch')
        config=(BOOT/('config-'+k)).read_text().splitlines()
        cpu=Path('/proc/cpuinfo').read_text()
        if a.tdx:
            with Path('/proc/kallsyms').open() as syms:
                check_platform(k,cpu,config,True,syms)
        else:check_platform(k,cpu,config,False)
        need('blscfg' in (BOOT/'grub2/grub.cfg').read_text(),'Classic GRUB BLS required')
        for n in ['vmlinuz-'+k,'initramfs-'+k+'.img']:need((BOOT/n).stat().st_size>0,'Missing boot image')
    if a.action=='install':need(a.accept_dma_risk and a.recovery_tested,'Explicit DMA risk and recovery flags required')
    def verify(test):
        defaults();ids=run('/usr/bin/grubby','--info=ALL').splitlines()
        for name in (ident,test):need(ids.count('id="'+name+'"')==1,'BLS entry not recognized')
    change(BOOT,k,ident,live,a.action,lambda f:run('/usr/bin/restorecon',str(f)),verify,a.tdx)
    print(a.action,'OK; no reboot scheduled')
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,subprocess.SubprocessError) as e:raise SystemExit('STOP: '+str(e))
