"""Build and verify just the iFruit home label layout, with the PC layout's own offsets."""
from pathlib import Path
import zlib, sys, hashlib, subprocess
here=Path(__file__).resolve().parent
base=here.parent
import rbftree as r
slot=0x11f54000
length=4032
orig='4863eb38a65bcbc4f1d3e02a2106e0412aec657b199f0bb840dd4a5db4058bbd'
def child(n,name,i=0):
    return [x for x in n[3] if x[0]=='S' and x[1]==name][i]
def named(nodes):
    for node in nodes:
        if node[0]!='S':continue
        for c in node[3]:
            if c[0]=='S' and c[1]=='Name' and c[3] and c[3][0][0]=='B':
                yield c[3][0][1].rstrip(b'\0').decode('latin1'),node
        yield from named(node[3])
def parse(blob):
    stream=zlib.decompressobj()
    raw=stream.decompress(blob)
    assert stream.eof and not stream.unused_data and len(blob)==length and len(raw)==27806
    top,tree=r.parse(raw)
    assert r.serialize(top,tree)==raw
    return top,tree,raw
def edited(blob):
    top,tree,raw=parse(blob)
    assert hashlib.sha256(raw).hexdigest()==orig
    ns=dict(named(tree))
    grid=ns['GRD_AppName']
    bg=ns['RECT_AppNameBG']
    assert child(child(grid,'Children'),'Item',0) is bg
    assert child(child(grid,'Children'),'Item',1) is ns['TXT_AppName']
    assert b'UiHomeScreenApp._showAppName\0' in raw
    assert raw.count(b'RECT_AppNameBG')==1
    # Keep height, text, style and page controls. Reserve at least 256 units
    # for the caption so a delayed/blank pass can't collapse to just the endcaps.
    center=child(child(child(grid,'SpecializedLayoutParams'),'columns'),'Item',1)
    assert child(center,'type')[3][0][1]==b'SIZING_TYPE_AUTO\0'
    center[3].insert(0,r.AD('minSize',256.))
    # Reclaim exactly 10 bytes from the unreferenced decorative child ID.
    # Neither the text binding nor the named grid changes.
    child(bg,'Name')[3][0]=r.STR('Pill')
    output=r.serialize(top,tree)
    assert len(output)==len(raw) and output!=raw
    assert r.parse(output)==(top,tree)
    return output
def live():
    with open(base/'data.rpf','rb') as f:
        f.seek(slot)
        return f.read(length)
def build():
    before=live()
    if hashlib.sha256(before).hexdigest()!='06ca782cf332ea8410d00d184022af098d4f978bd9b5a04ec80142401b546add':
        raise SystemExit('Build requires the original supported home layout. Restore your backup first.')
    raw=edited(before)
    encoder=here/'streams.cjs'
    cmd="const fs=require('fs');process.stdout.write(require(process.argv[1]).compress(fs.readFileSync(0),[0,4032,27806]))"
    packed=subprocess.run(['node','-e',cmd,str(encoder)],input=raw,stdout=subprocess.PIPE,check=True).stdout
    if hashlib.sha256(packed).hexdigest()!='819eedcf00893b4370422e6b5be42bebcc09f6120212ebe4b687f6e70a43a6fd':
        raise SystemExit('Compressed layout differs from expected output. Check Node.js and 7-Zip versions.')
    assert parse(packed)[2]==raw
    for name,data in [('original.zlib',before),('label.zlib',packed)]:
        path=here/name
        if path.exists():assert path.read_bytes()==data
        else:
            with path.open('xb') as f:f.write(data)
        print(name,hashlib.sha256(data).hexdigest())
def verify():
    before=(here/'original.zlib').read_bytes()
    after=(here/'label.zlib').read_bytes()
    assert live()==after
    assert parse(after)[2]==edited(before)
    print('Installed layout verified. 4032 compressed bytes, 27806 decoded. Original text, focus, app grid, and pager intact.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run Python without optimization so validation stays enabled.')
    if sys.argv[1:]==['build']:build()
    elif sys.argv[1:]==['verify']:verify()
    else:raise SystemExit('Use build or verify')
