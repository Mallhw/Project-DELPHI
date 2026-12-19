import sys,re
for i in sys.argv[2:]:
    t=re.sub(r'[ \t]+',' ',open('/tmp/ow03/%s.txt'%i,errors='ignore').read())
    k=t.lower().find('abstract'); k=k if 0<=k<6000 else 0
    print('\n####',i,re.sub(r'\n+',' ',t[k:k+int(sys.argv[1])]))
    print(' LINKS',sorted(set(re.findall(r'(?:github\.com|huggingface\.co|zenodo\.org|doi\.org/10\.5281)[^\s,)]*',t)))[:8])
