# 💰 AI Expense Tracker

A simple and powerful expense tracking web application built with Python and Streamlit. Track your expenses, visualize spending patterns, and get AI-powered financial insights.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31.0-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## ✨ Features

- 📝 **Add & Track Expenses** - Easy form to record daily expenses
- 📊 **Interactive Charts** - Pie charts and line graphs to visualize spending
- 📄 **PDF Export** - Generate professional expense reports
- 🤖 **AI Insights** - Get smart financial advice powered by Perplexity AI
- 🔍 **Filter & Search** - Find expenses by category or date range
- 💾 **CSV Storage** - Simple local storage, no database needed

## 🚀 Quick Start

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Ka1lu/AI-Expense-Tracker-Using-Streamlit-.git
cd AI-Expense-Tracker-Using-Streamlit-
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up API key** (for AI features)
```bash
# Create .env file
copy .env.example .env

# Edit .env and add your Perplexity API key
PERPLEXITY_API_KEY=your_api_key_here
```

4. **Run the app**
```bash
streamlit run app.py
```

Visit `http://localhost:8501` in your browser!

## 📸 Screenshots

The app includes:
- **Add Expense** - Simple form to record transactions
- **View Expenses** - Table view with filters and PDF export
- **Analytics** - Beautiful charts showing spending patterns
- **AI Insights** - Personalized financial recommendations

## 🛠️ Technologies Used

- **Streamlit** - Web framework
- **Pandas** - Data manipulation
- **Plotly** - Interactive charts
- **ReportLab** - PDF generation
- **Perplexity AI** - AI-powered insights

## 📁 Project Structure

```
├── app.py              # Main Streamlit app
├── data_helper.py      # Data management
├── ai_helper.py        # AI integration
├── pdf_helper.py       # PDF generation
├── requirements.txt    # Dependencies
└── .env               # API keys (not in git)
```

## 💡 Usage Tips

- All amounts are in ₹ (Rupees)
- Expenses are auto-saved to `expenses.csv`
- Use dummy data script to test: `python add_dummy_data.py`
- Get your free Perplexity API key at [perplexity.ai](https://www.perplexity.ai/)

## 🤝 Contributing

Contributions welcome! Feel free to open issues or submit pull requests.

## 📝 License

This project is open source and available under the MIT License.

## 👨‍💻 Author

**Ka1lu**
- GitHub: [@Ka1lu](https://github.com/Ka1lu)

---

⭐ Star this repo if you find it helpful!
