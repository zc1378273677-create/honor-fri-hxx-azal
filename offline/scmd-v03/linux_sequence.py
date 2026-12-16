from isolated_cycles import method, header, check, P, D
import subprocess as sp, tempfile, hashlib, re, json

def main():
    paths=[D/f'SSDT{i}.dat' for i in range(1,26)]
    with tempfile.TemporaryDirectory() as tmp:
        w=P.__class__(tmp)
        base=sp.run(['cpio','--quiet','-i','--to-stdout','kernel/firmware/acpi/DSDT.aml'],input=(P.parent/'azal-v0.2/fri-hxx-azal-v0.2.cpio').read_bytes(),cwd=w,stdout=sp.PIPE,check=True).stdout
        check(hashlib.sha256(base).hexdigest()=='c9e8ea7e38bd9440cc0f30de61af39bdb8455e64ea6d09b0a698c4e8c020f281','v02')
        a,z,flags=method(base,b'UPHK');s,e,serial=method(base,b'SCMD')
        check(flags==9 and serial==8 and e-s==96 and base.count(b'SCMD')==4,'flags')
        stub=base[:a]+b'\xa4\x00'.ljust(z-a,b'\xa3')+base[z:]
        scope=b'\x10\x12\x5c_SB_\x14\x0bSCMD\x00\x5cZCMD'
        results={}
        for name,raw in [('v03-isolated',stub.replace(b'SCMD',b'ZCMD')+scope),('no-forward',stub.replace(b'SCMD',b'ZCMD')),('v02-isolated',stub),('v03-intact',base.replace(b'SCMD',b'ZCMD')+scope)]:
            check(raw[s:e]==base[s:e],'method changed')
            f=w/'trial.aml';f.write_bytes(header(raw))
            seq='375684';call=r'execute \_SB.PEP._DSM (56 0D E0 11 64 CE CE 47 83 7B 1F 89 8F 9A A4 61) 0 '
            cmd=r'trace method \ZCMD;'+ ';'.join(call+i+' [0]' for i in seq)
            proc=sp.run(['acpiexec','-di','-l','-to','2','-b',cmd,f,*paths],cwd=w,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=24,text=True,errors='replace')
            log=proc.stdout;rows=[]
            for n,part in enumerate(log.split(r'Evaluating \_SB.PEP._DSM')[1:]):
                rows.append(dict(fn=seq[n],returned='returned object' in part,zero=bool(re.search(r'\[Integer\] = 0+\b',part)),timeout='AE_AML_LOOP_TIMEOUT' in part,**{k:part.count('Method Begin [\\'+k+']') for k in ('ZCMD','RCMD','WCMD')}))
            results[name]=dict(code=proc.returncode,rows=rows,diagnostics=[l for l in log.splitlines() if 'AE_' in l or 'Outstanding cache' in l][:10]);print(name,proc.returncode,[(r['fn'],r['zero'],r['timeout'],r['ZCMD'],r['RCMD'],r['WCMD']) for r in rows],results[name]['diagnostics'][:1],flush=True)
        with (P/'linux-sequence.json').open('x') as out:json.dump(results,out,indent=2)
        for name in ['v03-isolated','no-forward']:
            rows=results[name]['rows'];check(len(rows)==6 and all(r['returned'] and r['zero'] and not r['timeout'] and [r['ZCMD'],r['RCMD'],r['WCMD']]==([1,8,8] if name=='v03-isolated' and r['fn']=='7' else [0,0,0]) for r in rows),name)
if __name__=='__main__':main()
