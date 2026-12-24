"""Locate UI layout references in the two local game data sets, read-only."""
import mmap,sys,re,zlib,collections
from pathlib import Path
base=Path(__file__).resolve().parent
terms=re.compile(rb"(?i)([A-Z_0-9.]{0,50}(?:appname|phone_app_name|homescreen|app_name_background|_showappname|pageList|pagination_indicator|focusedapplabel|phone_app_pip)[A-Z_.0-9]{0,42})")
def scan(file):
 with open(file,'rb') as fh,mmap.mmap(fh.fileno(),0,access=mmap.ACCESS_READ) as mm:
  n=0
  for m in re.finditer(rb'x[\x01\x5e\x9c\xda]',mm):
   offset=m.start()
   if offset%16:continue
   try:
    dec=zlib.decompressobj()
    raw=dec.decompress(mm[offset:offset+512],16)
    if not raw.startswith(b'RBF0'):continue
    n+=1
    raw=zlib.decompressobj().decompress(mm[offset:offset+300000],2000000)
   except zlib.error:continue
   hits=sorted(set(t.decode('ascii') for t in terms.findall(raw)))
   if hits: print(file,hex(offset),len(raw),', '.join(hits)[:500])
  print(n,"RBF0 layouts")
if __name__=="__main__":
 for f in sys.argv[1:]:scan(f)
