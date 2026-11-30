import re
# run from site root: python3 factory/build_site.py   (regenerates the static shell pages)
import json, html, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAND_AR='مترجم برو'          # working name, pending Omar's approval
BRAND_EN='Translate Pro'
TAG_AR='كورس الترجمة الاحترافي: عربي ⇄ إنجليزي'
THEME='#0e9aa7'
E=lambda s: html.escape(s,quote=True)

LEVELS=[
 ('foundation','Foundation','التأسيس','A2 – B1','🌱','c-green','ابدأ من الصفر: جمل بسيطة وحياة يومية. تفهم يعني إيه ترجمة وتتجنب الترجمة الحرفية الغلط.','Start from zero: short, simple sentences. Learn what translation is and avoid word-for-word mistakes.'),
 ('builder','Builder','البنّاء','B1 – B2','🧱','c-blue','فقرات وأخبار وإيميلات. تطبّق تقنيات الترجمة الأساسية وتطلّع جمل طبيعية.','Paragraphs, news and emails. Apply the core techniques and write natural sentences.'),
 ('professional','Professional','المحترف','B2 – C1','💼','c-gold','مقالات وتقارير وعقود. جودة تنفع للنشر وأدوات الشغل الحقيقية.','Articles, reports and contracts. Publishable quality and real working tools.'),
 ('expert','Expert','الخبير','C1 – C2','🎯','c-purple','نصوص أدبية وقانونية وسياسية. أسلوب ودقة وأخلاقيات المهنة والترجمة الشفوية.','Literary, legal and political texts. Style, precision, ethics and interpreting.'),
]
GLOSS=[
('translation','ترجمة','Changing a text from one language into another so the meaning stays the same.'),
('source language (SL)','اللغة المصدر','The language you translate from.'),
('target language (TL)','اللغة الهدف','The language you translate into.'),
('source text (ST)','النص الأصلي','The original text you receive.'),
('target text (TT)','النص المترجم','The text you produce.'),
('equivalence','التكافؤ','How close the meaning and effect of the translation are to the original.'),
('literal translation','ترجمة حرفية','Word-for-word translation that follows the source structure.'),
('free translation','ترجمة حرة','Translation that follows the meaning and sounds natural, not the word order.'),
('semantic translation','ترجمة دلالية','Stays close to the exact meaning and the author\'s way of saying it.'),
('communicative translation','ترجمة تواصلية','Gives the reader the same effect the original reader got.'),
('borrowing','اقتراض','Using a source word as it is, for example a brand or a new technical word.'),
('calque','ترجمة اقتراضية (كالك)','Translating each part of a foreign expression literally to make a new expression.'),
('transposition','إبدال (تغيير نوع الكلمة)','Changing the word class, for example a verb becomes a noun, without changing the meaning.'),
('modulation','تحوير (تغيير زاوية النظر)','Saying the same idea from a different point of view.'),
('adaptation','تكييف','Replacing a cultural situation with a similar one that the target reader knows.'),
('omission','حذف','Leaving out a word or phrase that the target language does not need.'),
('expansion','إضافة وتوسّع','Adding words so the target text is clear and correct.'),
('collocation','متلازمة لفظية','Words that usually go together, like "make a decision".'),
('idiom','تعبير اصطلاحي','A fixed phrase whose meaning is not the sum of its words.'),
('false friends','كلمات مضللة','Words that look or sound similar in two languages but have different meanings.'),
('register','مستوى الكلام (السجل)','How formal or informal a text is.'),
('cohesion','التماسك','The language links (connectors, pronouns) that join sentences together.'),
('coherence','الانسجام','The ideas make sense together for the reader.'),
('culture-specific item','عنصر ثقافي خاص','A word or thing that exists in one culture and not in the other.'),
('skopos','الغرض من الترجمة (سكوبوس)','The purpose of the translation, which decides the method.'),
('terminology','المصطلحات','The special words used in one field, like law or medicine.'),
('revision','المراجعة','Checking a translation against the source and fixing errors.'),
('proofreading','التدقيق اللغوي','A final check for spelling, grammar and punctuation.'),
('CAT tool','أداة الترجمة بمساعدة الحاسوب','Software that stores your translations and terms to help you work faster.'),
('machine translation (MT)','الترجمة الآلية','A translation produced automatically by a program.'),
('post-editing','التحرير بعد الترجمة الآلية','Fixing a machine translation to make it correct.'),
('consecutive interpreting','الترجمة الشفوية التتبعية','The speaker stops, then the interpreter speaks.'),
('simultaneous interpreting','الترجمة الفورية','The interpreter speaks at the same time as the speaker.'),
('localization','التوطين','Adapting a product or text to a country\'s language and culture.'),
]
PLACE=[
 (1,"Choose the best Arabic meaning of: \"She has been living here for five years.\"","اختر أنسب معنى عربي للجملة.",
  [("تسكن هنا منذ خمس سنوات.",""),("سكنت هنا خمس سنوات ثم رحلت.",""),("ستسكن هنا لمدة خمس سنوات.",""),("تسكن مع خمس سنوات.","")],0,
  "\"Has been living\" shows an action that started in the past and continues now.","تدل على فعل بدأ في الماضي ومستمر حتى الآن."),
 (1,"Choose the correct English translation of: \"أنا أحب القراءة كل يوم.\"","اختر الترجمة الإنجليزية الصحيحة.",
  [("I like reading every day.",""),("I am liking read every day.",""),("I like to reads every day.",""),("Me love reading each day.","")],0,
  "Only the first sentence has correct grammar and natural wording.","الجملة الأولى فقط صحيحة نحويًا وطبيعية."),
 (1,"In English, \"actually\" usually means:","كلمة actually في الإنجليزية غالبًا معناها:",
  [("حاليًا",""),("في الواقع",""),("أحيانًا",""),("أخيرًا","")],1,
  "\"Actually\" means \"in fact\". \"Currently\" is the English word for \"حاليًا\". This is a false friend.","معناها \"في الواقع\". أما حاليًا فهي currently. دي كلمة مضللة."),
 (2,"Which is the best translation of the idiom: \"It's raining cats and dogs.\"?","ما أفضل ترجمة للتعبير؟",
  [("تمطر قططًا وكلابًا.",""),("تمطر بغزارة.",""),("السماء تمطر حيوانات أليفة.",""),("الجو مشمس جدًا.","")],1,
  "An idiom is translated by its meaning, not by its words.","التعبير الاصطلاحي يُترجم بمعناه لا بكلماته."),
 (2,"Choose the most natural English translation: \"يجب على الطلاب تسليم الواجب قبل يوم الخميس.\"","اختر أكثر ترجمة طبيعية.",
  [("Students must hand in the homework before Thursday.",""),("Students should to deliver the duty before day Thursday.",""),("The students must submit the homework on before Thursday.",""),("Students must giving homework before Thursday.","")],0,
  "Correct grammar and a natural collocation: \"hand in homework\".","نحو صحيح وتركيب طبيعي: hand in homework."),
 (2,"Which method follows the source words and structure very closely?","أي أسلوب يتبع كلمات الأصل وتركيبه بشكل قريب جدًا؟",
  [("Literal translation",""),("Free translation",""),("Adaptation",""),("Summary","")],0,
  "Literal translation stays close to the source words and order.","الترجمة الحرفية تتبع كلمات الأصل وترتيبها."),
 (3,"\"He swam across the river\" becomes \"عبر النهر سباحةً\". The verb \"swam\" became a noun. This procedure is called:","فعل swam أصبح مصدرًا. اسم هذا الإجراء:",
  [("Transposition",""),("Borrowing",""),("Calque",""),("Omission","")],0,
  "Changing the word class (verb to noun) is transposition.","تغيير نوع الكلمة (فعل إلى اسم) هو الإبدال Transposition."),
 (3,"Choose the best English for: \"هذا الأمر لا يخلو من فائدة.\"","اختر أفضل ترجمة إنجليزية.",
  [("This matter does not empty of benefit.",""),("This is not without some benefit.",""),("This matter has no benefit at all.",""),("This is only full of benefits.","")],1,
  "The Arabic double negative means \"it has some benefit\". English can keep a similar form.","النفي المزدوج في العربية معناه \"فيه فائدة\"، والإنجليزية تقبل صيغة مشابهة."),
 (3,"The word \"sanction\" can mean \"approve\" or \"punish\". What should the translator do first?","كلمة sanction لها معنيان متضادان. ماذا يفعل المترجم أولًا؟",
  [("Use the first dictionary meaning",""),("Use the context to decide the meaning",""),("Use the meaning that is most common in Arabic",""),("Leave it untranslated","")],1,
  "Context decides meaning.","السياق هو اللي يحدد المعنى."),
 (4,"Which text type needs the translator to keep sound, rhythm and images as much as meaning?","أي نوع نص يحتاج الحفاظ على الصوت والإيقاع والصور مثل المعنى؟",
  [("Poetry",""),("A bank statement",""),("A user manual",""),("A weather report","")],0,
  "Poetry carries meaning through form and sound too.","الشعر ينقل المعنى بالشكل والصوت أيضًا."),
 (4,"Skopos theory says the translation method should depend on:","تقول نظرية السكوبوس إن أسلوب الترجمة يعتمد على:",
  [("The purpose of the translation",""),("The length of the source text",""),("The translator's mood",""),("The number of dictionaries used","")],0,
  "Skopos means purpose.","السكوبوس معناه الغرض."),
 (4,"A client sends you a confidential contract. What is the professional choice?","عميل بعتلك عقد سري. ما التصرف المهني؟",
  [("Share it with a friend for a second opinion without asking",""),("Keep it confidential and use only tools the client approved",""),("Post the hard sentences on a public forum with the names",""),("Paste it into any free website","")],1,
  "Confidentiality is a core duty of the profession.","السرية واجب أساسي في المهنة."),
]

