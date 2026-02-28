import streamlit as st
import numpy as np
import pandas as pd
from models import SalesLead, PRODUCTS, COMPONENTS, BOM_MATRIX
from defaults import get_default_leads
from simulation import run_simulation
from charts import make_fan_chart, compute_percentiles, get_series, MONTH_LABELS

st.set_page_config(page_title="S&OP Monte Carlo Simulator", layout="wide")
st.title("S&OP Monte Carlo Demand Simulator")

# Initialize leads in session state
if "leads" not in st.session_state:
    st.session_state.leads = get_default_leads()

# --- Instructions ---
with st.expander("Instructions", expanded=False):
    st.markdown("""
This tool helps you decide how much material to commit to when component lead times
exceed your sales forecast certainty window.

**How it works:**
1. Define your **sales leads** below — each lead has a close probability, a per-model monthly demand schedule, and a time uncertainty (how many months the ramp might shift).
2. Click **Run Simulation** to run 10,000 Monte Carlo iterations. Each iteration randomly decides whether each lead closes (Bernoulli) and how much its schedule delays (uniform over the uncertainty window).
3. The chart shows the **median** demand plus a confidence band (low/high) so you can see the range of likely outcomes for total units, individual models, or components after BOM explosion.

Use this to find the right commitment level — enough to cover probable demand without over-ordering against unlikely scenarios.
""")

# --- BOM Reference ---
with st.expander("Bill of Materials (BOM)", expanded=False):
    bom_df = pd.DataFrame(
        BOM_MATRIX.astype(int),
        index=PRODUCTS,
        columns=COMPONENTS,
    )
    st.table(bom_df)

# --- Top: Sales Lead Editor ---
st.header("Sales Leads")

col_add, _ = st.columns([1, 5])
with col_add:
    if st.button("Add Lead", type="secondary"):
        st.session_state.leads.append(SalesLead(
            name=f"New Lead {len(st.session_state.leads) + 1}",
            probability=0.50,
            demand_by_model={p: [0] * 12 for p in PRODUCTS},
            time_uncertainty=0,
        ))
        st.rerun()

leads_to_remove = []
for idx, lead in enumerate(st.session_state.leads):
    with st.expander(lead.name, expanded=False):
        # Top row: name, probability, time uncertainty, remove button
        c_name, c_prob, c_tu, c_rm = st.columns([3, 2, 2, 1])
        with c_name:
            lead.name = st.text_input("Name", lead.name, key=f"name_{idx}")
        with c_prob:
            lead.probability = st.slider(
                "Probability", 0.0, 1.0, lead.probability,
                step=0.05, key=f"prob_{idx}",
            )
        with c_tu:
            lead.time_uncertainty = st.slider(
                "Time uncertainty (months)", 0, 6, lead.time_uncertainty,
                key=f"tu_{idx}",
            )
        with c_rm:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Remove", key=f"rm_{idx}"):
                leads_to_remove.append(idx)

        # Demand table: models as rows, months as columns
        # Build a dataframe for display/editing
        demand_df = pd.DataFrame(
            {m: [lead.demand_by_model.get(p, [0]*12)[i] for p in PRODUCTS]
             for i, m in enumerate(MONTH_LABELS)},
            index=PRODUCTS,
        )
        edited = st.data_editor(
            demand_df,
            use_container_width=True,
            key=f"demand_{idx}",
            num_rows="fixed",
        )
        # Write back edited values
        for p_idx, product in enumerate(PRODUCTS):
            lead.demand_by_model[product] = [int(edited.iloc[p_idx, m]) for m in range(12)]

for idx in sorted(leads_to_remove, reverse=True):
    st.session_state.leads.pop(idx)
if leads_to_remove:
    st.rerun()

# --- Simulation Controls & Chart ---
st.divider()

col_run, col_cat, col_item, col_cum, col_ci = st.columns([1.2, 1.2, 1.5, 1.2, 1.5])

with col_run:
    run_clicked = st.button("Run Simulation", type="primary", use_container_width=True)

with col_cat:
    category = st.selectbox("View", ["Total Units", "Units by Model", "Components"])

with col_item:
    if category == "Units by Model":
        item = st.selectbox("Model", PRODUCTS)
    elif category == "Components":
        item = st.selectbox("Component", COMPONENTS)
    else:
        item = "Total"
        st.selectbox("Item", ["All Models (summed)"], disabled=True)

with col_cum:
    cumulative = st.radio("Aggregation", ["Cumulative", "Per Month"], horizontal=True) == "Cumulative"

with col_ci:
    ci_width = st.slider("Confidence Interval", 0.0, 1.0, 0.65, step=0.05)

if run_clicked:
    result = run_simulation(st.session_state.leads)
    st.session_state.sim_result = result

if "sim_result" in st.session_state:
    result = st.session_state.sim_result

    fig = make_fan_chart(result, category, item, cumulative, ci_width)
    st.plotly_chart(fig, use_container_width=True)

    # Summary stats table
    st.subheader("Summary — Annual Totals")
    data = get_series(result, category, item)  # (n_iter, 12)
    annual = data.sum(axis=1)  # (n_iter,)
    lower_pct = (1 - ci_width) / 2 * 100
    upper_pct = (1 + ci_width) / 2 * 100

    label = item if category != "Total Units" else "Total Units"
    stats = {
        "Item": [label],
        "Median": [f"{np.percentile(annual, 50):.0f}"],
        f"P{lower_pct:.0f}": [f"{np.percentile(annual, lower_pct):.0f}"],
        f"P{upper_pct:.0f}": [f"{np.percentile(annual, upper_pct):.0f}"],
    }
    st.table(stats)
else:
    st.info("Configure your sales leads above, then click **Run Simulation**.")
