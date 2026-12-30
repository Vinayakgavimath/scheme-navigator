import streamlit as st
from scheme_navigator.engine import evaluate, normalize_tristate_answer, validate_profile

st.set_page_config(page_title="Scheme Navigator | Working MVP", page_icon="🧭", layout="wide")
st.title("Scheme Navigator")
st.caption("Working MVP | Central Government and Karnataka schemes | Research snapshot: 26 Dec 2026")
st.warning("This tool provides preliminary guidance only. It does not determine eligibility, approve loans, guarantee subsidies, or submit applications. Always verify current rules with the official authority or lender.")

def add_tristate_answer(profile, field, answer):
    provided, value = normalize_tristate_answer(answer)
    if provided:
        profile[field] = value

with st.form("business_profile"):
    st.subheader("Tell us about the business")
    c1,c2 = st.columns(2)
    with c1:
        activity=st.text_input("What does the business make or sell?", placeholder="e.g. garments, grocery retail, software services")
        enterprise=st.selectbox("Current Udyam classification", ["Not provided","Not sure","Micro","Small","Medium"])
        enterprise_verified=st.selectbox("Is this classification verified against the current Udyam record?", ["Not provided","Not sure","Yes","No"])
        udyam=st.selectbox("Does the business have a valid Udyam registration?", ["Not provided","Not sure","Yes","No"])
        manufacturing=st.selectbox("Is the business mainly engaged in manufacturing?", ["Not provided","Not sure","Yes","No"])
        income=st.selectbox("Is it an income-generating business activity?", ["Not provided","Not sure","Yes","No"])
        state=st.selectbox("Where is the business located?", ["Not provided","Not sure","Karnataka","Other state"])
    with c2:
        loan=st.number_input("Expected loan amount (₹ lakh), if any", min_value=0.0, value=0.0, step=0.5)
        tarun=st.selectbox("If seeking more than ₹10 lakh under MUDRA, has an earlier Tarun loan been successfully repaid?", ["Not provided","Not sure","Yes","No","Not applicable"])
        lender=st.selectbox("Is a participating lender / bank identified for the credit facility?", ["Not provided","Not sure","Yes","No"])
        industrial=st.selectbox("Is the activity an eligible industrial activity under Karnataka policy?", ["Not provided","Not sure","Yes","No"])
        investment=st.selectbox("Investment situation", ["Not provided","Not sure","New unit / new investment planned","Expansion / modernisation with additional new assets","Existing operations only","No investment planned"])
        assets=st.selectbox("Are qualifying new fixed assets being purchased / installed?", ["Not provided","Not sure","Yes","No"])
        zone=st.selectbox("Have the exact taluk and official policy zone been confirmed?", ["Not provided","Not sure","Yes","No"])
        guidelines=st.selectbox("Have the current operative guideline conditions and timing been verified?", ["Not provided","Not sure","Yes","No"])
    submitted=st.form_submit_button("Find relevant schemes", type="primary")

if submitted:
    p={"activity":activity,"loan_amount_lakh":loan if loan>0 else None}
    if enterprise != "Not provided":
        p["enterprise_size"]=None if enterprise=="Not sure" else enterprise
    add_tristate_answer(p,"enterprise_size_verified",enterprise_verified)
    for field, answer in (
        ("udyam",udyam),
        ("manufacturing",manufacturing),
        ("income_generating",income),
        ("participating_lender",lender),
        ("industrial_activity",industrial),
        ("qualifying_new_assets",assets),
        ("zone_confirmed",zone),
        ("guidelines_verified",guidelines),
    ):
        add_tristate_answer(p,field,answer)
    if state == "Not sure":
        p["state"]=None
    elif state not in ("Not provided",):
        p["state"]=state
    if tarun != "Not applicable":
        add_tristate_answer(p,"prior_tarun_repaid",tarun)
    if investment == "Not sure":
        p["investment_stage"]=None
    elif investment != "Not provided":
        p["investment_stage"]=investment
    errors=validate_profile(p)
    if errors:
        for e in errors: st.error(e)
    else:
        st.subheader("Your preliminary results")
        st.caption("A potential match is a reason to investigate, not a finding of eligibility.")
        for item in evaluate(p):
            with st.container(border=True):
                st.markdown(f"### {item['scheme']['name']}")
                st.markdown(f"**{item['status']}**")
                st.write(item['scheme']['summary'])
                st.write("**Published support**", item['scheme']['benefit'])
                st.write("**Checks**")
                for k,v in item['checks'].items():
                    detail=item.get("check_details",{}).get(k)
                    suffix=f" — {detail}" if detail else ""
                    st.write(f"• {k}: **{v}**{suffix}")
                for r in item['reasons']: st.info(r)
                st.write("**Suggested next steps**")
                for step in item['next_steps']: st.write(f"• {step}")
                st.link_button("Open official scheme source", item['scheme']['url'])
        st.info("The MSME Innovative IPR component is intentionally not shown in live matches because current operational rules and intake were not fully revalidated in the research catalogue.")

st.divider()
st.caption("Prototype status: functional rules-first MVP. Scheme catalogue is a limited research snapshot, not a live government feed. Last checked date and source freshness must be reviewed before public launch.")