# quiz-reviewer patch: shuffled options and corrected answers (matched by question text)
_pp=os.path.join(ROOT,'factory','placement_patch.json')
if os.path.exists(_pp):
    _P={x['q']:x for x in json.load(open(_pp,encoding='utf-8'))}
    PLACE=[(lv,q,qa,[(o,'') for o in _P[q]['o']],_P[q]['a'],w,wa) if q in _P else (lv,q,qa,opts,ans,w,wa) for lv,q,qa,opts,ans,w,wa in PLACE]

def head(title,rel='',extra=''):
    return f'''<!DOCTYPE html>
<html lang="ar" dir="rtl" data-base="{rel}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} | {BRAND_AR} · {BRAND_EN}</title>
<meta name="robots" content="noindex,nofollow">
<link rel="stylesheet" href="{rel}assets/tokens.css">
<link rel="stylesheet" href="{rel}assets/style.css">
<link rel="stylesheet" href="{rel}assets/tp.css">
<link rel="manifest" href="{rel}manifest.webmanifest"><meta name="theme-color" content="{THEME}"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="{E(BRAND_EN)}"><link rel="icon" href="{rel}assets/icons/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{rel}assets/icons/logo-192.png">
{extra}</head>
'''
def top(rel=''):
    return f'''<body{{BODYATTR}}>
<canvas id="confetti"></canvas>
<header class="topbar"><div class="wrap">
  <a class="logo" href="{rel}index.html"><span class="owl img"><img src="{rel}assets/icons/logo-128.png" alt="" width="56" height="56"></span><span class="lt"><b>{BRAND_AR}</b><small class="en" dir="ltr">{BRAND_EN}</small></span></a>
  <div class="stats">
    <span class="pill xp"><span class="em">⭐</span> <span class="xp-val">0</span></span>
    <span class="pill streak"><span class="em">🔥</span> ابدأ سلسلتك</span>
    <a class="pill" href="{rel}settings.html" aria-label="الإعدادات"><span class="em">⚙️</span> الإعدادات</a>
  </div>
</div></header>
<main class="wrap">
'''
def foot(rel='',scripts=''):
    return f'''</main>
<footer class="footer">دروس جديدة بتتضاف باستمرار <span class="em">💚</span> · <a href="{rel}glossary.html">المصطلحات</a> · <a href="{rel}settings.html">الإعدادات</a></footer>
<script src="{rel}assets/app.js"></script>{scripts}
</body></html>
'''
def page(name,title,body,scripts='',home=False,extra='',attr=''):
    t=head(title,'',extra)+top('').replace('{BODYATTR}',' data-home="1"' if home else attr)+body+foot('',scripts)
    open(os.path.join(ROOT,name),'w',encoding='utf-8').write(t)

