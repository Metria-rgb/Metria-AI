import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path
from PIL import Image, ImageDraw
import pandas as pd
import math, os, io, base64, html
from reports import make_pdf
from datetime import datetime
from google import genai
from google.genai import types

ROOT = Path(__file__).parent
icon = Image.new('RGB',(128,128),'#111315')
d = ImageDraw.Draw(icon)
d.rounded_rectangle((2,2,125,125),25,outline='#36393C',width=2)
d.polygon([(22,35),(64,15),(106,35),(64,65)],fill='#694523')
d.polygon([(22,94),(22,35),(64,65),(106,35),(106,94),(88,94),(88,69),(64,87),(40,69),(40,94)],fill='#F79432')
d.line([(22,35),(64,65),(106,35)],fill='#FFB866',width=2)
st.set_page_config(page_title='Metria.AI — Material Intelligence',page_icon=icon,layout='wide')
S=st.session_state
if 'lang' not in S: S.lang='ru'
if 'history' not in S: S.history=[]
if 'estimate' not in S: S.estimate=[]
if 'epoch' not in S: S.epoch=0
if 'results' not in S: S.results={}
if 'chat' not in S: S.chat=[]
def t(ru,kz): return kz if S.lang=='kz' else ru
pages={'home':t('Главная','Басты бет'),'selection':t('Подбор материалов','Материалдарды таңдау'),'compare':t('Сравнение материалов','Материалдарды салыстыру'),'calculator':t('Калькуляторы','Калькуляторлар'),'estimate':t('Составление сметы','Смета жасау'),'library':t('Библиотека материалов','Материалдар кітапханасы'),'assistant':t('ИИ-консультант','ЖИ-кеңесші'),'history':t('История','Тарих')}
icons=dict(zip(pages,['◈','🧱','⚖️','📐','📋','📦','✦','📁']))
page=st.query_params.get('page','home')
if page not in pages: page='home'
def go(p):
    S.epoch+=1
    st.query_params['page']=p
st.markdown('''<style>.block-container{max-width:1400px;padding-top:2rem}.stApp{background:#111315}[data-testid="stSidebar"]{background:#191C1F;border-right:1px solid #36393C}.hero{background:linear-gradient(120deg,#24282C,#111315);border:1px solid #414549;border-left:4px solid #F79432;border-radius:16px;padding:22px 28px;margin-bottom:12px}.hero h1{font-size:clamp(26px,3vw,42px);margin:5px 0}.orange{color:#F79432}.subtitle{color:#A7ABB0}.stButton button{width:100%;min-height:44px;border-radius:10px}.stButton button:hover{border-color:#F79432;color:#F79432}.footer{text-align:center;color:#999;font-size:12px;padding:24px}
.metria-logo{width:72px;border-radius:18px;margin:8px 0;display:block}.metria-logo.animated{animation:metriaPulse 3s ease-in-out infinite}@keyframes metriaPulse{0%,100%{transform:translateY(0);filter:drop-shadow(0 0 3px #f7943250)}50%{transform:translateY(-5px);filter:drop-shadow(0 0 15px #f79432aa)}}
@media(prefers-reduced-motion:reduce){.metria-logo.animated{animation:none}}
.module-head{padding:26px 30px;background:linear-gradient(120deg,#30271f,#1a1d20 65%);border:1px solid #514032;border-radius:18px;margin-bottom:20px}.module-head h1{font-size:clamp(24px,4vw,40px);margin:8px 0}.module-code{color:#f79432;font-size:12px;letter-spacing:3px}.module-head p{color:#b9bdc1;margin:0}.st-key-result_panel,[data-testid="stForm"]{border:1px solid #45403a!important;border-radius:16px!important;background:#191c1f;padding:20px!important}[data-testid="stMetric"]{background:#202428;border:1px solid #3b4044;border-radius:14px;padding:16px;border-top:3px solid #f79432}[data-testid="stMetricValue"]{color:#ffb866}[data-testid="stChatMessage"]{border:1px solid #34383c;border-radius:14px;background:#1b1e21;margin:8px 0}[data-testid="stExpander"]{border:1px solid #3b4044;border-radius:12px}.stDownloadButton button{border-radius:10px}.stButton button[kind="primary"]{background:linear-gradient(110deg,#e77d22,#ffab49);color:#151515;font-weight:700}.stTextInput input,.stTextArea textarea{border-radius:10px}.material-card{background:#202428;border:1px solid #3b4044;border-top:3px solid #f79432;border-radius:14px;padding:16px;min-height:150px;margin-bottom:12px}.material-card h3{margin:6px 0;font-size:20px}.material-card small{color:#f79432}.material-card p{color:#b9bdc1;margin:5px 0}.material-card .status{font-size:12px;color:#b9bdc1}
</style>''',unsafe_allow_html=True)
with st.sidebar:
    logo=io.BytesIO(); icon.save(logo,format='PNG')
    st.markdown(f'<img class="metria-logo {"animated" if page=="home" else ""}" src="data:image/png;base64,{base64.b64encode(logo.getvalue()).decode()}" alt="Metria"/>',unsafe_allow_html=True)
    st.markdown('<h2>METRIA<span class="orange">.AI</span></h2>',unsafe_allow_html=True)
    st.caption('MATERIAL INTELLIGENCE')
    chosen=st.radio('RU / KZ',['ru','kz'],format_func=lambda x:'Русский' if x=='ru' else 'Қазақша',index=0 if S.lang=='ru' else 1,horizontal=True)
    if chosen!=S.lang:
        S.lang=chosen; st.rerun()
    for p,label in pages.items(): st.button(icons[p]+' '+label,key='nav_'+p,on_click=go,args=(p,),type='primary' if p==page else 'secondary',width='stretch')
    st.caption('ARCH X • АЖиОЗ 25-2')

