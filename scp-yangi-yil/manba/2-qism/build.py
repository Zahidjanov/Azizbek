import re
s=open('../w/scene.js').read();s=s.replace("[900,'latin-ext']]","[900,'latin-ext'],[900,'cyrillic']]").replace("f=='latin'?'U+0000-00FF,U+2000-206F':","f=='latin'?'U+0000-00FF,U+2000-206F':f=='cyrillic'?'U+0400-045F':");i=s.index('// 0-1 mask cell');j=s.index('sh_.sort(')
pre,mid,post=s[:i],s[i:j],s[j:]
def grab(n):
    k=mid.index('const '+n+'=');e=mid.index('\nshot(',k);return mid[k:e]
keep='\n'.join([grab('cell'),grab('corr'),grab('SIT'),grab('redcor'),grab('mob')])
a,b=open('new.js').read().split('//SNIP')
open('scene.js','w').write(pre+a+keep+b+post)
