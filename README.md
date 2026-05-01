# 📞 BFSI Personal Loan Voice Agent

A simple AI-powered voice calling system for **Personal Loan qualification** using **Vapi + Twilio + Flask + custom NLU**.

---

## 🚀 Overview

This project simulates an **AI calling agent** that:

* 📞 Calls users via phone
* 🧠 Conducts a conversation (via Vapi LLM)
* 📝 Captures transcript & summary
* 🔍 Extracts intent + financial details (income, loan amount, etc.)
* 💾 Stores structured call data for analysis

---

## 🧱 Tech Stack

* **Backend:** Flask (Python)
* **Voice AI:** Vapi
* **Telephony:** Twilio (via Vapi)
* **NLU:** Custom rule-based engine (intent + slot extraction)
* **Tunneling:** ngrok (for webhook exposure)

---

## 🔁 System Flow

```text
Trigger Call → Vapi → User Phone
                ↓
           Conversation
                ↓
          Call ends
                ↓
         Webhook (Flask)
                ↓
      NLU (intent + slots)
                ↓
         Stored in JSON
```

---

## ⚙️ Setup

### 1. Clone repo

```bash
git clone git@github.com:AbrarAhmed435/BFSI_Personal_Loan_agent.git
cd BFSI_Personal_Loan_Agent
```

---

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Create `.env` file

```text
VAPI_API_KEY=your_api_key
VAPI_ASSISTANT_ID=your_assistant_id
VAPI_PHONE_NUMBER_ID=your_phone_number_id
PUBLIC_BASE_URL=https://your-ngrok-url
```

---

### 5. Start backend

```bash
python src/app.py
```

---

### 6. Start ngrok

```bash
ngrok http 8000
```

Copy the HTTPS URL and update:

```text
PUBLIC_BASE_URL=https://xxxx.ngrok-free.app
```

---

## 📞 How to Trigger a Call

### Option 1: CLI

```bash
python src/vapi_client.py --name Abrar --phone +91XXXXXXXXXX
```

---

### Option 2: API (recommended)

```bash
curl -X POST http://localhost:8000/api/calls \
  -H "Content-Type: application/json" \
  -d '{
        "name": "Abrar",
        "phone_number": "+91XXXXXXXXXX",
        "loan_amount": "3 lakh",
        "city": "Delhi"
      }'
```

---

## 📥 Webhook Endpoint

```text
POST /api/vapi/webhook
```

Used by Vapi to send:

* Transcript
* Call summary
* Call status

---

## 🧠 NLU Features

* Intent detection:

  * confirm_interest
  * deny_interest
  * callback_request
* Slot extraction:

  * monthly_income
  * loan_amount
  * employment_type
* Compliance:

  * detects OTP / PIN / sensitive data

---

## 📂 Project Structure

```text
src/
  app.py               # Flask backend
  vapi_client.py      # Call trigger logic
  personal_loan_nlu.py# Intent + slot extraction
  call_store.py       # Storage (JSON)
  config.py           # Env loader
```

---

## ⚠️ Notes

* Do NOT commit `.env` or `data/` files
* Use ngrok for webhook during development
* This is a demo system (not production-ready yet)

---

## ✨ Future Improvements

* Real-time slot tracking during call
* LLM-based extraction
* Decision engine (loan eligibility)
* Better voice cloning

---

## 👨‍💻 Author

Abrar Ahmed
https://abrarulriyaz.vercel.app