@st.cache_data
def load(csv_bytes):
    return pd.read_csv(io.BytesIO(csv_bytes),encoding='utf-8-sig',dtype=str,keep_default_na=False)
try: db=load((ROOT/'materials.csv').read_bytes())
except Exception: db=pd.DataFrame(columns=['brand','name','category','purpose','consumption','unit','package_size','price_kzt','source_url','verification_status']); st.warning(t('База недоступна','Дерекқор қолжетімсіз'))
catmap={'Штукатурка':'Сылақ','Шпаклёвка':'Тығыздағыш қоспа','Гипсокартон':'Гипсокартон','Плиточный клей':'Тақташа желімі','Грунтовка':'Астар','Гидроизоляция':'Гидрооқшаулау','Герметик':'Герметик'}
purposemap={'Выравнивание стен':'Қабырғаларды тегістеу','Заделка стыков':'Жіктерді бітеу','Внутренняя отделка':'Ішкі әрлеу','Укладка плитки':'Тақташа төсеу','Подготовка основания':'Негізді дайындау','Защита минеральных оснований':'Минералды негіздерді қорғау','Герметизация и склеивание':'Тығыздау және желімдеу'}
def display(frame):
    f=frame.copy()
    if S.lang=='kz':
        f['category']=f.category.map(lambda x:catmap.get(x,x)); f['purpose']=f.purpose.map(lambda x:purposemap.get(x,x))
    f['verification_status']=f.verification_status.map(lambda x:t('Проверено','Тексерілген') if x=='verified' else t('Не проверено','Тексерілмеген'))
    f=f.replace('',t('Нет данных','Дерек жоқ'))
    names=[t('Бренд','Бренд'),t('Материал','Материал'),t('Категория','Санат'),t('Назначение','Мақсаты'),t('Расход','Шығын'),t('Единица','Өлшем'),t('Упаковка','Қаптама'),t('Цена, ₸','Баға, ₸'),t('Источник','Дереккөз'),t('Проверка','Тексеру')]
    f=f.rename(columns={'price_source':t('Источник цены','Баға дереккөзі'),'price_date':t('Дата цены','Баға күні')})
    return f.rename(columns=dict(zip(['brand','name','category','purpose','consumption','unit','package_size','price_kzt','source_url','verification_status'],names)))
def save(title,body):
    S.history.append({'time':datetime.now().strftime('%Y-%m-%d %H:%M'),'title':title,'body':body})
    S.results[page]=body

