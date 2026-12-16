"""FRI-HXX 1.15 SCMD RC1. Offline simulator only. No bootable output."""
import re, tempfile, subprocess as sp, hashlib, json, zipfile
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=P.parents[2]
D=ROOT/'acpi-dump'
def digest(b): return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok: raise ValueError(msg)
def header(b,rev):
    v=bytearray(b); v[4:8]=len(v).to_bytes(4,'little');v[24:28]=rev.to_bytes(4,'little');v[9]=(v[9]-sum(v))%256
    return bytes(v)
def trial():
    tables=[D/f'SSDT{i}.dat' for i in range(1,26)]
    ss=[p.read_bytes() for p in tables]
    require(all(x[:4]==b'SSDT' and len(x)==int.from_bytes(x[4:8],'little') and not sum(x)%256 for x in ss),'SSDT checksum')
    require(digest(ss[12])=='94e5e29eeef07fd84502e981038fdd22ace2b804bfd04d2c40ecdd69b7c67674','AOD')
    archive=(ROOT/'offline/azal-v0.2/fri-hxx-azal-v0.2.cpio').read_bytes()
    require(digest(archive)=='c3ed08aa53c55ccb16fd2f705e9b1d2dc964df6330825096eadb4ea71867dcbb','v02 package')
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        base=sp.run(['cpio','--quiet','-i','--to-stdout','kernel/firmware/acpi/DSDT.aml'],cwd=work,input=archive,capture_output=True,check=True).stdout
        require(digest(base)=='c9e8ea7e38bd9440cc0f30de61af39bdb8455e64ea6d09b0a698c4e8c020f281','DSDT')
        hits=lambda x:[m.start() for m in re.finditer(b'SCMD',x)]
        require(hits(base)==[0x5a8,0x5be,0x5d4,0x762] and {i:hits(x) for i,x in enumerate(ss,1) if hits(x)}=={13:[0xcee,0xe60],17:[0x45a,0x133b]},'SCMD references')
        require(all(b'ZCMD' not in x for x in [base,*ss]),'ZCMD collision')
        scope=b'\x10\x12\x5c_SB_\x14\x0bSCMD\x00\x5cZCMD'
        renamed=base.replace(b'SCMD',b'ZCMD');rc=header(renamed+scope,4)
        changes=[i for i,(a,b) in enumerate(zip(base,rc)) if a!=b]
        require(set(changes)==set([4,5,9,24]+hits(base)) and len(scope)==19 and not sum(rc)%256,'unexpected delta')
        require(header(rc[:-19].replace(b'ZCMD',b'SCMD'),3)==base,'reversal')
        require(rc[0x766:0x7c7]==base[0x766:0x7c7] and rc[0x766]==8,'method flags/body')
        report={'input':digest(base),'candidate':digest(rc),'delta_offsets':changes,'size':len(rc),'SSDT_sha256':[digest(x) for x in ss]}
        def sim(data,cmd):
            f=work/'test.aml';f.write_bytes(data)
            r=sp.run(['acpiexec','-di','-l','-to','2','-b',cmd,f,*tables],cwd=work,stdout=sp.PIPE,stderr=sp.STDOUT,check=True,timeout=20,text=True)
            log=r.stdout
            require('26 ACPI AML tables successfully' in log and not any(x in log for x in ('AE_', 'Type mismatch','failed with status','Aborting method')),log[-900:])
            return log
        ns=sim(rc,r'find SCMD;find ZCMD;find AZAL;namespace \_SB.PCI0.GP17.AZAL 2')
        for pattern in [r'\\SCMD\s+RegionField.*AODE',r'\\_SB.SCMD\s+Method.*Len 0005',r'\\ZCMD\s+Method.*Len 0060',r'\\_SB.PCI0.GP17.AZAL Device',r'_ADR Integer.*= 0+6\b']:
            require(re.search(pattern,ns),pattern)
        report['namespace']=[re.sub(r'0x[0-9a-fA-F]{8,}','<addr>',x.strip()) for x in ns.splitlines() if any(y in x for y in ['SCMD','ZCMD','AZAL Device','Outstanding cache'])]
        call=r'execute \_SB.PEP._DSM (56 0D E0 11 64 CE CE 47 83 7B 1F 89 8F 9A A4 61) 0 '
        def sequence(data,seq,positive):
            log=sim(data,r'trace method \ZCMD;'+';'.join(call+i+' [0]' for i in seq))
            portions=log.split(r'Evaluating \_SB.PEP._DSM')[1:];require(len(portions)==len(seq),'short run')
            rows=[]
            for fn,part in zip(seq,portions):
                require('returned object' in part and re.search(r'\[Integer\] = 0+\b',part),'missing return '+fn)
                actual=re.findall(r'Method (Begin|End) \[\\(ZCMD|RCMD|WCMD)\]',part)
                expected=[('Begin','ZCMD')]+[('Begin','RCMD'),('End','RCMD'),('Begin','WCMD'),('End','WCMD')]*8+[('End','ZCMD')] if positive and fn=='7' else []
                require(actual==expected,('call order',fn,actual));rows.append([fn,len(actual)])
            return rows
        report['intact_single_7']=sequence(rc,'7',True)
        def isolated(data):
            start,end=51607,51786
            require(data[start-5:start]==b'UPHK\x09','EC boundary')
            return header(data[:start]+b'\xa4\x00'.ljust(end-start,b'\xa3')+data[end:],4)
        report['isolated_two_cycles']=sequence(isolated(rc),'375684'*2,True)
        report['negative_no_forward']=sequence(isolated(renamed),'375684',False)
        wmi=sim(rc,r'execute \AOD.WMAA 0 5 (11 22 33 44 55 66 77 88);evaluate \SCMD;evaluate \SCMI')
        require([int(x,16) for x in re.findall(r'\[Integer\] = ([0-9a-fA-F]+)',wmi)]==[0x88776655,0x44332211],'field routing')
        report['simulated_wmi']='two fields matched; no firmware command issued on host'
        print(json.dumps({k:v for k,v in report.items() if k!='SSDT_sha256'},indent=1))
        return report
if __name__=='__main__':
    report=trial()
    print(json.dumps(report))
