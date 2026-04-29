<img width="225" height="225" alt="images" src="https://github.com/user-attachments/assets/687fd1e1-d26c-4c63-974f-8a90f4786efa" />


# 💰 Telegram AI Personal Finance Tracker Bot

<img width="633" height="742" alt="image" src="https://github.com/user-attachments/assets/eeacad99-f4aa-4120-a8de-1a85748d550f" />
Search In Telegram - AI Financial Personal Tracker
Username           - @chamuditha_finance_bot

An AI-powered personal finance assistant built with Python that runs on Telegram.
Track your income, expenses, and balance using natural language — just chat like you normally would.

---

## 🚀 Features

* 🤖 AI-powered conversation (understands natural language)
* 💵 Track salary and income
* 🧾 Log daily expenses
* 📊 Get balance instantly
* 📈 View spending breakdown
* 🔄 Real-time responses (streaming)
* 👤 Multi-user support (per Telegram user)

---

## 🧠 How It Works

1. User sends a message on Telegram
2. Bot receives message via webhook/polling
3. AI processes the message
4. AI decides which tool to call:

   * `set_salary`
   * `log_expense`
   * `get_balance`
   * `get_expense_summary`
5. Tool executes logic
6. AI sends a natural reply back to user

---

## 🏗️ Tech Stack

* Python
* Telegram Bot API
* OpenAI API (tool calling + streaming)
* SQLite / JSON (for storage)
* Flask / FastAPI (optional webhook)



## ⚙️ Project Structure

```
project/
│
├── bot.py              # Telegram bot entry point
├── agent.py            # AI + tool calling logic
├── tools.py            # Finance functions
├── database.py         # Data storage
├── .env
├── requirements.txt
└── README.md
```

---

## 🧩 Core Functions (Tools)

```python
def set_salary(user_id, amount):
    ...

def log_expense(user_id, amount, category):
    ...

def get_balance(user_id):
    ...

def get_expense_summary(user_id):
    ...
```

---


## 💬 Example Usage

User messages:

```
My salary is $3000
Paid rent $800
Bought food $50
How much do I have left?
Show my spending breakdown
```

Bot replies:

```
✅ Salary added!

🧾 Expense recorded: Rent - $800

💰 Your remaining balance is $2150

📊 Spending:
- Rent: $800
- Food: $50
```

---

## ▶️ Run the Bot

```bash
python bot.py
```

---

## 🌍 Deployment Options

* Railway
* Render
* VPS (Ubuntu + systemd)
* Docker

---

## 🔐 Security Notes

* Never expose your API keys
* Use `.env` file
* Add `.env` to `.gitignore`

---

## 🧠 Future Improvements

* 📊 Charts & analytics
* 🧠 Smart category detection
* 💱 Multi-currency support
* ☁️ Cloud database (Firebase / Supabase)
* 📱 WhatsApp integration

---

## 🤝 Contributing

Pull requests are welcome!
For major changes, open an issue first.

---

## 📄 License

MIT License

---

## ❤️ Credits

Built with:

* Telegram Bot API
* OpenAI API

---

## ⭐ Support

If you like this project, give it a star ⭐ on GitHub!
