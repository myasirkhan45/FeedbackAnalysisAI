"""FeedbackIQ. Place beside chains.py and run python -m streamlit run dashboard.py"""
import streamlit as st
from utils import clean_review, validate_review

st.set_page_config(page_title="FeedbackIQ · Review studio", page_icon="💬", layout="wide")
s = st.session_state
samples = {
    "Damaged order": "My headphones arrived three days late. The left earcup is cracked and I’d like a refund.",
    "Late delivery": "The jacket fits perfectly, but delivery took two weeks longer than promised.",
    "Happy customer": "My order arrived early and the handwritten thank-you note made my day!"
}
def fill(value):
    s.review = value
    for key in ("output", "draft", "source"):
        s.pop(key, None)

if "review" not in s:
    fill("")

def draw(markup):
    st.html(markup)

draw("""<style>
.stApp{background:#f5f5fc;color:#201f39;font-family:Inter,'Segoe UI',sans-serif}
header[data-testid=stHeader]{background:transparent;height:0}
.block-container{max-width:1150px;padding:2.4rem 2rem 4rem}
[data-testid=stVerticalBlock]{gap:.84rem}
[data-testid=stVerticalBlockBorderWrapper], [data-testid=stLayoutWrapper]{border-color:#e5e4f0}
.st-key-inputbox,.st-key-outputbox{background:white;border:1px solid #e6e5f1;border-radius:22px;padding:24px;box-shadow:0 8px 30px #20165706}
.top{display:flex;align-items:center;gap:10px;font-size:22px;font-weight:750;letter-spacing:-1px;margin-bottom:6px}
.logo{background:#6842ec;color:white;border-radius:12px;padding:3px 10px;font-size:21px}
.top small{margin-left:auto;color:#686582;font-size:12px;letter-spacing:0;font-weight:500}
.hero{position:relative;overflow:hidden;background:radial-gradient(ellipse at 80% 120%,#824ee6,transparent 58%),linear-gradient(106deg,#201847,#47279b);border-radius:23px;padding:32px 36px;color:white;margin-bottom:6px}
.hero svg{position:absolute;right:0;top:0;width:51%;height:100%}
.hero strong{display:block;position:relative;font-size:clamp(30px,4vw,44px);letter-spacing:-1.9px;line-height:1.16;margin:9px 0}
.hero span{position:relative;color:#e2dbff;font-size:15px}
.tag{font-size:11px;letter-spacing:1.8px;font-weight:700;color:#ccc0ff}
.heading{font-size:20px;font-weight:700;letter-spacing:-.6px;margin-bottom:3px}
.sub{font-size:13px;color:#706f88;line-height:1.55}
</style>""")

draw("""
<div class="top"><span class="logo">F</span> FeedbackIQ <small>Review studio</small></div>
<div class="hero"><div class="tag">CUSTOMER FEEDBACK</div>
<strong>Review analysis</strong>
<span>Identify issues, route feedback and draft a customer reply.</span></div>
""")

left, right = st.columns(2)
with left.container(key="inputbox"):
    draw('<div class="heading">Customer review</div>')
    st.caption("Try a sample or paste your own review.")
    for column, (label, sample) in zip(st.columns(len(samples)), samples.items()):
        column.button(label, on_click=fill, args=(sample,), width="stretch")
    review = st.text_area("Review", key="review", height=190,
                          placeholder="Paste customer feedback here…")
    st.caption(f"{len(review.split())} words · Enter 3–500 words. Analysis sends the review to Groq.")
    analyze, clear = st.columns([2, 1])
    clear.button("Clear", on_click=fill, args=("",), width="stretch")
    if analyze.button("Analyze review", type="primary", width="stretch"):
        if not validate_review(review):
            st.warning("Enter between 3 and 500 words.")
        else:
            try:
                with st.spinner("Analyzing review…"):
                    from chains import final_chain
                    result = final_chain.invoke({"review": clean_review(review)})
                s.output = result
                s.source = review
                s.draft = result["suggested_reply"]
            except Exception as exc:
                st.error(f"Analysis failed ({type(exc).__name__}). Check your Groq API key, connection and usage limits.")

with right.container(key="outputbox"):
    draw('<div class="heading">Analysis</div>')
    if s.get("source") != review:
        st.caption("Select Analyze review to see results for the current text.")
    else:
        result = s.output
        sentiment = result["sentiment"]
        complaints = result["complaints"]
        priority, department = st.columns([1, 2])
        priority.metric("Priority", result["priority"])
        department.metric("Department", result["department"])
        st.text(result["summary"])
        st.write("**Sentiment**", sentiment.sentiment, "·", sentiment.emotion)
        st.write("**Categories**", ", ".join(complaints.categories) or "None")
        flags = [label for label, active in (
            ("Product damaged", complaints.product_damage),
            ("Refund requested", complaints.refund_requested),
            ("Duplicate payment", complaints.duplicate_payment),
        ) if active]
        if flags:
            st.warning(" · ".join(flags))
        st.text_area("Suggested reply", key="draft", height=140)
        st.markdown("**Business recommendation**")
        st.text(result["recommendation"])
