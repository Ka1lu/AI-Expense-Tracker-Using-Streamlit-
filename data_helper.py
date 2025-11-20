"""
Data Helper Module
Handles loading and saving expense data using CSV format.
"""

import pandas as pd
import os
from datetime import datetime

# Path to the CSV file
CSV_FILE = "expenses.csv"


def initialize_data():
    """
    Initialize the CSV file with headers if it doesn't exist.
    """
    if not os.path.exists(CSV_FILE):
        # Create empty DataFrame with required columns
        df = pd.DataFrame(columns=['date', 'category', 'description', 'amount'])
        df.to_csv(CSV_FILE, index=False)
        print(f"Created new expense file: {CSV_FILE}")


def load_expenses():
    """
    Load expenses from CSV file.
    Returns a pandas DataFrame.
    """
    initialize_data()
    
    try:
        df = pd.read_csv(CSV_FILE)
        # Convert date column to datetime if not empty
        if not df.empty and 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        return df
    except Exception as e:
        print(f"Error loading expenses: {e}")
        # Return empty DataFrame with correct structure
        return pd.DataFrame(columns=['date', 'category', 'description', 'amount'])


def save_expense(date, category, description, amount):
    """
    Save a new expense to the CSV file.
    
    Args:
        date: Date of the expense (datetime object or string)
        category: Category of the expense
        description: Description of the expense
        amount: Amount spent (float)
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Load existing expenses
        df = load_expenses()
        
        # Create new expense entry
        new_expense = {
            'date': pd.to_datetime(date),
            'category': category,
            'description': description,
            'amount': float(amount)
        }
        
        # Append new expense
        df = pd.concat([df, pd.DataFrame([new_expense])], ignore_index=True)
        
        # Save to CSV
        df.to_csv(CSV_FILE, index=False)
        return True
    
    except Exception as e:
        print(f"Error saving expense: {e}")
        return False


def delete_expense(index):
    """
    Delete an expense at the given index.
    
    Args:
        index: Index of the expense to delete
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        df = load_expenses()
        df = df.drop(index)
        df.to_csv(CSV_FILE, index=False)
        return True
    except Exception as e:
        print(f"Error deleting expense: {e}")
        return False


def get_expense_summary(df):
    """
    Calculate summary statistics from expenses DataFrame.
    
    Args:
        df: DataFrame containing expenses
    
    Returns:
        dict: Summary statistics
    """
    if df.empty:
        return {
            'total_spent': 0,
            'num_expenses': 0,
            'highest_category': 'N/A',
            'highest_category_amount': 0,
            'average_expense': 0
        }
    
    total_spent = df['amount'].sum()
    num_expenses = len(df)
    
    # Group by category and sum amounts
    category_totals = df.groupby('category')['amount'].sum()
    highest_category = category_totals.idxmax() if not category_totals.empty else 'N/A'
    highest_category_amount = category_totals.max() if not category_totals.empty else 0
    
    average_expense = df['amount'].mean()
    
    return {
        'total_spent': total_spent,
        'num_expenses': num_expenses,
        'highest_category': highest_category,
        'highest_category_amount': highest_category_amount,
        'average_expense': average_expense
    }


def get_category_spending(df):
    """
    Get total spending per category.
    
    Args:
        df: DataFrame containing expenses
    
    Returns:
        dict: Category names as keys, total amounts as values
    """
    if df.empty:
        return {}
    
    return df.groupby('category')['amount'].sum().to_dict()


def get_monthly_spending(df):
    """
    Get total spending per month.
    
    Args:
        df: DataFrame containing expenses
    
    Returns:
        dict: Month-year strings as keys, total amounts as values
    """
    if df.empty:
        return {}
    
    # Create a copy to avoid SettingWithCopyWarning
    df_copy = df.copy()
    
    # Extract year-month from date
    df_copy['month_year'] = df_copy['date'].dt.to_period('M').astype(str)
    
    # Group by month and sum amounts
    monthly_totals = df_copy.groupby('month_year')['amount'].sum().to_dict()
    
    return monthly_totals
