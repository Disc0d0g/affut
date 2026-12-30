import re
def fr(t):
    t=re.sub(r' :(?=\s|$|<)','\u00a0:',t)
    t=re.sub(r' ([;?!])','\u202f\\1',t)
    return t.replace('« ','«\u00a0').replace(' »','\u00a0»')
F='/home/claude/affut/index.html'
class Doc:
    def __init__(s,f=F): s.f=f; s.t=open(f).read()
    @staticmethod
    def nz(x): return x.replace('\u00a0',' ').replace('\u202f',' ')
    def R(s,a,b,n=1):
        a=s.nz(a); z=s.nz(s.t); c=z.count(a)
        assert c==n,(c,a[:160])
        out=[];i=0
        while True:
            j=z.find(a,i)
            if j<0: break
            out.append(s.t[i:j]);out.append(b);i=j+len(a)
        out.append(s.t[i:]);s.t=''.join(out)
    def cut(s,a,b,new):
        z=s.nz(s.t);a=s.nz(a);b=s.nz(b)
        assert z.count(a)==1,(z.count(a),a[:120]); i=z.index(a); j=z.index(b,i); s.t=s.t[:i]+new+s.t[j:]
    def save(s): open(s.f,'w').write(s.t)
