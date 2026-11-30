# usage (from site root): python3 factory/build_lesson.py lesson.json   or   python3 factory/build_lesson.py steps.json <id> <level> <title> [emoji]
# lesson.json: {"id":"f-01","level":"foundation","title":"...","emoji":"📘","prev":null,"next":null,"steps":[...]}
# steps follow the player schema: {"t":"section","h":..} {"t":"learn","h":html,"a":audioId} {"t":"mc","q":html,"opts":[html],"ans":0,"why":"","ex":[..]} ; an end step is appended.
import sys,json,os,html
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d=json.load(open(sys.argv[1],encoding='utf-8'))
if isinstance(d,list):  # bare steps list: meta from extra args id level title
    d={'id':sys.argv[2],'level':sys.argv[3],'title':sys.argv[4],'emoji':sys.argv[5] if len(sys.argv)>5 else '📘','steps':d}
assert d['id'].replace('-','').isalnum()
try:
    _L=json.load(open(R+'/factory/lessons.json',encoding='utf-8')); _ids=[x['id'] for x in _L]
    if d['id'] in _ids:
        _i=_ids.index(d['id'])
        if _i>0 and not d.get('prev'): d['prev']=_ids[_i-1]
        if _i<len(_ids)-1 and not d.get('next'): d['next']=_ids[_i+1]
except Exception: pass
LID='tp-'+d['id']
T=open(R+'/factory/lesson_template.html',encoding='utf-8').read()
st=list(d['steps'])
import re as _re
_V=_re.compile(r'^\s*(?:<[^>]+>)*\s*(?:غلط|صح)\s*[.:،!؟]\s*')
for _x in st:
    if _x.get('t')=='tf':
        if isinstance(_x.get('why'),str): _x['why']=_V.sub('',_x['why'],1)
        if isinstance(_x.get('ex'),list):
            _x['ex']=[(_re.sub(r'^((?:غلط|صح)\s*:\s*)(?:غلط|صح)\s*[.:،!؟]\s*',r'\1',e) if isinstance(e,str) else e) for e in _x['ex']]
for _x in st:
    if _x.get('t')=='end' and _x.get('teaser'): _x['teaser']=_re.sub(r'\s*\((?:<span[^>]*>)?L1-[A-Z]*\d+(?:</span>)?\)','',_x['teaser'])
if not st or st[-1].get('t')!='end': st.append({'t':'end','h':'','teaser':d.get('teaser',''),'extra':''})
for i,x in enumerate(st): x['i']=i
js=json.dumps(st,ensure_ascii=False).replace('</','<\\/')
nav=''
if d.get('prev'): nav+=f'<a class="btn ghost" href="tp-{d["prev"]}.html"><span class="em">→</span> الدرس اللي قبله</a>'
nav+=f'<a class="btn ghost" href="../track-{d["level"]}.html">كل الدروس</a>'
if d.get('next'): nav+=f'<a class="btn ghost" href="tp-{d["next"]}.html">الدرس اللي بعده <span class="em">←</span></a>'
tags=f'<span class="tag">{html.escape(d["level"])}</span>'
H=T.replace('__TITLE__',html.escape(d['title'])).replace('__H1__',html.escape(d['title'])).replace('__EMOJI__',d.get('emoji','📘')).replace('__TAGS__',tags).replace('__LID__',LID).replace('__NAV__',nav)
files=[]
_fp=R+'/factory/lesson_files.json'
if os.path.exists(_fp): files=json.load(open(_fp,encoding='utf-8')).get(d['id'],[])
if files:
    links=' '.join(f'<a download class="pdf-link" href="../pdf/{f["file"]}" rel="noopener">📝 {html.escape(f["label"])}</a>' for f in files)
    H=H.replace('<div class="tags">'+tags+'</div>\n</div>','<div class="tags">'+tags+'</div>\n'+links+'\n</div>',1)
a=H.find('window.STEPS=')+13;b=H.find(';</script>',a);H=H[:a]+js+H[b:]
os.makedirs(R+'/lessons',exist_ok=True); open(f'{R}/lessons/{LID}.html','w',encoding='utf-8').write(H); print('built',LID)
