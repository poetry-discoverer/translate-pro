# builds practice workshop pages (practice-<id>.html at the site root) and the quiz lesson lessons/tp-<id>.html from factory/practice.json
import json,os,html,subprocess,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E=html.escape
def build(page,head_ok=None):
    P=json.load(open(R+'/factory/practice.json',encoding='utf-8'))
    for u in P:
        d=json.load(open(R+'/factory/'+u['file'],encoding='utf-8'))
        qz=R+'/factory/_quiz_'+u['id']+'.json'
        json.dump(d['mcqs'],open(qz,'w',encoding='utf-8'),ensure_ascii=False)
        subprocess.check_call([sys.executable,R+'/factory/build_lesson.py',qz,u['id'],u['level'],u['title_ar']+' · اختبار','✎'],stdout=subprocess.DEVNULL)
        os.remove(qz)
        rb=d['rubric']
        crit=''.join(f'<details class="pr-crit"><summary>{E(c["ar"])} <span class="en" dir="ltr">{E(c["en"])}</span> <b>/ {c["max"]}</b></summary>'+''.join(f'<div class="pr-lv"><b>{E(l["level"])}</b> <span class="en" dir="ltr">{E(l["points"])}</span><div>{E(l["desc_ar"])}</div><div class="en" dir="ltr">{E(l["desc_en"])}</div></div>' for l in c['levels'])+'</details>' for c in rb['criteria'])
        codes=''.join(f'<span class="pr-code"><b class="en" dir="ltr">{E(k)}</b> {E(v)}</span>' for k,v in rb['codes'].items())
        chk=''.join(f'<label class="pr-chk"><input type="checkbox" data-ck="{i}"><span>{E(c["ar"])}<small class="en" dir="ltr">{E(c["en"])}</small></span></label>' for i,c in enumerate(d['checklist']))
        def card(p,retry=False):
            ar2en=p['direction']=='AR>EN'
            sdir,sc=('rtl','') if ar2en else ('ltr','en'); mdir,mc=('ltr','en') if ar2en else ('rtl','')
            b=p['brief']
            models=''.join(f'<div class="pr-model"><div class="pr-lab">النموذج {E(m["label"])} <span class="en" dir="ltr">Model {E(m["label"])}</span>'+(f' <button type="button" class="pr-aud" data-a="{E(p["audio_model"])}" aria-label="تشغيل">►</button>' if m is p['models'][0] else '')+f'</div><div class="pr-t {mc}" dir="{mdir}">{E(m["text"])}</div><div class="pr-why">{E(m["why"])}</div></div>' for m in p['models'])
            errs=''.join(f'<li><b class="en" dir="ltr">{E(e["code"])}</b> {E(e["note"])}</li>' for e in p['weak_version']['errors'])
            return f'''<section class="pr-card" data-id="{E(p["id"])}" data-key="{E(p["storage_key"])}">
<div class="pr-hd"><span class="pr-n">{E(p["num"])}</span><span class="pr-dir en" dir="ltr">{E(p["direction"].replace(">"," → "))}</span><span class="pr-w">~{p["approx_words"]} كلمة</span></div>
<div class="pr-brief"><div><b>القارئ</b> {E(b["reader"]["ar"])} <span class="en" dir="ltr">{E(b["reader"]["en"])}</span></div><div><b>الغرض</b> {E(b["purpose"]["ar"])} <span class="en" dir="ltr">{E(b["purpose"]["en"])}</span></div><div><b>المكان</b> {E(b["place"]["ar"])} <span class="en" dir="ltr">{E(b["place"]["en"])}</span></div></div>
<div class="pr-src {sc}" dir="{sdir}">{E(p["source_text"])}</div>
<button type="button" class="pr-aud pr-aud-l" data-a="{E(p["audio_source"])}">► اسمع النص الأصلي</button>
<textarea class="pr-in {mc}" dir="{mdir}" rows="5" placeholder="اكتب ترجمتك هنا… Write your translation here" aria-label="ترجمتك"></textarea>
<button type="button" class="pr-show btn">اعرض النموذج والمقارنة</button>
<div class="pr-reveal" hidden>{models}
<div class="pr-weak"><div class="pr-lab">نسخة ضعيفة للمقارنة <span class="en" dir="ltr">A weak version</span></div><div class="pr-t {mc}" dir="{mdir}">{E(p["weak_version"]["text"])}</div><ul class="pr-errs">{errs}</ul></div>
<div class="pr-notes">{E(p["notes_ar"])}<div class="en" dir="ltr">{E(p["notes_en"])}</div></div>
<div class="pr-score"><label>درجتك من 100 <span class="en" dir="ltr">Your score</span> <input type="number" min="0" max="100" inputmode="numeric" class="pr-sc"></label><label class="pr-crt"><input type="checkbox" class="pr-cr"> عندي خطأ حرج لسه ما اتصلحش <span class="en" dir="ltr">An uncorrected critical error</span></label><div class="pr-res" aria-live="polite"></div></div>
</div></section>'''
        cards=''.join(card(p) for p in d['passages'])
        retry=''.join(card(p,True) for p in d['retry_passages'])
        bt=d['back_translation_task']
        body=f'''<div class="lesson-head fade in"><div class="emoji">✎</div><h1>{E(u["title_ar"])}</h1><p class="en" dir="ltr" style="text-align:center;font-weight:800">{E(u["title_en"])}</p><div class="tags"><span class="tag">{E(u["sub"])}</span><span class="tag">النجاح من {rb["pass_mark"]}</span></div></div>
<details class="pr-how" open><summary>إزاي تشتغل على التدريب</summary><p>اقرا النص واسمعه، واكتب ترجمتك بإيدك. بعد كده اعرض النموذج وقارن، وحط درجتك من 100.</p><p class="en" dir="ltr">Read and listen, write your own translation, then compare with the model and score yourself.</p>
<p><b>{E(rb["pass_rule_ar"])}</b></p><p class="en" dir="ltr">{E(rb["pass_rule_en"])}</p><p>{E(rb["critical_rule_ar"])}</p><p class="en" dir="ltr">{E(rb["critical_rule_en"])}</p></details>
<details class="pr-how"><summary>معايير التقييم <span class="en" dir="ltr">Rubric</span> ({rb["total"]})</summary><p>{E(rb["how_to_score_ar"])}</p><p class="en" dir="ltr">{E(rb["how_to_score_en"])}</p>{crit}<div class="pr-codes">{codes}</div></details>
<details class="pr-how"><summary>قايمة مراجعة قبل ما تسلّم <span class="en" dir="ltr">Checklist</span></summary>{chk}</details>
<div class="pr-prog" id="prprog"></div>
{cards}
<details class="pr-how"><summary>تمرين إعادة (لو ما نجحتش) <span class="en" dir="ltr">Retry texts</span></summary>{retry}</details>
<details class="pr-how"><summary>اختياري: الترجمة العكسية <span class="en" dir="ltr">Back-translation</span></summary><p>{E(bt["instruction_ar"])}</p><p class="en" dir="ltr">{E(bt["instruction_en"])}</p></details>
<div class="navrow"><a class="btn" href="lessons/tp-{u["id"]}.html">اختبار الوحدة (10 أسئلة)</a><a class="btn ghost" href="track-{u["level"]}.html">كل الدروس</a></div>
<script>window.PR={{id:"{u["id"]}",pass:{rb["pass_mark"]}}};</script>'''
        page(f'practice-{u["id"]}.html',u['title_ar'],body,'<script src="assets/practice.js"></script>')
