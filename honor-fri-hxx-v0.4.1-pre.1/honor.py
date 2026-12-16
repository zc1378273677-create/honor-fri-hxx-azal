"""HONOR FRI-HXX Fedora experimental boot profile. Python 3.10+."""
from pathlib import Path
import argparse, hashlib, os, re, subprocess, tempfile

VERSION='0.4.1-pre.1'
STOCK='55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287'
PATCHED='a28d3d4d06ae50014f3a252c1c59fa59b45a21755f80a8bb4b92ec6f5c62b450'
DMI={'sys_vendor':'HONOR','product_name':'FRI-HXX','board_name':'FRI-HXX-PCB','bios_version':'1.15'}
TAG='honor-041pre1-'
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

def render(raw,k):
    need(re.fullmatch(r'[0-9][\w.+-]*\.fc45\.x86_64',k),'Only Fedora 45 x86_64 classic kernel')
    text=raw.decode(); fields={}; lines=text.splitlines(keepends=True)
    for i,line in enumerate(lines):
        if not line.strip() or line.lstrip().startswith('#'):continue
        key,sep,val=line.strip().partition(' ')
        need(sep and key not in fields and key in ('title','version','linux','initrd','options','grub_users','grub_arg','grub_class','sort-key','machine-id'),'Unsupported or repeated BLS field')
        fields[key]=(i,val.strip())
    def value(key):return fields.get(key,(-1,''))[1]
    need(value('version')==k and value('linux')=='/vmlinuz-'+k and value('title').startswith('Fedora ') and 'TEST]' not in value('title'),'Not an original Fedora entry')
    init=value('initrd').split(); image='/initramfs-'+k+'.img'
    need(init in ([image],[image,'$tuned_initrd']),'Unexpected initrd chain; no stacking')
    opts=value('options'); words=opts.split()
    need(any(t.startswith('root=') for t in words) and not any(c in opts for c in '\n\r;\'"`\\#') and '$' not in opts.removesuffix('$tuned_params') and '--' not in words,'Unsupported options')
    io=[w for w in words if w.lower().split('=')[0].replace('-','_') in ('iommu','iommu.passthrough','amd_iommu','intel_iommu','iommu.strict','acpi','acpi_no_static_ssdt')]
    need(io in ([],['iommu=pt']),'Existing conflicting, duplicate or unsupported IOMMU/ACPI policy')
    name=TAG+k+'.cpio'
    for key,v in [('title',value('title')+' [HONOR '+VERSION+' TEST]'),('initrd','/'+name+' '+value('initrd')),('options',opts if io else 'iommu=pt '+opts)]:
        idx=fields[key][0];lines[idx]=key+' '+v+'\n'
    return ''.join(lines).encode(),name,('preserved' if io else 'added')

def run(*args):return subprocess.check_output(args,text=True,timeout=15).strip()

def paths(boot,k,ident):
    need(re.fullmatch('[0-9a-f]{32}-'+re.escape(k),ident),'Stock BLS ID mismatch')
    folder=boot/'loader/entries';need(folder.is_dir() and folder.resolve()==folder,'BLS directory')
    source=folder/(ident+'.conf');need(source.is_file() and not source.is_symlink(),'Stock entry unavailable')
    raw=source.read_bytes();entry,name,policy=render(raw,k)
    return source,raw,boot/name,folder/(TAG+ident+'.conf'),entry,policy

def owned(path,data):
    return not path.is_symlink() and path.resolve()==path and path.is_file() and path.read_bytes()==data

def change(boot,k,ident,stock,action,label,verify):
    source,raw,image,test,entry,policy=paths(boot,k,ident)
    items=[(image,cpio(build(stock))),(test,entry)]
    for f,b in items:
        need(not f.is_symlink() and (not f.exists() or owned(f,b)),'Foreign file: '+f.name)
    def undo(pairs):
        for f,b in reversed(pairs):
            need(f in (test,image) and f.name.startswith(TAG) and owned(f,b),'Changed target');f.unlink()
    if action=='remove':
        undo([(f,b) for f,b in items if f.exists()]);return
    need(not any(f.exists() for f,b in items),'Entry exists or partial installation')
    print('ACPI: AZAL + SCMD; iommu=pt:',policy,'; kernel:',k,'; initrd:',image.name)
    if action=='preview':return
    need(action=='install','Bad action');made=[]
    try:
        for f,b in items:
            with tempfile.NamedTemporaryFile(dir=f.parent,prefix='.honor-stage-') as tmp:
                tmp.write(b);tmp.flush();os.fsync(tmp.fileno());os.link(tmp.name,f);made.append((f,b))
            label(f);need(owned(f,b),'Read-back mismatch')
        need(owned(source,raw),'Source changed');verify(test.stem)
    except BaseException:
        undo(made);raise

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=['preview','install','status','remove'],default='preview',nargs='?')
    ap.add_argument('--accept-dma-risk',action='store_true');ap.add_argument('--recovery-tested',action='store_true')
    a=ap.parse_args();os.environ['PATH']='/usr/sbin:/usr/bin'
    need(os.geteuid()==0,'Run using sudo /usr/bin/python3 -I -B')
    for key,val in DMI.items():need((Path('/sys/class/dmi/id')/key).read_text().strip()==val,'Wrong '+key)
    k=os.uname().release;live=LIVE.read_bytes();ident=Path('/etc/machine-id').read_text().strip()+'-'+k
    if a.action=='status':
        print('DSDT:',{STOCK:'stock',PATCHED:'AZAL+SCMD (same AML as v0.3 RC1)'}.get(sha(live),'other'))
        print('iommu=pt occurrences:',Path('/proc/cmdline').read_text().split().count('iommu=pt'))
        print('ACPI + parameter alone cannot distinguish RC1 from this profile.');return
    need(BOOT.is_mount() and BOOT.resolve()==BOOT,'Separate /boot required')
    def defaults():
        env=dict(x.split('=',1) for x in run('/usr/bin/grub2-editenv','-','list').splitlines() if '=' in x)
        need(env.get('saved_entry')==ident and not any(env.get(x) for x in ('next_entry','prev_saved_entry','blsdir','tuned_initrd','tuned_params')),'Check stock default, pending entry and tuned customizations')
        need('id="'+ident+'"' in run('/usr/bin/grubby','--info=DEFAULT').splitlines(),'Default ID mismatch')
        if a.action!='remove':need(not env.get('menu_auto_hide'),'Verify visible GRUB menu first')
    defaults()
    if a.action!='remove':
        need('[none]' in Path('/sys/kernel/security/lockdown').read_text(),'Kernel lockdown: unsupported')
        need('CONFIG_ACPI_TABLE_UPGRADE=y' in (BOOT/('config-'+k)).read_text().splitlines(),'Kernel missing ACPI override')
        need('blscfg' in (BOOT/'grub2/grub.cfg').read_text(),'Classic GRUB BLS required')
        for n in ['vmlinuz-'+k,'initramfs-'+k+'.img']:need((BOOT/n).stat().st_size>0,'Missing boot image')
    if a.action=='install':need(a.accept_dma_risk and a.recovery_tested,'Explicit DMA risk and recovery flags required')
    def verify(test):
        defaults();ids=run('/usr/bin/grubby','--info=ALL').splitlines()
        for name in (ident,test):need(ids.count('id="'+name+'"')==1,'BLS entry not recognized')
    change(BOOT,k,ident,live,a.action,lambda f:run('/usr/bin/restorecon',str(f)),verify)
    print(a.action,'OK; no reboot scheduled')
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,subprocess.SubprocessError) as e:raise SystemExit('STOP: '+str(e))
