s=open('../w/scene.js').read();s=s.replace("[900,'latin-ext']]","[900,'latin-ext'],[900,'cyrillic']]").replace("f=='latin'?'U+0000-00FF,U+2000-206F':","f=='latin'?'U+0000-00FF,U+2000-206F':f=='cyrillic'?'U+0400-045F':")
i=s.index('// 0-1 mask cell');j=s.index('sh_.sort(');pre,mid,post=s[:i],s[i:j],s[j:]
p2a,p2b=open('../w2/new.js').read().split('//SNIP')
def grab(m,n):
    k=m.index('const '+n+'=');e=m.index('\nshot(',k);return m[k:e]
keep=[grab(mid,n) for n in('cell','corr','SIT','redcor','mob','party')]+[grab(p2b,n) for n in('can','vau','dawn')]
k=p2b.index('const wave=');keep.append(p2b[k:p2b.index('// 0-1 hook')])
a,b=open('new.js').read().split('//SNIP')
open('scene.js','w').write(pre+p2a+a+'\n'.join(keep)+b+post)
