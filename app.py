import streamlit as st
from fpdf import FPDF
import tempfile
import json

st.title("🧾 ITR Reporting Wizard")

st.info("""
Welcome! This wizard helps you collect all necessary information for your Income Tax Return (ITR) or IDEA filing.
Each section has friendly tips and examples. Don't worry if you are not sure—just follow the instructions!
""")

with st.form("itr_form"):
    st.header("Purpose of Filing")
    st.caption("""
    **Why are you generating this report?**
    - Select the main reason so we can tailor your summary and tips.
    """)
    idea_purpose = st.selectbox(
        "Purpose / IDEA",
        [
            "Annual ITR (Salary Only)",
            "Freelance or Business Income",
            "Investment Income",
            "Revision/Correction",
            "Other (Specify Below)"
        ],
        help="Tell us why you are filling this form. This helps us provide more relevant output and tips."
    )
    other_purpose = ""
    if idea_purpose == "Other (Specify Below)":
        other_purpose = st.text_input("Please specify your purpose", help="E.g., NRI return, Capital Gains, etc.")

    # Add Nature of Employment and Tax Regime Option **inside** the form
    nature = st.selectbox(
        "Nature of Employment",
        ["Central Govt", "State Govt", "PSU Employee", "Private Sector", "Pensioner", "Other"],
        help="Select as per your income source (e.g., private, govt, etc.)"
    )
    opt_out = st.checkbox(
        "Opt-out of New Tax Regime (Section 115BAC)",
        help="Select if you are choosing the old tax regime."
    )

    st.header("Personal Information")
    st.caption("""
    Enter your details as per your PAN card.  
    _(All fields are required for the official ITR utility!)_
    """)
    pan = st.text_input(
        "PAN",
        help="Your Permanent Account Number—10-digit alphanumeric code (e.g., ABCDE1234F)."
    )
    full_name = st.text_input(
        "Full Name",
        help="Enter your name exactly as it appears on your PAN card."
    )
    dob = st.date_input(
        "Date of Birth",
        help="Your DOB is required for verification and tax calculation."
    )
    email = st.text_input(
        "Email Address",
        help="Government will send all tax-related emails here. Use an active address."
    )
    mobile = st.text_input(
        "Mobile Number",
        help="Enter a valid mobile for OTPs and refund status updates."
    )
    address = st.text_area(
        "Address",
        help="Residential address. If you moved this year, enter your current address."
    )

    st.header("Filing Details")
    st.caption("""
    - **Assessment Year:** Year for which you are filing taxes (AY 2024-25 is for income earned in FY 2023-24).
    - **Filing Status:** Most users will select 'Individual - Resident'.
    """)
    assessment_year = st.selectbox(
        "Assessment Year",
        ["2024-25", "2023-24", "2022-23"],
        help="Select the assessment year (the year after you earned your income)."
    )
    filing_status = st.selectbox(
        "Filing Status",
        ["Individual - Resident", "Individual - Non Resident", "HUF"],
        help="Choose 'Resident' if you lived in India for at least 182 days in the year."
    )

    st.header("Income Details")
    st.info("""
    **Salary Income:** Total salary received (before deductions) for the year.  
    _Example: If you had two jobs, add up both salaries._
    """)
    salary = st.number_input(
        "Salary Income (₹)", min_value=0,
        help="Gross salary as per Form 16 or salary slips."
    )
    st.caption("""
    **House Property Income:** If you received rent, enter total rent minus property taxes.  
    If you do not have rental income, enter 0.
    """)
    house_income = st.number_input(
        "House Property Income (₹)", min_value=0,
        help="Rental income received, minus any property tax paid."
    )
    st.caption("""
    **Other Income:** Includes bank interest, FD interest, freelance, honorarium, etc.
    """)
    other_income = st.number_input(
        "Other Income (₹)", min_value=0,
        help="Sum of all other incomes (e.g., savings interest, freelance work, etc.)"
    )
    agri_income = st.number_input(
        "Agricultural Income (₹, if any, <= 5000)", min_value=0, max_value=5000,
        help="Income from agriculture. Enter 0 if not applicable (Max ₹5,000 for ITR-1)."
    )

    st.header("Deductions")
    st.info("""
    - **Section 80C:** Savings/investments (PF, PPF, LIC, ELSS, home loan principal, etc). Max: ₹1,50,000.
    - **Section 80D:** Health insurance premiums for self/family.  
    Enter total paid; claimable amount depends on your age and family members.
    """)
    deduction_80c = st.number_input(
        "Section 80C (PF, ELSS, etc.) (₹)", min_value=0,
        help="PPF, EPF, NSC, LIC, ELSS, tuition fees, home loan principal. Max claimable: ₹1,50,000."
    )
    deduction_80d = st.number_input(
        "Section 80D (Health Insurance) (₹)", min_value=0,
        help="Health insurance premium paid for self, spouse, children, and/or parents."
    )

    st.header("Tax Paid")
    st.info("""
    - **TDS:** Check Form 16 or Form 26AS for tax deducted by employer or bank.
    - **Advance Tax/Self Assessment:** Any advance payments made by you.
    """)
    tds = st.number_input(
        "TDS (₹)", min_value=0,
        help="Tax Deducted at Source by employer/bank (see Form 16 or 26AS)."
    )
    advance_tax = st.number_input(
        "Advance Tax/Self Assessment (₹)", min_value=0,
        help="Any tax you paid directly online or via challan during the year."
    )

    st.header("Bank Account for Refund")
    st.caption("""
    **Provide bank details where you want to receive any tax refund.**
    """)
    bank_name = st.text_input(
        "Bank Name",
        help="Full name of your bank (e.g., State Bank of India, HDFC Bank)."
    )
    account_number = st.text_input(
        "Account Number",
        help="Enter carefully! Refunds will go to this account."
    )
    ifsc = st.text_input(
        "IFSC Code",
        help="11-character bank branch code (e.g., SBIN0001234)."
    )
    account_type = st.selectbox(
        "Account Type",
        ["Savings", "Current"],
        help="Choose type of your bank account."
    )

    submitted = st.form_submit_button("Generate Report")

