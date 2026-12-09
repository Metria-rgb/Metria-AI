import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path
from PIL import Image, ImageDraw
import pandas as pd
import math, os, io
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
def t(ru,kz): return kz if S.lang=='kz' else ru
pages={'home':t('Главная','Басты бет'),'selection':t('Подбор материалов','Материалдарды таңдау'),'compare':t('Сравнение материалов','Материалдарды салыстыру'),'calculator':t('Калькуляторы','Калькуляторлар'),'estimate':t('Составление сметы','Смета жасау'),'library':t('Библиотека материалов','Материалдар кітапханасы'),'assistant':t('ИИ-консультант','ЖИ-кеңесші'),'history':t('История','Тарих')}
icons=dict(zip(pages,['◈','🧱','⚖️','📐','📋','📦','✦','📁']))
page=st.query_params.get('page','home')
if page not in pages: page='home'
def go(p):
    S.epoch+=1
    st.query_params['page']=p
st.markdown('''<style>.block-container{max-width:1400px;padding-top:2rem}.stApp{background:#111315}[data-testid="stSidebar"]{background:#191C1F;border-right:1px solid #36393C}.hero{background:linear-gradient(120deg,#24282C,#111315);border:1px solid #414549;border-left:4px solid #F79432;border-radius:16px;padding:22px 28px;margin-bottom:12px}.hero h1{font-size:clamp(26px,3vw,42px);margin:5px 0}.orange{color:#F79432}.subtitle{color:#A7ABB0}.stButton button{width:100%;min-height:44px;border-radius:10px}.stButton button:hover{border-color:#F79432;color:#F79432}.footer{text-align:center;color:#999;font-size:12px;padding:24px}</style>''',unsafe_allow_html=True)
with st.sidebar:
    st.image(icon,width=58)
    st.markdown('<h2>METRIA<span class="orange">.AI</span></h2>',unsafe_allow_html=True)
    st.caption('MATERIAL INTELLIGENCE')
    chosen=st.radio('RU / KZ',['ru','kz'],format_func=lambda x:'Русский' if x=='ru' else 'Қазақша',index=0 if S.lang=='ru' else 1,horizontal=True)
    if chosen!=S.lang:
        S.lang=chosen; st.rerun()
    for p,label in pages.items(): st.button(icons[p]+' '+label,key='nav_'+p,on_click=go,args=(p,),type='primary' if p==page else 'secondary',width='stretch')
    st.caption('ARCH X • АЖиОЗ 25-2')