def level_cards():
    out=[]
    for i,(k,en,ar,cefr,ic,cc,da,de) in enumerate(LEVELS,1):
        out.append(f'''<a class="card fade" href="track-{k}.html" style="text-decoration:none;color:inherit"><div class="icon {cc}"><span class="em">{ic}</span></div><div><div class="lvl en" dir="ltr">LEVEL {i} · {cefr}</div><h2>{ar} <span class="en" dir="ltr">{en}</span></h2><div class="sub">{da}</div><div class="sub en" dir="ltr">{de}</div></div><div class="meta"><b data-pct-of="{k}">0%</b><span class="sub">تقدم</span></div></a>''')
    return '\n'.join(out)

# ---------- index
_ovl=['tp-'+x['id'] for x in json.load(open(os.path.join(ROOT,'factory','lessons.json'),encoding='utf-8'))]
_ov=','.join(_ovl)
body=f'''<section class="hero"><div class="mascot" aria-hidden="true"><img src="assets/icons/logo-128.png" alt="" width="112" height="112"></div>
<h1>{BRAND_AR}</h1><p class="en" dir="ltr">{BRAND_EN} · Professional Arabic ⇄ English translation</p>
<p>{TAG_AR}. من الصفر لحد مترجم محترف، خطوة بخطوة.</p>
<div class="tpsearch"><input id="tpsearch" type="search" placeholder="ابحث…  Search" autocomplete="off" aria-label="بحث"><div id="tpresults" class="tpresults" hidden></div></div>
<!-- placement test button parked (SHOW_PLACEMENT=False) -->
<div class="overall fade" data-overall="{_ov}"><div style="display:flex;justify-content:space-between;font-weight:900;margin-bottom:8px"><span>تقدمك</span><span class="ov-n"><span class="ov-c" dir="rtl" data-count><bdi>0</bdi> من <bdi>{len(_ovl)}</bdi></span><i class="ov-dot">·</i><bdi data-pct>0%</bdi></span></div><div class="bar"><i></i></div></div></section>
<section class="tracks">
{level_cards()}
<a class="card fade" href="glossary.html" style="text-decoration:none;color:inherit"><div class="icon c-blue"><span class="em">📖</span></div><div><h2>قاموس المصطلحات</h2><div class="sub en" dir="ltr">Translation glossary</div></div></a>
<a class="card fade" href="review.html"><span class="icon c-green"><span class="em">📚</span></span><span><h2>المراجعة</h2><p>أسئلتك الغلط بترجعلك بعد يوم وبعد أسبوع</p></span></a>
<a class="card fade" href="studied.html"><span class="icon c-green"><span class="em">📝</span></span><span><h2>امتحان على اللي ذاكرته</h2><p>أسئلة من الدروس والكروت اللي خلصتها بس</p></span></a>
<a class="card fade" href="exam.html"><span class="icon c-gold"><span class="em">📝</span></span><span><h2>الامتحانات</h2><p>تدريب وامتحان تجريبي بوقت، مع شرح كل إجابة</p></span></a>
<a class="card fade" href="offline.html" id="offcard"><span class="icon c-purple"><span class="em">📥</span></span><span><h2>الدروس المتحملة</h2><p id="offsub">لو النت فصل، افتح من هنا الدروس اللي نزّلتها</p></span></a>
<a class="card fade" href="how-to.html"><span class="icon c-gold"><span class="em">🎬</span></span><span><h2>كيفية استخدام الموقع</h2><p>فيديوهات تشرح الموقع خطوة بخطوة</p></span></a>
</section>
<p style="text-align:center;margin:18px 0"><a href="progress.html" style="font-weight:900;color:#0a7480">💾 حفظ تقدمي ونقله لجهاز تاني</a></p>
'''
page('index.html','الرئيسية',body,'<script src="assets/search-data.js"></script>',home=True)

