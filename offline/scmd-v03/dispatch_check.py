"""Offline ACPICA simulation only, emulated regions. No boot output."""
from pathlib import Path
from hashlib import sha256
import re, subprocess as sp, tempfile
P=Path(__file__).resolve().parent
D=P.parents[1]/'acpi-dump'
def hdr(data):
 b=bytearray(data);b[4:8]=len(b).to_bytes(4,'little');b[9]=(b[9]-sum(b))%256;return bytes(b)
def pkg(op,b):
 if len(b)>=63:raise ValueError('pkg')
 return bytes([op,len(b)+1])+b
def need(cond):
 if not cond:raise ValueError('Unexpected firmware input')
def main():
 tables=[D/f'SSDT{i}.dat' for i in range(1,26)]
 ss=[f.read_bytes() for f in tables];need(all(sum(x)%256==0 for x in ss))
 need(ss[16][0x1339:0x1343]==b'\x0a\x07SCMDMP80' and ss[12][0xe60:0xe64]==b'SCMD')
 archive=(P.parent/'azal-v0.2/fri-hxx-azal-v0.2.cpio').read_bytes()
 need(sha256(archive).hexdigest()=='c3ed08aa53c55ccb16fd2f705e9b1d2dc964df6330825096eadb4ea71867dcbb')
 with tempfile.TemporaryDirectory() as tmp:
  w=Path(tmp);b=sp.run(['cpio','--quiet','-i','--to-stdout','kernel/firmware/acpi/DSDT.aml'],input=archive,cwd=w,capture_output=True,check=True).stdout
  need(sha256(b).hexdigest()=='c9e8ea7e38bd9440cc0f30de61af39bdb8455e64ea6d09b0a698c4e8c020f281')
  need(all(b'ZCNT' not in x and b'ZCMD' not in x for x in [b,*ss]))
  need([m.start() for m in re.finditer(b'SCMD',b)]==[0x5a8,0x5be,0x5d4,0x762]);need(b[0x75f:0x767]==b'\x14\x47\x06SCMD\x08')
  scope=pkg(0x10,b'\x5c_SB_'+pkg(0x14,b'SCMD\x00\x5cZCMD'))
  base=b.replace(b'SCMD',b'ZCMD');candidate=hdr(base+scope)
  need(hdr(candidate[:-len(scope)].replace(b'ZCMD',b'SCMD'))==b)
  # In diagnostic copies only, substitute a counter for the 96-byte body, preserving method flags.
  marker=b'\x75\x5cZCNT'.ljust(96,b'\xa3')
  tagged=base[:0x767]+marker+base[0x7c7:]+b'\x08ZCNT\x00'
  dsm=r'execute \_SB.PEP._DSM (56 0D E0 11 64 CE CE 47 83 7B 1F 89 8F 9A A4 61) 0 7 [0]'
  wmi=r'execute \AOD.AM05 (11 22 33 44 55 66 77 88);evaluate \SCMD;evaluate \SCMI'
  cases=[('negative',hdr(tagged),dsm+r';evaluate \ZCNT'),('forward',hdr(tagged+scope),dsm+r';evaluate \ZCNT;'+dsm+r';evaluate \ZCNT'),('wmi',candidate,wmi),('real-body',candidate,r'trace method \ZCMD once;'+dsm),('wmi-dispatch',candidate,r'execute \AOD.WMAA 0 5 (11 22 33 44 55 66 77 88);evaluate \SCMD;evaluate \SCMI')]
  result={}
  for label,raw,cmd in cases:
   path=w/'dsdt.aml';path.write_bytes(raw)
   run=sp.run(['acpiexec','-di','-l','-to','2','-b',cmd,path,*tables],cwd=w,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=15,text=True,errors='replace');log=run.stdout
   msg=[s.strip() for s in log.splitlines() if any(k in s for k in ('Evaluating','[Integer]','AE_','failed','ZCMD','Exception','Warning','Error','tables successfully','returned object','Method Begin','Method End'))]
   print(label,run.returncode,'\n'+'\n'.join(msg[:20])[:1200]);(P/(label+'.sim.log')).write_text(log)
   need(run.returncode==0 and '26 ACPI AML tables successfully' in log)
   result[label]=[int(v,16) for v in re.findall(r'\[Integer\] = ([A-Fa-f0-9]+)',log)]
  print(result)
if __name__=='__main__':main()