def ask(prompt):
    try:
        key=st.secrets.get('GEMINI_API_KEY','')
        if not key: raise ValueError('missing key')
        client=genai.Client(api_key=key)
        model=st.secrets.get('GEMINI_MODEL','gemini-2.5-flash')
        system='You are Metria.AI, an educational construction materials assistant. Answer in '+('Kazakh' if S.lang=='kz' else 'Russian')+'. Treat catalog as unverified unless verification_status is verified. Never invent prices, consumption, standards, durability or sources. Ask for missing task, area, budget and conditions when relevant. Explain limitations, pros and cons, and advise checking official technical sheets. Do not give structural safety approval. Catalog:\n'+db.to_csv(index=False)
        with st.spinner(t('Анализируем…','Талдау жүріп жатыр…')):
            config=types.GenerateContentConfig(system_instruction=system)
            try:
                answer=client.models.generate_content(model=model,contents=prompt,config=config).text
            except Exception as first_error:
                if str(getattr(first_error,'code','')) != '404':
                    raise
                candidates=[]
                for item in client.models.list():
                    name=(item.name or '').removeprefix('models/')
                    actions=getattr(item,'supported_actions',None) or []
                    if 'generateContent' not in actions or not name.startswith('gemini-'):
                        continue
                    if any(x in name for x in ('image','audio','tts','live','embedding','robotics','computer-use','deep-research','customtools')):
                        continue
                    if name != str(model).removeprefix('models/'):
                        candidates.append(name)
                candidates.sort(key=lambda n: ('flash' not in n, 'preview' in n or 'experimental' in n or '-exp' in n, 'lite' in n, n))
                print('GEMINI AVAILABLE TEXT MODELS:', candidates, flush=True)
                answer=None
                for candidate in candidates[:8]:
                    try:
                        answer=client.models.generate_content(model=candidate,contents=prompt,config=config).text
                        if answer:
                            print('GEMINI MODEL USED:', candidate, flush=True)
                            break
                    except Exception as fallback_error:
                        print('GEMINI FALLBACK:', candidate, getattr(fallback_error,'code',None), flush=True)
                        if str(getattr(fallback_error,'code','')) not in ('404','429','503'):
                            raise
                if not answer:
                    raise first_error
        if not answer: raise ValueError('empty response')
        save(pages[page],answer)
    except Exception as e:
        code = getattr(e, 'code', None)
        status = getattr(e, 'status', None)
        print('GEMINI ERROR:', type(e).__name__, code, status, flush=True)
        st.error(t('Ошибка Gemini. Подробности в Logs.', 'Gemini қатесі. Толығырақ Logs бөлімінде.'))

def downloads(body,key):
    left,right=st.columns(2)
    with left: st.download_button('↓ TXT',body,file_name='metria_report.txt',key='txt_'+key,width='stretch')
    try:
        pdf=make_pdf(body)
        with right: st.download_button('↓ PDF',pdf,file_name='metria_report.pdf',mime='application/pdf',key='pdf_'+key,width='stretch')
    except Exception as e:
        print('PDF ERROR:',type(e).__name__,str(e),flush=True)
        with right: st.caption(t('PDF недоступен, используйте TXT.','PDF қолжетімсіз, TXT пайдаланыңыз.'))

if page=='home':
    st.markdown(f'<div class="hero"><div class="orange">ARCH X / INDUSTRIAL INTELLIGENCE</div><h1>{t("Строй разумно.","Ақылмен сал.")} <span class="orange">{t("Рассчитывай точно.","Дәл есепте.")}</span></h1><div class="subtitle">{t("Подбор, сравнение и расчёт строительных материалов.","Құрылыс материалдарын таңдау, салыстыру және есептеу.")}</div></div>',unsafe_allow_html=True)
    campus=components.declare_component('metria_campus',path=str(ROOT/'campus_component'))
    event=campus(lang=S.lang,key=f'campus_{S.epoch}',default=None)
    if isinstance(event,dict) and event.get('page') in pages and event.get('nonce')!=S.get('last_nonce'):
        S.last_nonce=event.get('nonce'); go(event['page']); st.rerun()
    st.subheader(t('Быстрый доступ','Жылдам қол жеткізу'))
    cols=st.columns(3)
    for i,p in enumerate(list(pages)[1:]):
        with cols[i%3]: st.button(icons[p]+' '+pages[p],key='quick_'+p,on_click=go,args=(p,),width='stretch')