# ---------- tracks
LESSONS=[]
_lp=os.path.join(ROOT,'factory','lessons.json')
if os.path.exists(_lp): LESSONS=json.load(open(_lp,encoding='utf-8'))   # [{"id":"f-01","level":"foundation","title":"...","emoji":"📘"}]
for i,(k,en,ar,cefr,ic,cc,da,de) in enumerate(LEVELS,1):
    b=f'''<div class="lesson-head fade in"><div class="emoji"><span class="em">{ic}</span></div><h1>{ar} <span class="en" dir="ltr">{en}</span></h1>
<div class="tags"><span class="tag en" dir="ltr">{cefr}</span><span class="tag">المستوى {i}</span><span class="tag"><span class="ov-c" dir="rtl" data-count><bdi>0</bdi> من <bdi>0</bdi></span> درس</span></div>
<p class="lh-ar">{da}</p><p class="en lh-en" dir="ltr">{de}</p></div>
<div class="overall fade" data-overall=""><div style="display:flex;justify-content:space-between;font-weight:900;margin-bottom:8px"><span>تقدمك</span><span class="ov-n"><span class="ov-c" dir="rtl" data-count><bdi>0</bdi> من <bdi>0</bdi></span><i class="ov-dot">·</i><bdi data-pct>0%</bdi></span></div><div class="bar"><i></i></div></div>
<div class="path">{{NODES}}<div class="tp-empty"{{HID}}><div class="em" style="font-size:3rem">🛠️</div><h2>الدروس بتتجهّز</h2><p class="en" dir="ltr">Lessons are being prepared for this level.</p><p>تقدر تعرف مستواك الأول من اختبار تحديد المستوى.</p></div></div>
<div class="navrow"><a class="btn ghost" href="index.html"><span class="em">→</span> الرئيسية</a>{'<a class="btn ghost" href="track-'+LEVELS[i][0]+'.html">المستوى التالي <span class="em">←</span></a>' if i<4 else ''}</div>'''
    mine=[l for l in LESSONS if l['level']==k]
    nodes=''.join(f'<div class="node-row fade in"><a class="node" data-id="tp-{l["id"]}" href="lessons/tp-{l["id"]}.html" aria-label="{E(l["title"])}"><span class="em">{l.get("emoji","📘")}</span></a><div class="node-label">{E(l["title"])}<small>{E(l.get("sub",""))}</small></div></div>' for l in mine)
    try:
        _pr=[u for u in __import__('pubfilter').load_practice(ROOT) if u['level']==k]
    except Exception: _pr=[]
    _ids=[l['id'] for l in mine]
    def _pn(u): return f'<div class="node-row fade in"><a class="node" data-id="tp-{u["id"]}" href="practice-{u["id"]}.html" aria-label="{E(u["title_ar"])}"><span class="em">📝</span></a><div class="node-label">{E(u["title_ar"])}<small>{E(u["title_en"])} · {E(u["sub"])}</small></div></div>'
    _out=[]
    for _n,l in enumerate(mine,1):
        _out.append(f'<div class="node-row fade in"><a class="node" data-id="tp-{l["id"]}" href="lessons/tp-{l["id"]}.html" aria-label="{E(l["title"])}"><span class="em">{l.get("emoji","📘")}</span></a><div class="node-label">{E(l["title"])}<small>{E(l.get("sub",""))}</small></div></div>')
        for u in _pr:
            if u['after']==l['id']: _out.append(_pn(u))
    for u in _pr:
        if u['after'] not in _ids: _out.append(_pn(u))
    if _pr or mine: nodes=''.join(_out)
    ids=','.join('tp-'+l['id'] for l in mine)+(','+','.join('tp-'+u['id'] for u in _pr) if _pr else '')
    ids=ids.strip(',')
    b=b.replace('{NODES}',nodes).replace('{HID}',' hidden' if (mine or _pr) else '').replace('data-overall=""','data-overall="'+ids+'"').replace('<bdi>0</bdi> من <bdi>0</bdi></span><i class="ov-dot">','<bdi>0</bdi> من <bdi>'+str(len(mine)+len(_pr))+'</bdi></span><i class="ov-dot">').replace('<bdi>0</bdi> من <bdi>0</bdi></span> درس','<bdi>0</bdi> من <bdi>'+str(len(mine)+len(_pr))+'</bdi></span> درس')
    page(f'track-{k}.html',ar+' '+en,b)

