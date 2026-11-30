# Adab-identical support pages (progress, how-to, offline, review, studied, exam), colors/identity only.
# Executed from build_site.py (globals: page, ROOT, E, LESSONS). Sources: factory/adab_src/*
import re,json,glob,os,colorsys
SRC=os.path.join(ROOT,'factory','adab_src')
def _shift(r,g,b):
    h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255); hd=h*360
    if s>0.12 and 225<=hd<=295:
        r,g,b=colorsys.hls_to_rgb(187/360,l,s); return '%02x%02x%02x'%(round(r*255),round(g*255),round(b*255))
def _tint(s):
    def hx(m):
        x=m.group(2)
        if len(x)==3: x=''.join(c*2 for c in x)
        n=_shift(int(x[0:2],16),int(x[2:4],16),int(x[4:6],16)); return m.group(1)+(n or m.group(2))
    s=re.sub(r'(#|%23)([0-9a-fA-F]{6})\b',hx,s)
    return s
def _ident(s):
    s=_tint(s)
    s=s.replace('PJ1.','TP1.').replace('PJ0.','TP0.').replace('"PJ1','"TP1').replace("'poetry-offline'","'translate-pro-offline'").replace('/poetry-journey-pdf/pdf/','pdf/')
    s=s.replace('assets/lit2-128.png','assets/icons/logo-128.png')
    return s
# ---- data: BANK, EXAMS, TITLES from our own built lessons
lessons=[]
for f in sorted(glob.glob(os.path.join(ROOT,'lessons','tp-*.html'))):
    t=open(f,encoding='utf-8').read()
    i=t.find('window.STEPS='); 
    if i<0: continue
    steps,_=json.JSONDecoder().raw_decode(t[i+len('window.STEPS='):])
    lid=os.path.basename(f)[:-5]
    ti=re.search(r'<h1>(.*?)</h1>',t,re.S); title=re.sub(r'<[^>]+>','',ti.group(1)).strip() if ti else lid
    lessons.append((lid,title,steps))
BANK=[];TITLES={}
for lid,title,steps in lessons:
    TITLES[lid]=title
    lv='foundation'
    for n,s in enumerate(steps):
        if s.get('t')=='mc' and s.get('opts'):
            it={'id':lid+':'+str(n),'c':lv,'l':lid,'lt':title,'q':s['q'],'o':s['opts'],'a':s['ans'],'ex':s.get('ex',[]),'why':s.get('why','')}
        elif s.get('t')=='tf':
            it={'id':lid+':'+str(n),'c':lv,'l':lid,'lt':title,'q':s['q'],'o':['صح','غلط'],'a':0 if s.get('ans') else 1,'ex':s.get('ex',[]),'why':s.get('why','')}
        else: continue
        BANK.append(it)

# ---- bank: make translation direction explicit and put the target-language text first in every option
def _ar(t): return bool(re.search(r'[\u0600-\u06FF]',re.sub(r'<[^>]+>','',t)))
def _fixq(it):
    mq=re.search(r'<div class="bi-qe" dir="ltr">(.*?)</div>',it['q'],re.S)
    if not mq: return
    qe=mq.group(1)
    if not re.search(r'\bTranslate\b',qe) or re.search(r'\b(into|Which Arabic|Which English)\b',qe): return
    qm=re.search(r"['\u2018\u201c\"](.+)['\u2019\u201d\"]",qe)
    if not qm: return
    src_ar=_ar(qm.group(1)); tgt_ar=not src_ar
    it['q']=it['q'].replace(qe,qe.rstrip()+(' (into Arabic)' if tgt_ar else ' (into English)'),1)
    it['q']=re.sub(r'(<div class="bi-qa">.*?)(</div>)',lambda m:m.group(1)+('' if 'إلى' in m.group(1) else (' (إلى العربي)' if tgt_ar else ' (إلى الإنجليزي)'))+m.group(2),it['q'],count=1,flags=re.S)
    new=[]
    for o in it['o']:
        m=re.match(r'<span class="bi-oe" dir="ltr">(.*?)</span><span class="bi-oa">(.*?)</span>$',o,re.S)
        if not m: new.append(o); continue
        a,b=m.group(1),m.group(2)
        tgt,gl=(a,b) if _ar(a)==tgt_ar else (b,a)
        d='rtl' if tgt_ar else 'ltr'
        new.append('<span class="bi-oe" dir="%s">%s</span><span class="bi-oa">%s</span>'%(d,tgt,gl))
    it['o']=new
for _it in BANK: _fixq(_it)

# ---- bidi isolation: wrap opposite-direction runs so punctuation stays put on mobile
_AR=r'[\u0600-\u06FF](?:[\u0600-\u06FF\s\u060C\u061F\u061B"\u00AB\u00BB\-]*[\u0600-\u06FF])?'
_LA=r"[A-Za-z0-9](?:[A-Za-z0-9\s'\u2019\-,.;:!?()%/]*[A-Za-z0-9.!?)%])?"
def _wrap(h,pat,d):
    parts=re.split(r'(<[^>]+>)',h); out=[]; depth=0
    for x in parts:
        if x.startswith('<'):
            if x.startswith('<bdi'): depth+=1
            elif x.startswith('</bdi'): depth-=1
            out.append(x)
        elif depth==0: out.append(re.sub(pat,lambda m:'<bdi dir="%s">%s</bdi>'%(d,m.group(0)),x))
        else: out.append(x)
    return ''.join(out)
