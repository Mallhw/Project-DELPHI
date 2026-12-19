import sys,re
t=re.sub(r'\s+',' ',open('/tmp/ow03/%s.txt'%sys.argv[1],errors='ignore').read())
w=int(sys.argv[2]); last=-9999
for m in re.finditer(sys.argv[3],t,re.I):
    if m.start()<last+w: continue
    last=m.start(); print('>>',t[max(0,last-w//2):last+w]); 
