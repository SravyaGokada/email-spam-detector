import streamlit as st
import pickle
import pandas as pd
import matplotlib.pyplot as plt
import re

st.set_page_config(page_title="ULTRA Email Security System", page_icon="🛡️", layout="wide")

model = pickle.load(open("email_model.pkl", "rb"))
vectorizer = pickle.load(open("vectorizer.pkl", "rb"))

if "history" not in st.session_state:
    st.session_state.history = []

if "last_score" not in st.session_state:
    st.session_state.last_score = None

# ---------------- RULE DATABASE ---------------- #

blacklisted_emails = ["scammer@gmail.com"]

suspicious_tlds = [".xyz", ".net", ".info", ".top", ".ru"]

phishing_keywords = [
    "verify", "password", "reset", "urgent", "click",
    "account suspended", "payment", "invoice",
    "confirm", "security alert", "limited time",
    "action required", "refund", "bank"
]

dangerous_extensions = [".exe", ".zip", ".js", ".scr", ".bat"]

# ---------------- SIDEBAR ---------------- #

st.sidebar.title("🛡️ Navigation")
menu = st.sidebar.radio("Go To", ["🏠 Scan Email", "📊 Risk Analysis", "📜 History"])

# ================= MAIN PAGE ================= #

if menu == "🏠 Scan Email":

    st.title("🛡️ ULTRA AI Spam & Phishing Detection System")

    sender_name = st.text_input("👤 Sender Display Name")
    sender_email = st.text_input("📨 Sender Email Address")
    email_input = st.text_area("✍️ Email Content", height=200)

    uploaded_file = st.file_uploader("📎 Upload Email (.txt)", type=["txt"])
    if uploaded_file:
        email_input = uploaded_file.read().decode("utf-8")

    if st.button("🚀 Scan Now"):

        if not sender_email or not email_input:
            st.warning("Enter sender email and content.")
        else:

            risk_score = 0
            reasons = []

            sender_email = sender_email.lower()
            email_lower = email_input.lower()

            # 1️⃣ Blacklist
            if sender_email in blacklisted_emails:
                risk_score += 50
                reasons.append("Blacklisted sender")

            # 2️⃣ ML Detection
            email_vector = vectorizer.transform([email_input])
            spam_prob = model.predict_proba(email_vector)[0][1]
            risk_score += spam_prob * 40

            # 3️⃣ Keyword Detection
            if any(word in email_lower for word in phishing_keywords):
                risk_score += 20
                reasons.append("Suspicious keywords detected")

            # 4️⃣ URL Detection
            urls = re.findall(r'https?://\S+', email_input)
            if urls:
                risk_score += 25
                reasons.append("Suspicious link detected")

            # 5️⃣ Suspicious TLD
            if any(tld in email_lower for tld in suspicious_tlds):
                risk_score += 20
                reasons.append("Suspicious domain extension")

            # 6️⃣ Dangerous Attachment Mention
            if any(ext in email_lower for ext in dangerous_extensions):
                risk_score += 30
                reasons.append("Dangerous attachment type")

            # 7️⃣ ALL CAPS detection
            if email_input.isupper():
                risk_score += 10
                reasons.append("All caps shouting")

            # 8️⃣ Too many special characters
            if len(re.findall(r'[!$%^&*]{3,}', email_input)) > 0:
                risk_score += 10
                reasons.append("Excessive special characters")

            # Risk Level
            if risk_score >= 80:
                level = "🔴 CRITICAL"
            elif risk_score >= 50:
                level = "🟠 HIGH"
            elif risk_score >= 30:
                level = "🟡 MEDIUM"
            else:
                level = "🟢 LOW"

            final_spam = risk_score >= 40

            st.subheader("🔎 Scan Result")

            if final_spam:
                st.error(f"🚨 SPAM / PHISHING DETECTED ({level})")
            else:
                st.success(f"✅ NOT SPAM ({level})")

            st.metric("Risk Score", f"{round(risk_score,2)} / 100")

            if reasons:
                st.write("### ⚠ Threat Indicators:")
                for r in reasons:
                    st.write("-", r)

            st.session_state.last_score = risk_score

            st.session_state.history.append({
                "Sender": sender_email,
                "Risk Score": round(risk_score,2),
                "Level": level
            })

# ================= ANALYSIS ================= #

if menu == "📊 Risk Analysis":

    st.title("📊 Risk Score Analysis")

    if st.session_state.last_score is not None:

        fig, ax = plt.subplots()
        ax.bar(["Risk Score"], [st.session_state.last_score])
        ax.set_ylim(0, 100)
        ax.set_ylabel("Score")
        st.pyplot(fig)

    else:
        st.info("Scan an email first.")

# ================= HISTORY ================= #

if menu == "📜 History":

    st.title("📜 Scan History")

    if st.session_state.history:

        df = pd.DataFrame(st.session_state.history)
        st.dataframe(df)

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇ Download Report", csv, "ultra_security_report.csv", "text/csv")

    else:
        st.info("No scan history yet.")