def _bidi_q(q):
    def f(m): return m.group(1)+_wrap(m.group(2),_AR,'rtl')+'</div>'
    q=re.sub(r'(<div class="bi-qe" dir="ltr">)(.*?)</div>',f,q,flags=re.S)
    q=re.sub(r'(<div class="bi-qa">)(.*?)</div>',lambda m:m.group(1)+_wrap(m.group(2),_LA,'ltr')+'</div>',q,flags=re.S)
    return q
def _bidi_o(o):
    m=re.match(r'(<span class="bi-oe" dir="(\w+)">)(.*?)(</span><span class="bi-oa">)(.*?)(</span>)$',o,re.S)
    if not m: return o
    d=m.group(2)
    a=_wrap(m.group(3),_AR if d=='ltr' else _LA,'rtl' if d=='ltr' else 'ltr')
    b=_wrap(m.group(5),_LA if d=='ltr' else _AR,'ltr' if d=='ltr' else 'rtl')
    return m.group(1)+a+m.group(4)+b+m.group(6)
for _it in BANK:
    _it['q']=_bidi_q(_it['q']); _it['o']=[_bidi_o(x) for x in _it['o']]
    _it['ex']=[_wrap(x,_LA,'ltr') for x in _it['ex']]; _it['why']=_wrap(_it['why'],_LA,'ltr')
open(os.path.join(ROOT,'assets','bank.js'),'w',encoding='utf-8').write('window.BANK='+json.dumps(BANK,ensure_ascii=False)+';')
open(os.path.join(ROOT,'assets','exams.js'),'w',encoding='utf-8').write('window.EXAMS=[];')
open(os.path.join(ROOT,'assets','titles.js'),'w',encoding='utf-8').write('window.TITLES='+json.dumps(TITLES,ensure_ascii=False)+';')
q=open(os.path.join(SRC,'qz.js'),encoding='utf-8').read()
q=re.sub(r"const NAMES=\{.*?\};","const NAMES={foundation:'التأسيس',builder:'البنّاء',professional:'المحترف',expert:'الخبير',all:'كل الأسئلة'};",q,count=1,flags=re.S)
q=re.sub(r"const CN=\{.*?\};","const CN={foundation:'التأسيس',builder:'البنّاء',professional:'المحترف',expert:'الخبير'};",q,count=1,flags=re.S)
q=re.sub(r"h\+='<div class=\"plan-card\" style=\"margin-bottom:14px;opacity:\.7\"><h2 style=\"margin:0 0 6px\">الأساطير وتاريخ الشعر</h2>.*?</p>';","",q,count=1,flags=re.S)
open(os.path.join(ROOT,'assets','qz.js'),'w',encoding='utf-8').write(_tint(q))
# ---- pages
def _grab(name):
    s=open(os.path.join(SRC,'p_'+name+'.html'),encoding='utf-8').read()
    main=re.search(r'<main class="wrap">(.*?)</main>',s,re.S).group(1)
    scr=re.findall(r'<script(?: src="[^"]*")?>.*?</script>|<script src="[^"]*"></script>',s,re.S)
    inline=[x for x in re.findall(r'<script>(?!if\("serviceWorker).*?</script>',s,re.S)]
    return main,''.join(inline)
def _pg(name,out,title,attr='',srcs=''):
    main,inline=_grab(name)
    main=_ident(main); inline=_ident(inline)
    if name=='how-to':
        cards=[('🗂️','تتعلم إزاي','Learn','اختار المستوى وافتح الدرس. الكارت كله بيفتح الدرس.','track-foundation.html','افتح الدروس'),
               ('🔁','المراجعة','Review','الأسئلة اللي بتغلط فيها بترجع تتكرر لحد ما تثبت.','review.html','افتح المراجعة'),
               ('📈','تقدمك','Progress','شوف نقطك ومستواك، وخد كود تقدمك تنقله لجهاز تاني.','progress.html','افتح التقدم'),
               ('⬇️','أوفلاين','Offline','حمّل الدرس وذاكر من غير نت.','offline.html','افتح الأوفلاين')]
        lst='<div class="how-list">'+''.join(f'<div class="how-card"><div class="how-ic"><span class="em">{e}</span></div><div class="how-t"><b>{a}</b><small dir="ltr" style="text-align:start">{en}</small><em>{d}</em></div><a class="how-btn" href="{h}">{b}</a></div>' for e,a,en,d,h,b in cards)+'</div>'
        main=re.sub(r'<div class="how-list">.*?</div>\s*(?=</main>|<footer|$)',lst,main,flags=re.S) if '<div class="how-list">' in main else main
        main=main.replace('فيديوهات قصيرة بتشرحلك الموقع خطوة بخطوة.','شرح سريع لأهم أجزاء الموقع.')
    body=main
    scripts=srcs+('<script>'+re.sub(r'^<script>|</script>$','',inline)+'</script>' if inline else '')
    st=''.join(re.findall(r'<style[^>]*>.*?</style>',open(os.path.join(SRC,'p_'+name+'.html'),encoding='utf-8').read(),re.S))
    page(out,title,body,scripts,attr=attr,extra='<link rel="stylesheet" href="assets/player.css">'+_tint(st))
_pg('progress','progress.html','حفظ تقدمي')
_pg('how-to','how-to.html','كيفية استخدام الموقع')
_pg('offline','offline.html','الدروس المتحملة',srcs='<script src="assets/titles.js"></script><script src="audio/manifest.js" onerror="void 0"></script>')
for n,t in (('review','المراجعة'),('studied','امتحان على اللي ذاكرته'),('exam','الامتحانات')):
    _pg(n,n+'.html',t,attr=' data-page="%s"'%n,srcs='<script src="assets/bank.js"></script><script src="assets/exams.js"></script><script src="assets/qz.js"></script>')
print('adab pages built; bank',len(BANK))
