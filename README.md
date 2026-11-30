# HisaabCheck

A voice-first account book for small shops that checks the cash box at the end of the day.

You speak or type each sale and expense, count the cash in your box, and HisaabCheck tells you whether it matches your records. If you are short, a Mismatch Helper guides you through what to check.

Built for the Scaler x Wispr Flow hackathon, "India Runs on Voice" (theme: Livelihoods and small business).

## What it does

The app has three tabs: **Entry**, **Hisaab** and **Galla check**.

1. In the **Entry** tab, type your opening cash and click **Save opening cash**.
2. Say or type an entry in the "Apna hisaab boliye" box, for example "2500 ka maal bika cash" or "I spent 150 on food by UPI", then click **Draft banao**.
3. Check the draft (type, amount, payment, category). Change anything that is wrong, then click **Confirm aur save**.
4. In the **Galla check** tab, enter the cash you counted in your box and click **Check cash**.
5. HisaabCheck compares your count with the expected cash.
6. If you are short, the Mismatch Helper asks a few questions and suggests what to check.

**Expected cash = opening cash + cash sales - cash expenses.** UPI entries never change expected cash.

Each saved entry can be deleted with its X button, after a confirmation.

## Run it

You need Docker with Docker Compose.

```bash
docker compose up
```

Then open http://localhost:8501.

The main screen opens without any API keys or `.env` file. The Docker build is checked by GitHub Actions on every push.

To run without Docker:

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Voice input with Wispr Flow

HisaabCheck does not connect to Wispr Flow. Wispr Flow is a separate dictation app that types what you say into any text box, and HisaabCheck reads that text. Typing always works too.

Setup:

1. Install Wispr Flow on your computer.
2. Open Settings, then General, then Languages, then Change.
3. Turn Auto-detect off, then select **Hinglish** and **English**.
4. In HisaabCheck, click inside the "Apna hisaab boliye" box, dictate with your Wispr shortcut, and click **Draft banao**.

Amounts can be dictated naturally, such as "two thousand five hundred". In our test, Wispr wrote amounts as digits, and the app read them correctly.

## Try it: demo steps

1. Start with no entries. In the **Entry** tab, enter 500 as opening cash and click **Save opening cash**.
2. Add three entries. For each one, enter it in "Apna hisaab boliye", click **Draft banao**, check the draft and click **Confirm aur save**:
   - 2500 Sale, Cash
   - 300 transport Expense, Cash
   - 200 Sale, Cash (in this story, the 200 sale was really paid by UPI)
3. Expected cash is 2900. Open the **Galla check** tab, enter 2700 and click **Check cash**. You are 200 short.
4. The Mismatch Helper asks whether the 200 sale was UPI. Say or type "haan" in the answer box and click **Jawab do** (or click the **Haan** button).
5. Read the preview of the change, then click **Confirm: badlav karo**. The cash now matches.

## How it works

- A rule-based parser reads English and Hinglish sentences. There is no LLM and no API key.
- It never guesses an amount. If Cash or UPI is missing, it asks.
- The Mismatch Helper only suggests Cash sales equal to the shortage. It asks about a possible duplicate first, then "was it UPI?", and changes nothing without your confirmation. It suggests possibilities, not causes.
- Data is stored in a local SQLite database.

## Tests

```bash
pip install -r requirements.txt
python -m unittest -v
```

The tests need Streamlit installed because some modules import it.

## Limits

- The parser handles common English and Hinglish phrasing. You fill in anything it cannot read.
- The Mismatch Helper only finds a single mistake equal to the gap.
- There is no bank or UPI connection. A UPI app total may include money that is not from sales.
- A matching total does not prove every record is right. This is not a full accounting system.
- Udhaar (credit given to customers) is not built. A repayment taken in cash can cause a mismatch.
- Voice input can be affected by noise, accents and mixed scripts.
- Only English and Hinglish are supported.
- Entries cannot be edited, only deleted and re-added.

## Built with

Python, Streamlit, SQLite, Docker, GitHub Actions. Voice input uses Wispr Flow as an external dictation tool.