@st.cache_data
def load(): return pd.read_csv(ROOT/'materials.csv',encoding='utf-8-sig',dtype=str,keep_default_na=False)
try: db=load()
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
    st.download_button('TXT',body,file_name='metria_report.txt',key='txt_'+key)
    try:
        from reportlab.pdfgen import canvas
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.lib.utils import simpleSplit
        font=next(p for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf'] if os.path.exists(p))
        pdfmetrics.registerFont(TTFont('Metria',font)); b=io.BytesIO(); c=canvas.Canvas(b); w,h=c._pagesize; y=h-48
        for paragraph in ('METRIA.AI | ARCH X\n'+body).splitlines():
            for line in simpleSplit(paragraph or ' ','Metria',10,w-80):
                if y<45: c.showPage(); y=h-48
                c.setFont('Metria',10); c.drawString(40,y,line); y-=15
        c.save(); st.download_button('PDF',b.getvalue(),file_name='metria_report.pdf',mime='application/pdf',key='pdf_'+key)
    except Exception: st.caption(t('PDF недоступен, используйте TXT.','PDF қолжетімсіз, TXT пайдаланыңыз.'))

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
    st.title(icons[page]+' '+pages[page])
    st.caption(t('Предварительные оценки. Проверяйте технические листы перед покупкой.','Алдын ала бағалау. Сатып аларда техникалық парақтарды тексеріңіз.'))
    if page=='library':
        q=st.text_input(t('Поиск','Іздеу')); f=db[db.astype(str).apply(lambda r:q.casefold() in ' '.join(r).casefold(),axis=1)] if q else db
        st.dataframe(display(f),hide_index=True,width='stretch')
    elif page=='selection':
        with st.form('select'):
            task=st.text_area(t('Задача','Міндет')); area=st.number_input(t('Площадь, м²','Аудан, м²'),min_value=0.0); budget=st.number_input(t('Бюджет, ₸ (0 — неизвестен)','Бюджет, ₸ (0 — белгісіз)'),min_value=0.0); conditions=st.text_input(t('Условия эксплуатации','Пайдалану шарттары'))
            submit=st.form_submit_button(t('Подобрать','Таңдау'))
        if submit:
            if task.strip(): ask(f'Task: {task}; area m2: {area or "unknown"}; budget KZT: {budget or "unknown"}; conditions: {conditions or "unknown"}')
            else: st.warning(t('Опишите задачу','Міндетті сипаттаңыз'))
    elif page=='compare':
        labels=(db.brand+' '+db.name).tolist(); selected=st.multiselect(t('Выберите 2–3 материала','2–3 материал таңдаңыз'),labels,max_selections=3)
        if selected: st.dataframe(display(db[(db.brand+' '+db.name).isin(selected)]),hide_index=True)
        conditions=st.text_input(t('Задача и условия','Міндет және шарттар'))
        if st.button(t('Сравнить с ИИ','ЖИ арқылы салыстыру'),disabled=len(selected)<2): ask('Compare '+', '.join(selected)+'; task and conditions: '+conditions)
    elif page in ('calculator','estimate'):
        if page=='estimate' and S.estimate:
            st.dataframe(pd.DataFrame(S.estimate).rename(columns={'material':t('Материал','Материал'),'packs':t('Упаковки','Қаптама'),'price':t('Цена, ₸','Баға, ₸'),'total':t('Сумма, ₸','Сома, ₸')}),hide_index=True)
            total=sum(r['total'] for r in S.estimate); st.metric(t('Итого, ₸','Барлығы, ₸'),f'{total:,.2f}')
            downloads('\n'.join(f"{r['material']}: {r['packs']} × {r['price']} = {r['total']} KZT" for r in S.estimate)+f'\n{t("Итого","Барлығы")}: {total} KZT','estimate')
            if st.button(t('Очистить смету','Сметаны тазалау')): S.estimate=[]; st.rerun()
        labels=(db.brand+' '+db.name).tolist(); material=st.selectbox(t('Материал','Материал'),labels+ [t('Другой','Басқа')]); a=st.number_input(t('Площадь, м²','Аудан, м²'),min_value=0.0); unit=st.selectbox(t('Единица расхода','Шығын бірлігі'),['kg','l','pcs']); rate=st.number_input(t('Расход на м² по техлисту','Техпарақ бойынша м² шығыны'),min_value=0.0,format='%.3f'); pack=st.number_input(t('Количество в упаковке (в той же единице)','Қаптамадағы мөлшер (сол бірлікпен)'),min_value=0.0); reserve=st.number_input(t('Запас, %','Қор, %'),min_value=0.0,max_value=100.0); price=st.number_input(t('Цена упаковки, ₸ (0 — неизвестна)','Қаптама бағасы, ₸ (0 — белгісіз)'),min_value=0.0); source=st.text_input(t('Источник расхода / цены','Шығын / баға дереккөзі'))
        st.caption(t('Значения вводятся пользователем; база пока не содержит подтверждённых расходов.','Мәндерді пайдаланушы енгізеді; дерекқорда расталған шығындар әзірге жоқ.'))
        if a>0 and rate>0 and pack>0:
            qty=a*rate*(1+reserve/100); packs=math.ceil(qty/pack); total=packs*price
            st.metric(t('Количество','Мөлшер'),f'{qty:.3f} {unit}'); st.metric(t('Упаковки','Қаптама'),packs)
            if price: st.metric(t('Стоимость, ₸','Құны, ₸'),f'{total:,.2f}')
            body=f'{material}\n{a} × {rate} × (1 + {reserve}/100) = {qty:.3f} {unit}\nceil({qty:.3f} / {pack}) = {packs}\n'+(f'{packs} × {price} = {total:.2f} KZT' if price else t('Цена неизвестна','Баға белгісіз'))+'\n'+t('Источник (введён пользователем): ','Дереккөз (пайдаланушы енгізген): ')+source
            if st.button(t('Сохранить расчёт','Есепті сақтау')): save(pages[page],body)
            if st.button(t('Добавить в смету','Сметаға қосу'),disabled=price<=0): S.estimate.append(dict(material=material,packs=packs,price=price,total=total)); st.success(t('Добавлено','Қосылды')); st.rerun()
            if page=='calculator': downloads(body,'calc')
    elif page=='assistant':
        question=st.text_area(t('Ваш вопрос','Сұрағыңыз'))
        if st.button(t('Отправить','Жіберу'),disabled=not question.strip()): ask(question)
    elif page=='history':
        st.caption(t('История хранится в текущей сессии.','Тарих ағымдағы сессияда сақталады.'))
        for i,r in reversed(list(enumerate(S.history))):
            with st.expander(r['time']+' • '+r['title']): st.markdown(r['body']); downloads(r['body'],str(i))
        if st.button(t('Очистить историю','Тарихты тазалау')): S.history=[]; S.results={}; st.rerun()
    if page in ('selection','compare','assistant') and page in S.results:
        st.markdown(S.results[page]); downloads(S.results[page],page)
    st.button(t('← На главную','← Басты бетке'),on_click=go,args=('home',))
st.markdown('<div class="footer">METRIA.AI © 2026 • ARCH X • АЖиОЗ 25-2</div>',unsafe_allow_html=True)
