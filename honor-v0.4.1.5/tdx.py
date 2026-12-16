"""Experimental TDX-only BLS sibling for installed HONOR 0.4.1-pre.1."""
import os, re, argparse, subprocess, tempfile, hashlib
from pathlib import Path
K='7.3.8-300.fc45.x86_64'
OPT='initcall_blacklist=tdx_enable'
TITLE='[HONOR 0.4.1.5 TDX TEST]'
IMG='honor-041pre1-'+K+'.cpio'
HASH='f4d47add1e692b863be76b0ed85d9f3dfcfca48f6ceffa4a5a3ba137038a3478'

def need(c,msg):
    if not c:raise ValueError(msg)

def run(*a):return subprocess.check_output(a,text=True,timeout=15).strip()

def render(data):
    lines=data.decode('ascii').split('\n'); fields={}
    for i,line in enumerate(lines):
        if not line.strip() or line.lstrip().startswith('#'):continue
        k,sep,v=line.partition(' ')
        need(sep and k not in fields and k in ('title','version','linux','initrd','options','grub_users','grub_arg','grub_class'),'Unexpected BLS field')
        fields[k]=v.strip()
        if k=='title':
            need(line.endswith('[HONOR 0.4.1-pre.1 TEST]'),'Wrong source')
            lines[i]=line.removesuffix('[HONOR 0.4.1-pre.1 TEST]')+TITLE
        if k=='options':
            need(re.fullmatch(r'root=UUID=[a-fA-F0-9-]{36} ro rootflags=subvol=root rhgb quiet iommu=pt \$tuned_params',v.strip()),'Expected original machine options; no other blacklist allowed')
            lines[i]='options '+OPT+' '+v
    need({'options','title'}<=fields.keys() and fields.get('version')==K and fields.get('linux')=='/vmlinuz-'+K,'Wrong kernel')
    need(fields.get('initrd')=='/'+IMG+' /initramfs-'+K+'.img $tuned_initrd','Unexpected initrd')
    return '\n'.join(lines).encode()

def stage(path,data,mode,verify):
    need(path.name.startswith('honor-0415-') and path.resolve()==path and not path.is_symlink(),'Unexpected path')
    def undo():
        need(path.resolve()==path and path.is_file() and path.read_bytes()==data,'Changed entry; refusing removal')
        path.unlink()
    if mode=='remove':undo();return
    need(not path.exists(),'Already exists')
    if mode=='preview':print('READ ONLY:',path.name,TITLE,OPT);return
    need(mode=='install','Bad mode')
    with tempfile.NamedTemporaryFile(dir=path.parent,prefix='.honor-test-') as f:
        f.write(data);f.flush();os.fsync(f.fileno());os.link(f.name,path)
    try:verify(path)
    except BaseException:undo();raise

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',nargs='?',choices=['preview','install','remove','status'],default='preview');mode=parser.parse_args().mode
    os.environ['PATH']='/usr/sbin:/usr/bin'
    if mode=='status':
        opts=Path('/proc/cmdline').read_text().split()
        print('tdx skip:',opts.count(OPT),'iommu=pt:',opts.count('iommu=pt'))
        log=run('/usr/bin/journalctl','-b','-k','--no-pager','-o','cat')
        for l in log.splitlines():
            if l.startswith(('virt/tdx:', 'iommu: Default domain type:', 'ACPI: DSDT 0x')) or ('tdx_enable' in l and 'command line' not in l.lower()):print(l[:180])
        print('TDX error count:',log.count('virt/tdx: TDX not supported by the host platform'))
        return
    need(os.geteuid()==0,'Use sudo');boot=Path('/boot');folder=boot/'loader/entries'
    need(boot.is_mount() and folder.resolve()==folder and folder.is_dir(),'Unsupported boot layout')
    ident=Path('/etc/machine-id').read_text().strip()+'-'+K
    need(re.fullmatch('[a-f0-9]{32}-'+re.escape(K),ident),'Bad ID')
    old='honor-041pre1-'+ident;new='honor-0415-'+ident
    src=folder/(old+'.conf');need(src.is_file() and not src.is_symlink(),'Install 0.4.1-pre.1 first')
    data=render(src.read_bytes())
    def defaults():
        env=dict(x.split('=',1) for x in run('/usr/bin/grub2-editenv','-','list').splitlines() if '=' in x)
        need(env.get('saved_entry')==ident and not any(env.get(k) for k in ('next_entry','prev_saved_entry','blsdir','tuned_initrd','tuned_params','menu_auto_hide')),'Check default, GRUB menu and tuned settings')
        need('id="'+ident+'"' in run('/usr/bin/grubby','--info=DEFAULT').splitlines(),'Default changed')
    defaults()
    if mode!='remove':
        need(os.uname().release==K and 'AuthenticAMD' in Path('/proc/cpuinfo').read_text(),'Unsupported CPU/kernel')
        for k,v in [('sys_vendor','HONOR'),('product_name','FRI-HXX'),('bios_version','1.15')]:need((Path('/sys/class/dmi/id')/k).read_text().strip()==v,'DMI mismatch')
        need(hashlib.sha256((boot/IMG).read_bytes()).hexdigest()==HASH,'0.4.1 CPIO mismatch')
        need(hashlib.sha256(Path('/sys/firmware/acpi/tables/DSDT').read_bytes()).hexdigest()=='a28d3d4d06ae50014f3a252c1c59fa59b45a21755f80a8bb4b92ec6f5c62b450','Unexpected live DSDT')
        need('CONFIG_KALLSYMS=y' in (boot/('config-'+K)).read_text().splitlines(),'KALLSYMS required')
        with Path('/proc/kallsyms').open() as syms:
            need(any(line.split()[1:]==['t','tdx_enable'] for line in syms),'tdx_enable not verified')
        for n in ['vmlinuz-'+K,'initramfs-'+K+'.img']:need((boot/n).stat().st_size>0,'Missing boot file')
    def verify(path):
        run('/usr/bin/restorecon',str(path));defaults()
        ids=run('/usr/bin/grubby','--info=ALL').splitlines()
        for k in [ident,old,new]:need(ids.count('id="'+k+'"')==1,'Entry verification failed')
    stage(folder/(new+'.conf'),data,mode,verify);print(mode,'OK; no boot scheduled')
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,subprocess.SubprocessError) as e:raise SystemExit('STOP: '+str(e))