# ---------- glossary
open(os.path.join(ROOT,'assets','glossary.js'),'w',encoding='utf-8').write('window.GLOSSARY='+json.dumps([{'t':t.lower(),'a':a,'d':d} for t,a,d in GLOSS],ensure_ascii=False)+';')
items=''.join(f'<div class="gl-item fade in"><div class="gl-t en" dir="ltr">{E(t)}</div><div class="gl-a">{E(a)}</div><div class="gl-d en" dir="ltr">{E(d)}</div></div>' for t,a,d in GLOSS)
b=f'''<div class="lesson-head fade in"><div class="emoji"><span class="em">📖</span></div><h1>قاموس المصطلحات</h1><div class="tags"><span class="tag en" dir="ltr">{len(GLOSS)} terms</span></div></div>
<div class="tpsearch"><input id="glfilter" type="search" placeholder="فلتر المصطلحات…  Filter" autocomplete="off" aria-label="فلتر"></div>
<div class="gl-list">{items}</div>
<div class="navrow"><a class="btn ghost" href="index.html"><span class="em">→</span> الرئيسية</a></div>'''
page('glossary.html','قاموس المصطلحات',b)

# ---------- placement
data=json.dumps([{'lv':lv,'q':q,'qa':qa,'o':[o[0] for o in opts],'a':ans,'w':w,'wa':wa} for lv,q,qa,opts,ans,w,wa in PLACE],ensure_ascii=False)
b=f'''<div class="lesson-head fade in"><div class="emoji"><span class="em">🧭</span></div><h1>اختبار تحديد المستوى</h1><div class="tags"><span class="tag en" dir="ltr">12 questions</span><span class="tag">من غير ضغط</span></div></div>
<p style="text-align:center">١٢ سؤال بسيط من A2 لحد C2. مش هيتحسب عليك. بيوصّيك بالمستوى المناسب وتقدر تدخل أي مستوى بعده.</p>
<div id="ptbox" class="pt-box"></div>
<div class="navrow"><a class="btn ghost" href="index.html"><span class="em">→</span> الرئيسية</a></div>'''
js=f'''<script>(function(){{var Q={data};var i=0,right=[0,0,0,0,0],tot=[0,0,0,0,0],box=document.getElementById('ptbox');
function esc(s){{var d=document.createElement('div');d.textContent=s;return d.innerHTML}}
function show(){{var q=Q[i];tot[q.lv]=tot[q.lv]||0;var h='<div class="pt-n">'+(i+1)+' / '+Q.length+'<span class="pt-bar"><i style="width:'+Math.round(i/Q.length*100)+'%"></i></span></div><div class="pt-q en" dir="ltr">'+esc(q.q)+'</div><div class="pt-qa">'+esc(q.qa)+'</div>';
q.o.forEach(function(o,k){{var ar=/[\\u0600-\\u06FF]/.test(o);h+='<button type="button" class="pt-o" data-k="'+k+'"'+(ar?'':' dir="ltr"')+'>'+esc(o)+'</button>'}});box.innerHTML=h+'<div id="ptfb"></div>';
[].forEach.call(box.querySelectorAll('.pt-o'),function(b){{b.onclick=function(){{pick(+b.dataset.k)}}}})}}
function pick(k){{var q=Q[i];[].forEach.call(box.querySelectorAll('.pt-o'),function(b){{b.disabled=true;var n=+b.dataset.k;if(n===q.a)b.classList.add('ok');else if(n===k)b.classList.add('no')}});tot[q.lv]++;if(k===q.a)right[q.lv]++;
document.getElementById('ptfb').innerHTML='<div class="pt-w '+(k===q.a?'ok':'no')+'"><b>'+(k===q.a?'صح ✅':'مش دي ❌')+'</b><div class="en" dir="ltr">'+esc(q.w)+'</div><div>'+esc(q.wa)+'</div></div><button class="btn big" id="ptn" type="button">'+(i<Q.length-1?'التالي':'شوف النتيجة')+'</button>';
document.getElementById('ptn').onclick=function(){{i++;if(i<Q.length)show();else done()}}}}
var N=[['foundation','التأسيس','Foundation','A2 – B1'],['builder','البنّاء','Builder','B1 – B2'],['professional','المحترف','Professional','B2 – C1'],['expert','الخبير','Expert','C1 – C2']];
function done(){{var rec=0;for(var l=1;l<=4;l++){{if(tot[l]&&right[l]/tot[l]>=0.67)rec=l;else break}}
var pick=Math.min(rec+1,4)-1;if(rec===4)pick=3;var lvl=N[pick];var tt=0,rr=0;for(var l=1;l<=4;l++){{tt+=tot[l];rr+=right[l]}}
try{{var s=state();s.placement={{lv:lvl[0],score:rr,of:tt,at:Date.now()}};save(s)}}catch(e){{}}
box.innerHTML='<div class="pt-res"><div class="em" style="font-size:3.5rem">🎯</div><h2>مستواك المقترح: '+lvl[1]+' <span class="en" dir="ltr">'+lvl[2]+'</span></h2><p class="en" dir="ltr">'+lvl[3]+' · score '+rr+' / '+tt+'</p><p>النتيجة: '+rr+' من '+tt+'. ده اقتراح بس، تقدر تدخل أي مستوى.</p><a class="btn big" href="track-'+lvl[0]+'.html">ادخل مستوى '+lvl[1]+'</a><p style="margin-top:10px"><button class="btn ghost" type="button" onclick="location.reload()">إعادة الاختبار</button></p></div>';try{{confetti()}}catch(e){{}}}}
show()}})();</script>'''
page('placement.html','اختبار تحديد المستوى',b,js)

