# a practice unit is published only when every lesson of its unit is published
import json,re,os,glob
def load_practice(R):
    P=json.load(open(R+'/factory/practice.json',encoding='utf-8'))
    have={int(x['id'].split('-')[1]) for x in json.load(open(R+'/factory/lessons.json',encoding='utf-8')) if x['id'].startswith('f-')}
    out=[]
    for u in P:
        need=set()
        for a,b in re.findall(r'(\d+)(?:-(\d+))?',u['sub']):
            need|=set(range(int(a),int(b or a)+1))
        if need<=have: out.append(u)
    keep={u['id'] for u in out}
    for f in glob.glob(R+'/practice-p-*.html')+glob.glob(R+'/lessons/tp-p-*.html'):
        if re.search(r'(p-\d+)\.html$',f).group(1) not in keep: os.remove(f)
    return out