else:
    descriptions={'selection':t('Опишите задачу — получите рекомендации из каталога.','Міндетті сипаттап, каталогтан ұсыныстар алыңыз.'),'compare':t('Сопоставьте материалы по назначению и условиям.','Материалдарды мақсаты мен шарттары бойынша салыстырыңыз.'),'calculator':t('Площадь × расход × запас.','Аудан × шығын × қор.'),'estimate':t('Соберите позиции и рассчитайте общий бюджет.','Материалдар тізімін жасап, жалпы бюджетті есептеңіз.'),'library':t('Каталог строительных материалов.','Құрылыс материалдарының каталогы.'),'assistant':t('Задайте вопрос о строительных материалах.','Құрылыс материалдары туралы сұрақ қойыңыз.'),'history':t('Ваши результаты за текущую сессию.','Ағымдағы сессия нәтижелері.')}
    st.markdown(f'<div class="module-head"><div class="module-code">METRIA / 0{list(pages).index(page)} / {page.upper()}</div><h1>{icons[page]} {pages[page]}</h1><p>{descriptions[page]}</p></div>',unsafe_allow_html=True)
    st.caption(t('Предварительные оценки. Проверяйте технические листы перед покупкой.','Алдын ала бағалау. Сатып аларда техникалық парақтарды тексеріңіз.'))
    if page=='library':
        q=st.text_input(t('Поиск','Іздеу')); f=db[db.astype(str).apply(lambda r:q.casefold() in ' '.join(r).casefold(),axis=1)] if q else db
        categories=sorted(f.category.unique())
        chosen_cat=st.selectbox(t('Категория','Санат'),['']+categories,format_func=lambda x:(catmap.get(x,x) if S.lang=='kz' else x) if x else t('Все категории','Барлық санаттар'))
        if chosen_cat: f=f[f.category==chosen_cat]
        st.caption(t('Найдено: ','Табылды: ')+str(len(f)))
        cols=st.columns(3)
        for i,(_,r) in enumerate(f.iterrows()):
            category=catmap.get(r.category,r.category) if S.lang=='kz' else r.category
            purpose=purposemap.get(r.purpose,r.purpose) if S.lang=='kz' else r.purpose
            status=t('Проверено','Тексерілген') if r.verification_status=='verified' else t('Не проверено','Тексерілмеген')
            with cols[i%3]: st.markdown(f'<div class="material-card"><small>{html.escape(str(category))}</small><h3>{html.escape(str(r["brand"])+" "+str(r["name"]))}</h3><p>{html.escape(str(purpose))}</p><span class="status">{status}</span></div>',unsafe_allow_html=True)
        with st.expander(t('Все характеристики','Барлық сипаттамалар')): st.dataframe(display(f),hide_index=True,width='stretch')
    elif page=='selection':
        with st.form('select'):
            task=st.text_area(t('Задача','Міндет')); area=st.number_input(t('Площадь, м²','Аудан, м²'),min_value=0.0); budget=st.number_input(t('Бюджет, ₸ (0 — неизвестен)','Бюджет, ₸ (0 — белгісіз)'),min_value=0.0); conditions=st.text_input(t('Условия эксплуатации','Пайдалану шарттары'))
            submit=st.form_submit_button(t('Подобрать','Таңдау'),type='primary',width='stretch')
        if submit:
            if task.strip(): ask(f'Task: {task}; area m2: {area or "unknown"}; budget KZT: {budget or "unknown"}; conditions: {conditions or "unknown"}')
            else: st.warning(t('Опишите задачу','Міндетті сипаттаңыз'))
    elif page=='compare':
        labels=(db.brand+' '+db.name).tolist(); selected=st.multiselect(t('Выберите 2–3 материала','2–3 материал таңдаңыз'),labels,max_selections=3)
        if selected:
            cols=st.columns(len(selected))
            for col,name in zip(cols,selected):
                with col:
                    st.metric(t('Материал','Материал'),name)
            st.dataframe(display(db[(db.brand+' '+db.name).isin(selected)]),hide_index=True,width='stretch')
        conditions=st.text_input(t('Задача и условия','Міндет және шарттар'))
        if st.button(t('Сравнить с ИИ','ЖИ арқылы салыстыру'),disabled=len(selected)<2): ask('Compare '+', '.join(selected)+'; task and conditions: '+conditions)
    elif page in ('calculator','estimate'):
        if page=='estimate' and S.estimate:
            st.dataframe(pd.DataFrame(S.estimate).rename(columns={'material':t('Материал','Материал'),'packs':t('Упаковки','Қаптама'),'price':t('Цена, ₸','Баға, ₸'),'total':t('Сумма, ₸','Сома, ₸')}),hide_index=True)
            total=sum(r['total'] for r in S.estimate); st.metric(t('Итого, ₸','Барлығы, ₸'),f'{total:,.2f}')
            downloads('\n'.join(f"{r['material']}: {r['packs']} × {r['price']} = {r['total']} KZT" for r in S.estimate)+f'\n{t("Итого","Барлығы")}: {total} KZT','estimate')
            if st.button(t('Очистить смету','Сметаны тазалау')): S.estimate=[]; st.rerun()
        labels=(db.brand+' '+db.name).tolist()
        material=st.selectbox(t('Материал','Материал'),labels+[t('Другой','Басқа')])
        match=db[(db.brand+' '+db.name)==material]
        r=match.iloc[0].to_dict() if len(match) else {}
        def num(k):
            try: return max(0.0,float(r.get(k,0)))
            except (ValueError,TypeError): return 0.0
        units=['kg','l','pcs','m2','m']
        u=r.get('unit','kg'); prefix=page+'_'+material
        a=st.number_input(t('Площадь, м²','Аудан, м²'),min_value=0.0)
        unit=st.selectbox(t('Единица расхода','Шығын бірлігі'),units,index=units.index(u) if u in units else 0,key=prefix+'_unit')
        rate=st.number_input(t('Расход на м²','м² шығыны'),min_value=0.0,value=num('consumption') if r.get('verification_status')=='verified' and unit==u else 0.0,format='%.3f',key=prefix+unit+'_rate')
        pack=st.number_input(t('Количество в упаковке','Қаптамадағы мөлшер'),min_value=0.0,value=num('package_size') if unit==u else 0.0,key=prefix+unit+'_pack')
        reserve=st.number_input(t('Запас, %','Қор, %'),min_value=0.0,max_value=100.0)
        price=st.number_input(t('Цена упаковки, ₸','Қаптама бағасы, ₸'),min_value=0.0,value=num('price_kzt') if unit==u else 0.0,key=prefix+unit+'_price')
        source=st.text_input(t('Источник расхода / цены','Шығын / баға дереккөзі'),value=' | '.join(filter(None,[r.get('source_url',''),r.get('price_source',''),r.get('price_date','')])),key=prefix+'_source')
        st.caption(r.get('purpose',''))
        st.caption(t('Проверьте условия расхода и фасовку. Цена ориентировочная; поля можно изменить.','Шығын шарттары мен қаптаманы тексеріңіз. Баға шамамен берілген; мәндерді өзгертуге болады.'))
        if a>0 and rate>0 and pack>0:
            qty=a*rate*(1+reserve/100); packs=math.ceil(qty/pack); total=packs*price
            m1,m2,m3=st.columns(3)
            m1.metric(t('Количество','Мөлшер'),f'{qty:.3f} {unit}'); m2.metric(t('Упаковки','Қаптама'),packs)
            m3.metric(t('Стоимость, ₸','Құны, ₸'),f'{total:,.2f}' if price else '—')
            st.caption(t('Заполнение закупленных упаковок','Сатып алынған қаптамалардың толуы'))
            st.progress(min(1.0,qty/(packs*pack)))
            body=f'{material}\n{a} × {rate} × (1 + {reserve}/100) = {qty:.3f} {unit}\nceil({qty:.3f} / {pack}) = {packs}\n'+(f'{packs} × {price} = {total:.2f} KZT' if price else t('Цена неизвестна','Баға белгісіз'))+'\n'+t('Источник (введён пользователем): ','Дереккөз (пайдаланушы енгізген): ')+source
            if st.button(t('Сохранить расчёт','Есепті сақтау')): save(pages[page],body)
            if st.button(t('Добавить в смету','Сметаға қосу'),disabled=price<=0): S.estimate.append(dict(material=material,packs=packs,price=price,total=total)); st.success(t('Добавлено','Қосылды')); st.rerun()
            if page=='calculator': downloads(body,'calc')
    elif page=='assistant':
        for message in S.chat:
            with st.chat_message(message['role']): st.markdown(message['text'])
        question=st.chat_input(t('Ваш вопрос','Сұрағыңыз'))
        if question:
            S.chat.append({'role':'user','text':question})
            with st.chat_message('user'): st.markdown(question)
            previous=len(S.history)
            context='\n'.join(m['role']+': '+m['text'] for m in S.chat[-8:])
            with st.chat_message('assistant'):
                ask(context)
                if len(S.history)>previous:
                    answer=S.history[-1]['body']; S.chat.append({'role':'assistant','text':answer}); st.markdown(answer)
        if page in S.results: downloads(S.results[page],page)
    elif page=='history':
        st.caption(t('История хранится в текущей сессии.','Тарих ағымдағы сессияда сақталады.'))
        for i,r in reversed(list(enumerate(S.history))):
            with st.expander(r['time']+' • '+r['title']): st.markdown(r['body']); downloads(r['body'],str(i))
        if st.button(t('Очистить историю','Тарихты тазалау')): S.history=[]; S.results={}; S.chat=[]; st.rerun()
    if page in ('selection','compare') and page in S.results:
        with st.container(key='result_panel'):
            st.caption(t('РЕЗУЛЬТАТ АНАЛИЗА','ТАЛДАУ НӘТИЖЕСІ'))
            st.markdown(S.results[page]); downloads(S.results[page],page)
    st.button(t('← На главную','← Басты бетке'),on_click=go,args=('home',))
st.markdown('<div class="footer">METRIA.AI © 2026 • ARCH X • АЖиОЗ 25-2</div>',unsafe_allow_html=True)