# ---------- settings
b=f'''<div class="lesson-head fade in"><div class="emoji"><span class="em">⚙️</span></div><h1>الإعدادات</h1></div>
<section class="set-box"><h2>حجم الخط <span class="en" dir="ltr">Font size</span></h2><div class="set-row"><button class="btn ghost" type="button" data-z="0.9">أصغر</button><button class="btn ghost" type="button" data-z="1">عادي</button><button class="btn ghost" type="button" data-z="1.15">أكبر</button><button class="btn ghost" type="button" data-z="1.3">كبير جدًا</button></div></section>
<section class="set-box"><h2>الصوت <span class="en" dir="ltr">Sound effects</span></h2><div class="set-row"><button class="btn ghost" type="button" id="snd">…</button></div></section>
<section class="set-box" id="backup"><h2>كود التقدم <span class="en" dir="ltr">Progress code</span></h2><p>تقدمك محفوظ على جهازك بس. انسخ الكود ده عشان تنقله لجهاز تاني.</p><textarea id="pcode" rows="3" readonly dir="ltr"></textarea><div class="set-row"><button class="btn" type="button" id="pcopy">انسخ الكود</button></div><p>استرجاع من كود:</p><textarea id="pin" rows="3" dir="ltr" placeholder="TP1-…"></textarea><div class="set-row"><button class="btn blue" type="button" id="prest">استرجع</button></div><div id="pmsg" role="status"></div></section>
<section class="set-box" id="badges"><h2>أوسمتي <span class="en" dir="ltr">Badges</span></h2><div class="badges" id="badges-list"></div></section>
<section class="set-box"><h2>مسح التقدم</h2><p>بيمسح النقاط والدروس المخلصة من الجهاز ده.</p><div class="set-row"><button class="btn ghost" type="button" id="preset">امسح التقدم</button></div></section>
<div class="navrow"><a class="btn ghost" href="index.html"><span class="em">→</span> الرئيسية</a></div>'''
js='''<script>(function(){var $=function(i){return document.getElementById(i)};
[].forEach.call(document.querySelectorAll('[data-z]'),function(b){b.onclick=function(){tpSetZoom(parseFloat(b.dataset.z))}});
function snd(){var s=state();$('snd').textContent=s.mute===true?'🔇 الصوت مقفول (اضغط للتشغيل)':'🔊 الصوت شغال (اضغط للكتم)'}snd();
$('snd').onclick=function(){var s=state();s.mute=!(s.mute===true);save(s);snd()};
$('pcode').value=tpExport();
$('pcopy').onclick=function(){var t=$('pcode');t.select();try{navigator.clipboard.writeText(t.value)}catch(e){document.execCommand('copy')}$('pmsg').textContent='اتنسخ ✅'};
$('prest').onclick=function(){$('pmsg').textContent=tpImport($('pin').value)?'اتسترجع ✅ هيتعمل تحديث للصفحة':'الكود مش صح ❌';if(tpImport($('pin').value)===true)setTimeout(function(){location.reload()},900)};
$('preset').onclick=function(){if(confirm('تمسح كل التقدم؟')){localStorage.removeItem('tp_state');location.reload()}};
})();</script>'''
page('settings.html','الإعدادات',b,js)

