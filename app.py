import streamlit as st
import pandas as pd
from datetime import datetime, date, time, timedelta
from pathlib import Path
import uuid, base64, random

st.set_page_config(page_title="ContentForge 7.3 • AI Planner Deluxe", page_icon="🍏", layout="wide")

with open("assets/theme.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def init_state():
    if "brand" not in st.session_state:
        st.session_state.brand = {"name":"Print Nest","niche":"moda sustentável","tone":"profissional"}
    if "plan" not in st.session_state:
        st.session_state.plan = "Starter"
    if "credits" not in st.session_state:
        st.session_state.credits = {"text":100, "image":0}
    if "posts" not in st.session_state:
        st.session_state.posts = []
    if "events" not in st.session_state:
        st.session_state.events = []
    if "gates" not in st.session_state:
        st.session_state.gates = {}

def apply_plan(plan:str):
    if plan == "Starter":
        st.session_state.credits = {"text":100, "image":0}
        gates = dict(scripts=False, export_ics=False, hashtag_pro=False, thumbnails=False, virality_adv=False, ai_schedule=False)
    elif plan == "Pro":
        st.session_state.credits = {"text":300, "image":20}
        gates = dict(scripts=True, export_ics=True, hashtag_pro=True, thumbnails=True, virality_adv=True, ai_schedule=False)
    else:
        st.session_state.credits = {"text":1000, "image":60}
        gates = dict(scripts=True, export_ics=True, hashtag_pro=True, thumbnails=True, virality_adv=True, ai_schedule=True)
    st.session_state.gates = gates

def platform_pill(p):
    cls = "ig" if p=="instagram" else ("tt" if p=="tiktok" else "li")
    return f"<span class='pill {cls}'>{p}</span>"

def kpi_score(copy:str, tone:str, variant:int)->dict:
    random.seed(len(copy) + variant*17)
    vir = round(7.1 + random.uniform(-0.6, 1.2) + (0.2 if "!" in copy else 0), 2)
    fit = 8.7 if tone in ("premium","profissional") else 8.2
    score = round(vir*0.6 + fit*0.4, 2)
    uplift = round(max(0.0, (vir-7.0)*3.2 + (fit-7.0)*2.1), 1)
    reach = int(1200 * (1+uplift/100))
    return {"virality":vir, "brand_fit":fit, "score":score, "uplift_pct":uplift, "reach":reach}

def suggest_time(platform:str)->time:
    if platform=="instagram": return time(12, 30)
    if platform=="tiktok":    return time(18, 45)
    if platform=="linkedin":  return time(9, 15)
    return time(18, 0)

def gen_hashtags(niche:str, pro:bool)->list:
    base = [niche.split(" ")[0], "tendencias","dicas","howto","ootd","looks","viral","2025","loja","promo","insider","novidades"]
    random.shuffle(base)
    tags = [f"#{t}" for t in base[:10]]
    scored = [{"tag":t, "score": round(8.8 - (i*0.15),2)} for i,t in enumerate(tags)]
    if pro:
        for i,x in enumerate(scored):
            if i<3: x["reco"]=True
    return scored

def ideas_variations(n:int, brand:str, niche:str, tone:str, brief:str, platforms:list, hashtag_pro:bool):
    archetypes = [
        "Educacional rápido (3 dicas práticas)",
        "Storytelling curto (origem da marca / bastidores)",
        "Promo com urgência ética (últimas vagas / stock limitado)",
        "Prova social (testemunho / resultado antes-depois)",
        "Pergunta ao público (CTA nos comentários)",
        "Trend adaptada ao nicho (hook + twist)",
        "Lista de erros comuns (evita estes 3)",
        "Tutorial em 30s (passo-a-passo)"
    ]
    posts=[]
    for i in range(n):
        platform = random.choice(platforms)
        style = random.choice(archetypes)
        short_title = (brief.split('.')[0][:54].capitalize() if brief else f"{niche.capitalize()} • {style.split('(')[0].strip()}")
        title = f"{platform.title()} — {short_title}"
        copy = f"{brand} • {niche} • tom {tone}. {style}. "
        if brief: copy += f"Objetivo: {brief.strip()}."
        tags_scored = gen_hashtags(niche, hashtag_pro)
        tags = [x["tag"] for x in tags_scored[:3]]
        kpis = kpi_score(copy, tone, i+1)
        posts.append({
            "id": str(uuid.uuid4()),
            "platform": platform,
            "title": title,
            "copy": copy,
            "hashtags": tags,
            "kpis": kpis
        })
    if posts:
        best = max(posts, key=lambda x: x["kpis"]["score"])["id"]
        for p in posts: p["reco"] = (p["id"]==best)
    return posts

def dl_link(name:str, data:bytes, mime:str):
    b64 = base64.b64encode(data).decode()
    st.markdown(f'<a download="{name}" href="data:{mime};base64,{b64}" target="_blank">📥 {name}</a>', unsafe_allow_html=True)

# Init
init_state()
apply_plan(st.session_state.get("plan","Starter"))

# Sidebar
with st.sidebar:
    st.title("ContentForge 7.3 🍏")
    st.caption("Apple-clean • IA Planner Deluxe")
    st.subheader("Perfil de marca")
    st.session_state.brand["name"]  = st.text_input("Nome", st.session_state.brand["name"])
    st.session_state.brand["niche"] = st.text_input("Nicho", st.session_state.brand["niche"])
    st.session_state.brand["tone"]  = st.selectbox("Tom", ["casual","profissional","premium"], index=["casual","profissional","premium"].index(st.session_state.brand["tone"]))
    st.subheader("Plano")
    plan = st.selectbox("Plano", ["Starter","Pro","Prime"], index=["Starter","Pro","Prime"].index(st.session_state.plan))
    if plan != st.session_state.plan:
        st.session_state.plan = plan
        apply_plan(plan)
    c1,c2 = st.columns(2)
    c1.metric("Créditos texto", st.session_state.credits["text"])
    c2.metric("Créditos imagem", st.session_state.credits["image"])

st.title("Painel")
st.markdown(f"""
<div class='grid2'>
  <div class='kpi'><div class='small'>Marca</div><h2>{st.session_state.brand['name']}</h2></div>
  <div class='kpi'><div class='small'>Nicho</div><h2>{st.session_state.brand['niche']}</h2></div>
</div>
""", unsafe_allow_html=True)

tab_gen, tab_plan, tab_perf, tab_export = st.tabs(["✨ Gerar", "📅 Planner", "📈 Performance", "⬇️ Export"])

# Generate
with tab_gen:
    st.subheader("Geração inteligente")
    col1,col2 = st.columns([3,1])
    with col1:
        platforms = st.multiselect("Plataformas", ["instagram","tiktok","linkedin"], default=["instagram","tiktok"])
        brief = st.text_input("O que queres comunicar hoje?", placeholder="Ex.: Lançamento de coleção cápsula…")
    with col2:
        per_platform = st.slider("Ideias por plataforma", 1, 5, 3)
        want_scripts = st.checkbox("Gerar roteiro (Pro+)", value=True if st.session_state.gates["scripts"] else False, disabled=not st.session_state.gates["scripts"])

    st.markdown("<div class='small'>Hashtag Miner (top 5 • ⭐ recomendado)</div>", unsafe_allow_html=True)
    top5 = gen_hashtags(st.session_state.brand["niche"], st.session_state.gates["hashtag_pro"])[:5]
    st.write(" ".join([f"`{t['tag']}`" + (" ⭐" if t.get('reco') else "") for t in top5]))

    if st.button("⚡ Gerar agora", type="primary"):
        total_need = len(platforms)*per_platform
        if st.session_state.credits["text"] < total_need:
            st.error(f"Créditos de texto insuficientes ({st.session_state.credits['text']} < {total_need}).")
        else:
            st.session_state.credits["text"] -= total_need
            posts = ideas_variations(total_need, st.session_state.brand["name"], st.session_state.brand["niche"], st.session_state.brand["tone"], brief, platforms, st.session_state.gates["hashtag_pro"])
            if want_scripts:
                for p in posts:
                    p["script"] = f"Roteiro:\n1) Hook forte sobre {st.session_state.brand['niche']}.\n2) Mostrar benefício real.\n3) CTA claro (comenta/segue)."
            st.session_state.posts = posts
            st.success("Conteúdo gerado.")

    for it in st.session_state.posts:
        with st.container():
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            title = f"**{it['title']}** {platform_pill(it['platform'])}"
            if it.get("reco"): title += " <span class='badge reco'>🌟 Nossa recomendação</span>"
            st.markdown(title, unsafe_allow_html=True)
            st.write(it["copy"])
            if it.get("script"):
                st.caption(it["script"])
            st.caption("Hashtags: " + " ".join([f"`{h}`" for h in it["hashtags"]]))
            c1,c2,c3 = st.columns(3)
            c1.metric("Virality", it["kpis"]["virality"]); c2.metric("Brand-fit", it["kpis"]["brand_fit"]); c3.metric("Score", it["kpis"]["score"])
            d1,d2 = st.columns(2)
            d1.write(f"📈 +Engajamento estimado: **~{it['kpis']['uplift_pct']}%**"); d2.write(f"👀 Alcance potencial: **{it['kpis']['reach']:,}**".replace(",", "."))
            st.markdown("<hr/>", unsafe_allow_html=True)
            st.caption("Adicionar ao calendário")
            colA,colB,colC = st.columns(3)
            with colA: d = st.date_input("Dia", value=date.today())
            with colB: h = st.time_input("Hora (sugestão IA)", value=suggest_time(it["platform"]))
            with colC: dur = st.number_input("Duração (min)", 10, 180, 45, step=5, key=f"dur_{it['id']}")
            if st.button("➕ Adicionar", key=f"add_{it['id']}"):
                start = datetime.combine(d, h)
                end = start + timedelta(minutes=int(dur))
                st.session_state.events.append({
                    "id": str(uuid.uuid4()), "title": it["title"],
                    "start": start.strftime("%Y-%m-%d %H:%M"), "end": end.strftime("%Y-%m-%d %H:%M"),
                    "platform": it["platform"], "score": it["kpis"]["score"],
                    "notes": it["copy"][:400]
                })
                st.success("Adicionado ao calendário.")
            st.markdown("</div>", unsafe_allow_html=True)

# Planner
with tab_plan:
    st.subheader("Planner semanal (cores por plataforma + detalhe)")
    if not st.session_state.events:
        st.info("Ainda sem eventos. Adiciona a partir das ideias na aba ✨ Gerar.")
    else:
        rows=[]
        for e in st.session_state.events:
            dt_s = datetime.strptime(e["start"], "%Y-%m-%d %H:%M")
            rows.append({"Dia": dt_s.date().isoformat(), "Hora": dt_s.strftime("%H:%M"), "Título": e["title"], "Plataforma": e["platform"], "Score": e["score"], "ID": e["id"]})
        df = pd.DataFrame(rows).sort_values(["Dia","Hora"])
        st.dataframe(df[["Dia","Hora","Título","Plataforma","Score"]], use_container_width=True, hide_index=True)

        st.markdown("### Detalhe / Editar")
        labels = [f"{r['Dia']} {r['Hora']} • {r['Título']}" for _, r in df.iterrows()]
        sel = st.selectbox("Escolhe um evento", labels)
        idx = labels.index(sel)
        e = [x for x in st.session_state.events if x["id"]==df.iloc[idx]["ID"]][0]

        pill = platform_pill(e["platform"])
        st.markdown(f"**{e['title']}** {pill}", unsafe_allow_html=True)
        st.caption(f"Score: {e['score']}")
        st.write(e.get("notes",""))

        colE1,colE2,colE3 = st.columns(3)
        with colE1: new_day = st.date_input("Dia", value=datetime.strptime(e["start"], "%Y-%m-%d %H:%M").date(), key=f"d{e['id']}")
        with colE2: new_time = st.time_input("Hora", value=datetime.strptime(e["start"], "%Y-%m-%d %H:%M").time(), key=f"t{e['id']}")
        with colE3: new_dur = st.number_input("Duração (min)", 10, 180, 45, step=5, key=f"du{e['id']}")
        note = st.text_area("Notas", value=e.get("notes",""), key=f"n{e['id']}")
        c1,c2 = st.columns(2)
        if c1.button("💾 Guardar", key=f"s{e['id']}"):
            start = datetime.combine(new_day, new_time)
            end = start + timedelta(minutes=int(new_dur))
            e["start"] = start.strftime("%Y-%m-%d %H:%M")
            e["end"] = end.strftime("%Y-%m-%d %H:%M")
            e["notes"] = note
            st.success("Atualizado.")
        if c2.button("🗑️ Remover", key=f"r{e['id']}"):
            st.session_state.events = [x for x in st.session_state.events if x["id"]!=e["id"]]
            st.success("Removido.")

# Performance
with tab_perf:
    st.subheader("Performance (percepção realista)")
    posts = st.session_state.posts
    if not posts:
        st.info("Sem dados ainda. Gera conteúdo primeiro.")
    else:
        df = pd.DataFrame([{"Título":p["title"], "Plataforma":p["platform"], "Virality":p["kpis"]["virality"], "Brand-fit":p["kpis"]["brand_fit"], "Score":p["kpis"]["score"], "Alcance":p["kpis"]["reach"]} for p in posts])
        c1,c2,c3 = st.columns(3)
        c1.metric("Score médio", round(df["Score"].mean(),2))
        c2.metric("Virality média", round(df["Virality"].mean(),2))
        c3.metric("Alcance total", f"{int(df['Alcance'].sum()):,}".replace(",", "."))
        st.dataframe(df, use_container_width=True, hide_index=True)

# Export
with tab_export:
    st.subheader("Exportar")
    if st.button("Gerar CSV de posts"):
        if not st.session_state.posts: st.warning("Sem posts.")
        else:
            df = pd.DataFrame(st.session_state.posts)
            csv = df.to_csv(index=False).encode("utf-8")
            dl_link("contentforge_posts.csv", csv, "text/csv")
    if st.session_state.gates.get("export_ics", False):
        if st.button("Gerar .ics (calendário)"):
            if not st.session_state.events: st.warning("Sem eventos.")
            else:
                lines = ["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//ContentForge//PT-PT//"]
                for e in st.session_state.events:
                    dtstart = datetime.strptime(e["start"], "%Y-%m-%d %H:%M").strftime("%Y%m%dT%H%M00")
                    dtend   = datetime.strptime(e["end"],   "%Y-%m-%d %H:%M").strftime("%Y%m%dT%H%M00")
                    lines += ["BEGIN:VEVENT", f"UID:{e['id']}@contentforge",
                              f"DTSTART:{dtstart}", f"DTEND:{dtend}",
                              f"SUMMARY:{e['title']}", f"DESCRIPTION:{e.get('notes','')}", "END:VEVENT"]
                lines += ["END:VCALENDAR"]
                data = "\r\n".join(lines).encode("utf-8")
                dl_link("contentforge_calendar.ics", data, "text/calendar")
    else:
        st.info("Export .ics disponível em **Pro** e **Prime**. 🔒")

st.markdown("<div class='small'>© 2025 ContentForge — PT-PT • v7.3 (AI Planner Deluxe)</div>", unsafe_allow_html=True)
