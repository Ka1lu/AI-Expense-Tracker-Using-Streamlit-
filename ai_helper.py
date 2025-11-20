"""
AI Helper Module
Handles integration with Perplexity API for expense insights.
"""

import requests
import json
import pandas as pd


# System prompt for the AI assistant
SYSTEM_PROMPT = """
You are an AI financial assistant helping the user analyze their expenses.
You will receive a list of expenses with fields: date, category, description, amount.
Your tasks:
- Identify spending patterns
- Highlight categories where spending is high
- Detect unusual expenses
- Give short, practical savings suggestions
- Provide insights in 5–7 bullet points
- Only use the information provided (never guess)
"""


def prepare_expense_data(df):
    """
    Convert DataFrame to a readable format for the AI.
    
    Args:
        df: DataFrame containing expenses
    
    Returns:
        str: Formatted expense data as text
    """
    if df.empty:
        return "No expenses recorded yet."
    
    # Convert DataFrame to a readable format
    expense_text = "Expense Data:\n\n"
    
    # Add summary statistics
    total = df['amount'].sum()
    count = len(df)
    expense_text += f"Total Expenses: {count}\n"
    expense_text += f"Total Amount: ₹{total:.2f}\n\n"
    
    # Add category breakdown
    category_totals = df.groupby('category')['amount'].sum().sort_values(ascending=False)
    expense_text += "Spending by Category:\n"
    for category, amount in category_totals.items():
        percentage = (amount / total) * 100
        expense_text += f"- {category}: ₹{amount:.2f} ({percentage:.1f}%)\n"
    
    expense_text += "\n"
    
    # Add individual expenses (limited to recent ones if too many)
    max_expenses = 50
    expenses_to_show = df.tail(max_expenses) if len(df) > max_expenses else df
    
    expense_text += f"Recent Expenses (showing {len(expenses_to_show)} of {len(df)}):\n"
    for _, row in expenses_to_show.iterrows():
        expense_text += f"- {row['date'].strftime('%Y-%m-%d')}: {row['category']} - {row['description']} - ₹{row['amount']:.2f}\n"
    
    return expense_text


def get_ai_insights(expenses, api_key):
    """
    Get AI-powered insights from Perplexity API based on expense data.
    
    Args:
        expenses: DataFrame containing expense data
        api_key: Perplexity API key
    
    Returns:
        dict: Response containing insights or error message
    """
    if expenses.empty:
        return {
            'success': False,
            'message': 'No expense data available. Add some expenses first to get AI insights.'
        }
    
    if not api_key or api_key.strip() == '':
        return {
            'success': False,
            'message': 'Please provide a valid Perplexity API key in the sidebar.'
        }
    
    try:
        # Prepare expense data for the AI
        expense_summary = prepare_expense_data(expenses)
        
        # Perplexity API endpoint
        url = "https://api.perplexity.ai/chat/completions"
        
        # Prepare the request
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "sonar-pro",
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": f"Please analyze my expenses and provide insights:\n\n{expense_summary}"
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        # Make the API request
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        # Check if request was successful
        if response.status_code == 200:
            result = response.json()
            
            # Extract the AI's response
            if 'choices' in result and len(result['choices']) > 0:
                insights = result['choices'][0]['message']['content']
                
                return {
                    'success': True,
                    'insights': insights,
                    'tokens_used': result.get('usage', {}).get('total_tokens', 'N/A')
                }
            else:
                return {
                    'success': False,
                    'message': 'Unexpected response format from API.'
                }
        else:
            error_msg = f"API Error (Status {response.status_code})"
            try:
                error_data = response.json()
                if 'error' in error_data:
                    error_msg += f": {error_data['error']}"
            except:
                error_msg += f": {response.text}"
            
            return {
                'success': False,
                'message': error_msg
            }
    
    except requests.exceptions.Timeout:
        return {
            'success': False,
            'message': 'Request timed out. Please try again.'
        }
    
    except requests.exceptions.ConnectionError:
        return {
            'success': False,
            'message': 'Connection error. Please check your internet connection.'
        }
    
    except Exception as e:
        return {
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }


def format_insights_for_display(insights_text):
    """
    Format AI insights for better display in Streamlit.
    
    Args:
        insights_text: Raw insights text from AI
    
    Returns:
        str: Formatted insights
    """
    # The insights should already be well-formatted from the AI
    # This function can be used for additional formatting if needed
    return insights_text