# ---------- 404
page('404.html','الصفحة مش موجودة','<div class="tp-empty" style="margin-top:40px"><div class="em" style="font-size:3rem">🧭</div><h2>الصفحة مش موجودة</h2><p class="en" dir="ltr">Page not found</p><a class="btn" href="index.html">الرئيسية</a></div>')
_f=os.path.join(ROOT,'404.html'); _t=open(_f,encoding='utf-8').read()
_t=_t.replace('data-base=""','data-base="/translate-pro/"')
_t=re.sub(r'(href|src)="(?!https?:|/|#|data:|mailto:)([^"]*)"',lambda m:m.group(1)+'="/translate-pro/'+m.group(2)+'"',_t)
open(_f,'w',encoding='utf-8').write(_t)

# ---------- search index
idx=[]
for i,(k,en,ar,cefr,ic,cc,da,de) in enumerate(LEVELS,1): idx.append({'t':en,'a':ar,'d':da+' '+de,'u':f'track-{k}.html','k':'المستوى '+str(i)+' · '+cefr})
for t,a,d in GLOSS: idx.append({'t':t,'a':a,'d':d,'u':'glossary.html','k':'مصطلح'})
pass  # placement test parked
try:
    import importlib.util as _iu
    _sp=_iu.spec_from_file_location('build_practice',os.path.join(ROOT,'factory','build_practice.py')); _bp=_iu.module_from_spec(_sp); _sp.loader.exec_module(_bp); _bp.build(page)
    _PR=__import__('pubfilter').load_practice(ROOT)
    for u in _PR: idx.append({'t':u['title_en'],'a':u['title_ar'],'d':u['sub'],'u':f'practice-{u["id"]}.html','k':'تدريب'})
except FileNotFoundError: _PR=[]
idx.append({'t':'Settings','a':'الإعدادات','d':'حجم الخط الصوت كود التقدم','u':'settings.html','k':'إعدادات'})
open(os.path.join(ROOT,'assets/search-data.js'),'w',encoding='utf-8').write('window.TP_INDEX='+json.dumps(idx,ensure_ascii=False)+';')

# ---------- manifest
man={'name':BRAND_AR+' · '+BRAND_EN,'short_name':BRAND_AR,'id':'./','start_url':'./index.html','scope':'./','display':'standalone','dir':'rtl','lang':'ar','background_color':'#f4f9fa','theme_color':THEME,
 'icons':[{'src':'assets/icons/logo-192.png','sizes':'192x192','type':'image/png','purpose':'any'},{'src':'assets/icons/logo-512.png','sizes':'512x512','type':'image/png','purpose':'any maskable'}]}
