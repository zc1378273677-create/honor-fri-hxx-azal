"""Offline only; simulated operation regions, no boot artifacts."""
import subprocess as sp, tempfile, re, json, hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
D=P.parents[1]/'acpi-dump'
def header(b):
 x=bytearray(b);x[4:8]=len(x).to_bytes(4,'little');x[9]=(x[9]-sum(x))%256;return bytes(x)
def main():
 stock=(D/'dsdt.dat').read_bytes()
 tables=[D/f'SSDT{i}.dat' for i in range(1,26)]
 with tempfile.TemporaryDirectory() as temp:
  w=Path(temp)
  base=sp.run(['cpio','--quiet','-i','--to-stdout','kernel/firmware/acpi/DSDT.aml'],input=(P.parent/'azal-v0.2/fri-hxx-azal-v0.2.cpio').read_bytes(),cwd=w,stdout=sp.PIPE,check=True).stdout
  if hashlib.sha256(base).hexdigest()!='c9e8ea7e38bd9440cc0f30de61af39bdb8455e64ea6d09b0a698c4e8c020f281' or base[36:-31]!=stock[36:] or base.count(b'SCMD')!=4:raise ValueError('input')
  renamed=base.replace(b'SCMD',b'ZCMD');scope=b'\x10\x12\x5c_SB_\x14\x0bSCMD\x00\x5cZCMD'
  variants={'stock':stock,'v02':base,'rename':header(renamed),'v03':header(renamed+scope)}
  def run(pair):
   label,seq=pair
   with tempfile.TemporaryDirectory(dir=w) as work:
    f=Path(work)/'dsdt.aml';f.write_bytes(variants[label])
    dsm=r'execute \_SB.PEP._DSM (56 0D E0 11 64 CE CE 47 83 7B 1F 89 8F 9A A4 61) 0 '
    cmd=';'.join((r'execute \_SB.PCI0.LPC0.EC0.UPHK '+v if seq.startswith('ec') else dsm+v+' [0]') for v in seq.removeprefix('ec'))
    try:
     r=sp.run(['acpiexec','-di','-l','-to','2','-b',cmd,f,*tables],cwd=work,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,errors='replace',timeout=14)
    except sp.TimeoutExpired:return {'case':pair,'status':'process timeout'}
    lines=r.stdout.splitlines()
    evidence=[re.sub(r'0x[0-9a-fA-F]{8,}','<address>',s.strip()) for s in lines if any(x in s for x in ['Evaluating ','Evaluation of','Aborting method','failed with','[Integer]','Exception','signal','Signal','Segmentation','Fault','tables successfully'])]
    res={'case':pair,'status':r.returncode,'returns':r.stdout.count('returned object'),'wobe_timeout':any('WOBE' in l and 'AE_AML_LOOP_TIMEOUT' in l for l in lines),'evidence':evidence,'last':lines[-2:] if not any('Evaluation of' in x for x in lines) else []}
    return res
  cases=[(a,s) for a in variants for s in ('787','ec787')]+[('v03','77'),('v03','87'),('v03','ec77')]
  with ThreadPoolExecutor(4) as ex: results=list(ex.map(run,cases))
  for r in results:print(r['case'],r['status'],r.get('returns'),r.get('wobe_timeout'),r.get('last'),r.get('evidence',[])[:4])
  with (P/'cycle-evidence.json').open('x') as f:json.dump(results,f,indent=2)
if __name__=='__main__':main()
