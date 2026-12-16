"""Offline ACPICA experiment. No real EC, no persistent AML."""
from pathlib import Path
import hashlib, re, tempfile, subprocess as sp, json
P=Path(__file__).resolve().parent
D=P.parents[1]/'acpi-dump'
def check(b,why):
    if not b: raise ValueError(why)
def header(b):
    x=bytearray(b);x[4:8]=len(x).to_bytes(4,'little');x[9]=(x[9]-sum(x))%256;return bytes(x)
def method(b,name):
    found=[]
    for m in re.finditer(name,b):
        for size in range(1,5):
            o=m.start()-size
            if b[o-1]!=0x14 or b[o]>>6!=size-1:continue
            length=b[o]&63 if size==1 else (b[o]&15)+(int.from_bytes(b[o+1:m.start()],'little')<<4)
            if m.end()+1<o+length<=len(b):found.append((m.end()+1,o+length,b[m.end()]))
    check(len(found)==1,(name,found));return found[0]
def main():
    paths=[D/f'SSDT{i}.dat' for i in range(1,26)]
    tables=[p.read_bytes() for p in paths]
    check(all(sum(b)%256==0 and len(b)==int.from_bytes(b[4:8],'little') for b in tables),'tables')
    check(tables[16][0x1339:0x1343]==b'\x0a\x07SCMDMP80','caller')
    with tempfile.TemporaryDirectory() as tmp:
        w=Path(tmp)
        data=(P.parent/'azal-v0.2/fri-hxx-azal-v0.2.cpio').read_bytes()
        base=sp.run(['cpio','--quiet','-i','--to-stdout','kernel/firmware/acpi/DSDT.aml'],input=data,cwd=w,stdout=sp.PIPE,check=True).stdout
        check(hashlib.sha256(base).hexdigest()=='c9e8ea7e38bd9440cc0f30de61af39bdb8455e64ea6d09b0a698c4e8c020f281','v02')
        a,z,flags=method(base,b'UPHK');s,e,serial=method(base,b'SCMD');print('UPHK',a,z,flags,'SCMD',s,e,serial)
        check(flags&7==1 and serial==8 and e-s==96 and base.count(b'SCMD')==4,'flags')
        # Only the simulated EC call is stubbed. Preserve argument count, flags and offsets.
        stub=base[:a]+b'\xa4\x00'.ljust(z-a,b'\xa3')+base[z:]
        scope=b'\x10\x12\x5c_SB_\x14\x0bSCMD\x00\x5cZCMD'
        cases={}
        for label,b in [('isolated',stub),('intact',base)]:
            for redirect in [True,False]:
                if not redirect and label=='intact':continue
                raw=header(b.replace(b'SCMD',b'ZCMD')+(scope if redirect else b''))
                check(raw[s:e]==base[s:e] and raw[s-1]==8,'serialized body')
                f=w/'trial.aml';f.write_bytes(raw)
                seq='7878' if label=='isolated' else '78'
                call=r'execute \_SB.PEP._DSM (56 0D E0 11 64 CE CE 47 83 7B 1F 89 8F 9A A4 61) 0 '
                cmd=r'trace method \ZCMD;'+ ';'.join(call+i+' [0]' for i in seq)
                log=sp.run(['acpiexec','-di','-l','-to','2','-b',cmd,f,*paths],cwd=w,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=18,check=True,text=True).stdout
                check('26 ACPI AML tables successfully' in log,'load')
                rows=[]
                for n,part in enumerate(log.split(r'Evaluating \_SB.PEP._DSM')[1:]):
                    rows.append(dict(fn=seq[n],returned='returned object' in part,zero=bool(re.search(r'\[Integer\] = 0+\b',part)),timeout='AE_AML_LOOP_TIMEOUT' in part,**{k:part.count('Method Begin [\\'+k+']') for k in ['ZCMD','RCMD','WCMD']}))
                key=label+('-forward' if redirect else '-no-forward');cases[key]=rows;print(key,rows)
                if not rows: print(log[-350:])
        ok=True
        for name,rows in cases.items():
            if name.startswith('isolated'):
                ok &= len(rows)==4 and all(r['returned'] and r['zero'] and not r['timeout'] and [r[k] for k in ('ZCMD','RCMD','WCMD')]==([1,8,8] if r['fn']=='7' and name=='isolated-forward' else [0,0,0]) for r in rows)
        print('isolated assertions',ok)
        result=dict(UPHK_body=[a,z],original_flags=serial,forward_flags=0,isolated_pass=ok,cases=cases)
        print(json.dumps(result,ensure_ascii=False,indent=2),file=open(P/'isolated-report.json','x'))
if __name__=='__main__':main()
