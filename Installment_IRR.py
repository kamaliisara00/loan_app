import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import altair as alt

st.set_page_config(page_title="محاسبه اقساط و درصد سود مرکب وام", layout="centered")
st.title("💰 ماشین حساب وام و درصد سود مرکب")

st.write("این ابزار اقساط وام و درصد سود مرکب ماهانه (IRR) را محاسبه می‌کند.")

# --- Inputs ---
col1, col2 = st.columns(2)
with col1:
    loan_amount = st.number_input("💵 مقدار وام (تومان)", min_value=0.0, value=1000000.0, step=100000.0)
    n_periods = st.number_input("🔢 تعداد اقساط", min_value=1, value=12, step=1)
with col2:
    annual_rate_percent = st.number_input("📈 سود وام سالانه (%)", min_value=0.0, value=18.0, step=0.1)
    period_months = st.number_input("🕓 مدت هر قسط (ماه)", min_value=1.0, value=1.0, step=0.5)

# --- Derived monthly rate ---
monthly_rate = annual_rate_percent * period_months/ 12 / 100

# --- Calculate installment amount (standard amortization) ---
if loan_amount > 0 and n_periods > 0:
    if monthly_rate == 0:
        installment = loan_amount / n_periods
    else:
        installment = loan_amount * (monthly_rate * (1 + monthly_rate) ** n_periods) / ((1 + monthly_rate) ** n_periods - 1)

    st.markdown(f"### 💰 مبلغ هر قسط: **{installment:,.0f} تومان**")

    # --- Build cash flow series ---
    cashflows = []
    today = datetime.today()
    cashflows.append((today, -loan_amount))  # Loan paid out
    for i in range(1, int(n_periods) + 1):
        date = today + pd.DateOffset(months=i * period_months)
        cashflows.append((date, installment))

    # --- NPV & IRR functions ---
    def npv(rate, cashflows):
        total = 0.0
        base_date = cashflows[0][0]
        for date, amount in cashflows:
            t_months = (date - base_date).days / 30
            total += amount / ((1 + rate) ** t_months)
        return total

    def approximate_irr(cashflows):
        rates = np.arange(0.0, 20.01, 0.01)
        npvs = []
        best_rate = None
        min_abs_npv = float("inf")
        for r_percent in rates:
            r = r_percent / 100
            val = npv(r, cashflows)
            npvs.append(val)
            if abs(val) < min_abs_npv:
                min_abs_npv = abs(val)
                best_rate = r_percent
        return best_rate, npvs, rates

    # --- Calculate IRR ---
    st.markdown("<h3 style='color:blue; text-align:center;'>محاسبه درصد سود مرکب (IRR)</h3>", unsafe_allow_html=True)
    if st.button("🚀 محاسبه IRR"):
        irr, npvs, rates = approximate_irr(cashflows)
        st.success(f"✅ درصد سود مرکب ماهانه (تقریبی): {irr:.2f}%")
        #st.write(f"NPV در این نرخ: {npv(irr/100, cashflows):.2f}")

else:
    st.warning("لطفاً تمام مقادیر وام را وارد کنید.")
