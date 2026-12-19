import sys,glob,os
from pypdf import PdfReader
for f in glob.glob('/tmp/ow03/*.pdf'):
    o=f[:-4]+'.txt'
    if os.path.exists(o): continue
    try: open(o,'w').write('\n'.join(p.extract_text() or '' for p in PdfReader(f).pages))
    except Exception as e: print(f,e)
