python3 - <<'P'
import re
s=open('/home/claude/affut/index.html').read()
b=re.findall(r'<script(?![^>]*src)[^>]*>(.*?)</script>',s,re.S)
open('/tmp/app.js','w').write('\n'.join(b))
P
node --check /tmp/app.js && echo JS ok
