# Writes /tmp/DIS.json: the trait classes of the drop-down menu (name, colour, section) read from web/index.html.
import json
h=open('/home/claude/wheatnhr-atlas/web/index.html',encoding='utf-8').read()
i=h.find('const DIS=')+len('const DIS='); dep=0; j=i
while True:
    ch=h[j]
    if ch=='[': dep+=1
    elif ch==']':
        dep-=1
        if dep==0: break
    j+=1
json.dump(json.loads(h[i:j+1]),open('/tmp/DIS.json','w'))