open(os.path.join(ROOT,'manifest.webmanifest'),'w',encoding='utf-8').write(json.dumps(man,ensure_ascii=False,indent=1))
# ---------- sw
exec(open(os.path.join(ROOT,'factory','build_adab_pages.py'),encoding='utf-8').read())
shell=['./','index.html','progress.html','how-to.html','offline.html','review.html','studied.html','exam.html','assets/bank.js','assets/glossary.js']+['assets/praise/praise-%02d.mp3'%i for i in range(1,21)]+['assets/bank.js','assets/basmala.mp3','assets/salawat.mp3','assets/alhamdulillah.mp3','assets/exams.js','assets/qz.js','assets/titles.js']+[f'practice-{u["id"]}.html' for u in _PR]+['assets/practice.js']+['placement.html','glossary.html','settings.html','404.html']+[f'track-{l[0]}.html' for l in LEVELS]+['assets/tokens.css','assets/style.css','assets/tp.css','assets/ui.css','assets/header.css','assets/fonts/playfair-700i.woff2','assets/player.css','assets/app.js','assets/player.js','assets/search-data.js','assets/icons/logo-128.png','assets/icons/logo-192.png','assets/fonts/thmanyah-sans-regular.woff2','assets/fonts/thmanyah-sans-medium.woff2','assets/fonts/thmanyah-sans-bold.woff2','assets/fonts/thmanyah-sans-black.woff2','assets/fonts/inter-400.woff2','assets/fonts/inter-600.woff2','assets/fonts/inter-700.woff2','assets/fonts/emoji/emoji-0.woff2','assets/fonts/emoji/emoji-1.woff2','assets/fonts/emoji/emoji-2.woff2','assets/fonts/emoji/emoji-3.woff2','assets/fonts/emoji/emoji-4.woff2','assets/fonts/emoji/emoji-5.woff2','assets/fonts/emoji/emoji-6.woff2','assets/fonts/emoji/emoji-7.woff2','assets/fonts/emoji/emoji-8.woff2','assets/fonts/emoji/emoji-9.woff2','assets/fonts/emoji/emoji-10.woff2','manifest.webmanifest']
sw='''// Translate Pro service worker. Private to this site: registered only from /translate-pro/ with its own scope.
const V='translate-pro-v1', OFFLINE='translate-pro-offline';
const SHELL=%s;
self.addEventListener('install',e=>{ e.waitUntil(caches.open(V).then(c=>Promise.all(SHELL.map(u=>c.add(u).catch(()=>{})))).then(()=>self.skipWaiting())); });
self.addEventListener('activate',e=>{ e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.indexOf('translate-pro-')===0&&k!==V&&k!==OFFLINE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())); });
self.addEventListener('fetch',e=>{ const r=e.request; if(r.method!=='GET') return; const u=new URL(r.url); if(u.origin!==location.origin) return;
  if(r.headers.has('range')){ e.respondWith((async()=>{ const hit=await caches.match(r.url,{ignoreSearch:true}); if(!hit){ try{ return await fetch(r); }catch(err){ return Response.error(); } } const m=/bytes=(\\d*)-(\\d*)/.exec(r.headers.get('range')||''); const b=await hit.blob(); const n=b.size; let a=m&&m[1]!==''?+m[1]:0, z=m&&m[2]!==''?Math.min(+m[2],n-1):n-1; if(m&&m[1]===''&&m[2]!==''){ a=Math.max(0,n-(+m[2])); z=n-1; } if(a>=n) return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+n}}); return new Response(b.slice(a,z+1),{status:206,headers:{'Content-Type':hit.headers.get('Content-Type')||'audio/mpeg','Content-Range':'bytes '+a+'-'+z+'/'+n,'Content-Length':String(z-a+1),'Accept-Ranges':'bytes'}}); })()); return; }
  e.respondWith((async()=>{ const hit=await caches.match(r,{ignoreSearch:true}); 
    if(r.mode==='navigate'||/\\.(html|js|css)$/.test(u.pathname)){ try{ const n=await fetch(r); if(n&&n.ok){ const c=await caches.open(V); c.put(r,n.clone()); } return n; }catch(err){ return hit||(await caches.match('index.html'))||Response.error(); } }
    if(hit) return hit; try{ const n=await fetch(r); return n; }catch(err){ return Response.error(); } })()); });
''' % json.dumps(shell)
import hashlib as _h
_hh=_h.sha1()
for _f in sorted(set(shell)|{'sw-seed'}):
    _p=os.path.join(ROOT,_f)
    if os.path.isfile(_p): _hh.update(open(_p,'rb').read())
for _f in sorted(__import__('glob').glob(os.path.join(ROOT,'lessons','*.html'))): _hh.update(open(_f,'rb').read())
sw=sw.replace("'translate-pro-v1'","'translate-pro-v'+'"+_hh.hexdigest()[:8]+"'")
open(os.path.join(ROOT,'sw.js'),'w',encoding='utf-8').write(sw)
for f in ('appendix.js',): open(os.path.join(ROOT,'assets',f),'w').write('window.APPENDIX={};')
open(os.path.join(ROOT,'assets/langmap.json'),'w').write('{}'); open(os.path.join(ROOT,'assets/lessonexam.json'),'w').write('{}')
_m=os.path.join(ROOT,'audio/manifest.js')
if not os.path.exists(_m): open(_m,'w').write('window.AUDIO_MANIFEST={"audio":{},"pdf":{}};')
print('site built')
