"""Offline only. Compare stock and AZAL DSDT using stock SSDTs. No boot artifacts."""
from pathlib import Path
from hashlib import sha256
import subprocess as sp,tempfile,re
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'acpi-dump'

def check(ok,why):
    if not ok:raise ValueError(why)

def hdr(b):
    b=bytearray(b);b[4:8]=len(b).to_bytes(4,'little');b[9]=(b[9]-sum(b))%256
    return bytes(b)

def trial():
    tables=[D/f'SSDT{i}.dat' for i in range(1,26)]
    stock=(D/'dsdt.dat').read_bytes()
    check(sha256(stock).hexdigest()=='55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287','DSDT')
    data=[x.read_bytes() for x in tables]
    check(all(sum(b)%256==0 and len(b)==int.from_bytes(b[4:8],'little') for b in data),'SSDT checksum')
    check(not any(b'ZCMD' in x or b'ZCHK' in x for x in [stock,*data]),'collision')
    check([m.start() for m in re.finditer(b'SCMD',stock)]==[0x5a8,0x5be,0x5d4,0x762],'refs')
    check(data[16][0x1339:0x1343]==b'\x0a\x07SCMDMP80','SSDT17 call')
    with tempfile.TemporaryDirectory() as tmp:
        w=Path(tmp)
        cpio=(ROOT/'offline/azal-v0.2/fri-hxx-azal-v0.2.cpio').read_bytes()
        azal=sp.run(['cpio','--quiet','-i','--to-stdout','kernel/firmware/acpi/DSDT.aml'],input=cpio,cwd=w,capture_output=True,check=True).stdout
        check(sha256(azal).hexdigest()=='c9e8ea7e38bd9440cc0f30de61af39bdb8455e64ea6d09b0a698c4e8c020f281','AZAL')
        def run(label,b,commands,extra=()):
            f=w/(label+'.aml');f.write_bytes(b)
            log=sp.run(['acpiexec','-di','-l','-b',commands,f,*tables,*extra],cwd=w,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=20,text=True,check=True).stdout
            lines=[re.sub(r'0x[0-9a-fA-F]{8,}','<addr>',s.strip()) for s in log.splitlines() if any(k in s for k in ('SCMD','ZCMD','ZCHK','AZAL','PEP_','AE_','Exception','Warning','Error','tables successfully','[Integer]','failed'))]
            print(label,*lines,sep='\n');return log
        # Method SCMD in _SB delegates to renamed root method. No physical I/O in this test.
        # Recalculate package sizes from the actual byte sequences.
        def pkg(op,body):
            check(len(body)<63,'pkg length');return bytes([op,len(body)+1])+body
        scope=pkg(0x10,b'\x5c_SB_'+pkg(0x14,b'SCMD\x00\x5cZCMD'))
        for label,b in [('stock',stock),('azal',azal)]:
            variant=hdr(b.replace(b'SCMD',b'ZCMD')+scope)
            check(hdr(variant[:-len(scope)].replace(b'ZCMD',b'SCMD'))==b,'reverse')
            log=run(label,variant,'find SCMD;find ZCMD;find AZAL;find PEP_;find _DSM')
            print('PEP paths:',[l.strip()[:60] for l in log.splitlines() if 'PEP' in l][:5])
            # Test only ObjectType of an unqualified name inside PEP via extra inert diagnostic method.
            probe=pkg(0x10,b'\x5c\x2e_SB_PEP_'+pkg(0x14,b'ZCHK\x00\xa4\x8eSCMD'))
            h=bytearray(data[16][:36]);h[16:24]=b'ZTEST   ';t=w/'probe.aml';t.write_bytes(hdr(h+probe))
            for mode,raw in [('no-shadow',hdr(b.replace(b'SCMD',b'ZCMD'))),('shadow',variant)]:
                run(label+'-'+mode,raw,r'find ZCHK;execute \_SB.PEP.ZCHK',[t])
if __name__=='__main__':trial()