if submitted:
    summary_data = {
        "Purpose": idea_purpose,
        "Other Purpose": other_purpose,
        "Nature of Employment": nature,
        "Opted out of New Regime": opt_out,
        "PAN": pan,
        "Full Name": full_name,
        "DOB": dob.strftime('%Y-%m-%d'),
        "Email": email,
        "Mobile": mobile,
        "Address": address,
        "Assessment Year": assessment_year,
        "Filing Status": filing_status,
        "Salary": salary,
        "House Income": house_income,
        "Other Income": other_income,
        "Agricultural Income": agri_income,
        "80C": deduction_80c,
        "80D": deduction_80d,
        "TDS": tds,
        "Advance Tax": advance_tax,
        "Bank": bank_name,
        "Account #": account_number,
        "IFSC": ifsc,
        "Account Type": account_type
    }

    st.success("Data collected! See your summary below and download as PDF or JSON.")
    st.write("### Summary of Your Entries")
    for k, v in summary_data.items():
        st.write(f"**{k}:** {v}")

    # --- PDF generation ---
    def generate_pdf(data):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=14)
        pdf.cell(0, 10, "ITR/IDEA Summary Report", ln=True, align="C")
        pdf.ln(10)
        pdf.set_font("Arial", size=12)
        for key, value in data.items():
            value_str = str(value) if value != "" else "-"
            pdf.cell(0, 10, f"{key}: {value_str}", ln=True)
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        pdf.output(temp_file.name)
        return temp_file.name

    pdf_path = generate_pdf(summary_data)
    # Show both download buttons side by side
    col1, col2 = st.columns(2)
    with col1:
        with open(pdf_path, "rb") as f:
            st.download_button(
                label="Download PDF Report",
                data=f,
                file_name="ITR_summary.pdf",
                mime="application/pdf"
            )
    with col2:
        st.download_button(
            label="Download JSON File",
            data=json.dumps(summary_data, indent=4),
            file_name="ITR_data.json",
            mime="application/json"
        )
