"""
Expense Tracker Application
A Streamlit web app for tracking expenses with AI insights and PDF export.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import os
from dotenv import load_dotenv

# Import helper modules
import data_helper
import ai_helper
import pdf_helper

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    </style>
""", unsafe_allow_html=True)


def main():
    """
    Main application function with navigation.
    """
    # Sidebar navigation
    st.sidebar.title("💰 Expense Tracker")
    st.sidebar.markdown("---")
    
    # Navigation menu
    page = st.sidebar.radio(
        "Navigation",
        ["📝 Add Expense", "📊 View Expenses", "📈 Analytics", "🤖 AI Insights"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.info(
        "**About**\n\n"
        "This app helps you track expenses, visualize spending patterns, "
        "and get AI-powered financial insights."
    )
    
    # Route to appropriate page
    if page == "📝 Add Expense":
        add_expense_page()
    elif page == "📊 View Expenses":
        view_expenses_page()
    elif page == "📈 Analytics":
        analytics_page()
    elif page == "🤖 AI Insights":
        ai_insights_page()


def add_expense_page():
    """
    Page for adding new expenses.
    """
    st.markdown('<p class="main-header">📝 Add New Expense</p>', unsafe_allow_html=True)
    
    st.write("Fill in the details below to record a new expense.")
    
    # Create form for adding expense
    with st.form("expense_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            # Date input
            expense_date = st.date_input(
                "Date",
                value=date.today(),
                max_value=date.today(),
                help="Select the date of the expense"
            )
            
            # Category input with predefined options
            categories = [
                "Food & Dining",
                "Transportation",
                "Shopping",
                "Entertainment",
                "Bills & Utilities",
                "Healthcare",
                "Education",
                "Travel",
                "Other"
            ]
            category = st.selectbox(
                "Category",
                categories,
                help="Select the expense category"
            )
        
        with col2:
            # Amount input
            amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=10.00,
                step=0.01,
                format="%.2f",
                help="Enter the expense amount"
            )
            
            # Description input
            description = st.text_input(
                "Description",
                placeholder="e.g., Lunch at restaurant",
                help="Brief description of the expense"
            )
        
        # Submit button
        submitted = st.form_submit_button("💾 Add Expense", use_container_width=True)
        
        if submitted:
            if description.strip() == "":
                st.error("❌ Please provide a description for the expense.")
            else:
                # Save the expense
                success = data_helper.save_expense(expense_date, category, description, amount)
                
                if success:
                    st.success(f"✅ Expense added successfully! ₹{amount:.2f} for {description}")
                    st.balloons()
                else:
                    st.error("❌ Failed to add expense. Please try again.")
    
    # Show recent expenses
    st.markdown("---")
    st.markdown('<p class="sub-header">Recent Expenses</p>', unsafe_allow_html=True)
    
    df = data_helper.load_expenses()
    if not df.empty:
        # Show last 5 expenses
        recent_df = df.tail(5).sort_values('date', ascending=False)
        
        # Format for display
        display_df = recent_df.copy()
        display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
        display_df['amount'] = display_df['amount'].apply(lambda x: f"₹{x:.2f}")
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No expenses recorded yet. Add your first expense above!")


def view_expenses_page():
    """
    Page for viewing all expenses with PDF export option.
    """
    st.markdown('<p class="main-header">📊 View All Expenses</p>', unsafe_allow_html=True)
    
    # Load expenses
    df = data_helper.load_expenses()
    
    if df.empty:
        st.info("📭 No expenses recorded yet. Go to 'Add Expense' to start tracking!")
        return
    
    # Get summary statistics
    summary = data_helper.get_expense_summary(df)
    
    # Display summary metrics
    st.markdown('<p class="sub-header">Summary</p>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Expenses", f"{summary['num_expenses']}")
    with col2:
        st.metric("Total Spent", f"₹{summary['total_spent']:.2f}")
    with col3:
        st.metric("Average Expense", f"₹{summary['average_expense']:.2f}")
    with col4:
        st.metric("Top Category", summary['highest_category'])
    
    st.markdown("---")
    
    # PDF Export button
    st.markdown('<p class="sub-header">Export Report</p>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 3])
    with col1:
        if st.button("📄 Generate PDF Report", use_container_width=True):
            with st.spinner("Generating PDF..."):
                try:
                    # Generate PDF
                    pdf_bytes = pdf_helper.generate_expense_pdf(df, summary)
                    
                    # Create download button
                    st.download_button(
                        label="⬇️ Download PDF",
                        data=pdf_bytes,
                        file_name=f"expense_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                    st.success("✅ PDF generated successfully!")
                except Exception as e:
                    st.error(f"❌ Error generating PDF: {str(e)}")
    
    st.markdown("---")
    
    # Display expenses table
    st.markdown('<p class="sub-header">All Expenses</p>', unsafe_allow_html=True)
    
    # Add filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Category filter
        categories = ['All'] + sorted(df['category'].unique().tolist())
        selected_category = st.selectbox("Filter by Category", categories)
    
    with col2:
        # Date range filter
        min_date = df['date'].min().date()
        max_date = df['date'].max().date()
        start_date = st.date_input("Start Date", value=min_date, min_value=min_date, max_value=max_date)
    
    with col3:
        end_date = st.date_input("End Date", value=max_date, min_value=min_date, max_value=max_date)
    
    # Apply filters
    filtered_df = df.copy()
    
    if selected_category != 'All':
        filtered_df = filtered_df[filtered_df['category'] == selected_category]
    
    filtered_df = filtered_df[
        (filtered_df['date'].dt.date >= start_date) & 
        (filtered_df['date'].dt.date <= end_date)
    ]
    
    # Sort by date (most recent first)
    filtered_df = filtered_df.sort_values('date', ascending=False)
    
    # Format for display
    display_df = filtered_df.copy()
    display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
    display_df['amount'] = display_df['amount'].apply(lambda x: f"₹{x:.2f}")
    
    # Display the table
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=400
    )
    
    # Show filtered summary
    if not filtered_df.empty:
        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"📊 Showing {len(filtered_df)} of {len(df)} expenses")
        with col2:
            filtered_total = filtered_df['amount'].sum() if 'amount' in filtered_df.columns else 0
            st.info(f"💵 Filtered Total: ₹{filtered_total:.2f}")


def analytics_page():
    """
    Page for viewing analytics and charts.
    """
    st.markdown('<p class="main-header">📈 Analytics & Insights</p>', unsafe_allow_html=True)
    
    # Load expenses
    df = data_helper.load_expenses()
    
    if df.empty:
        st.info("📭 No expenses recorded yet. Add some expenses to see analytics!")
        return
    
    # Get analytics data
    category_spending = data_helper.get_category_spending(df)
    monthly_spending = data_helper.get_monthly_spending(df)
    
    st.markdown("---")
    
    # Row 1: Pie chart and stats
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<p class="sub-header">Spending by Category</p>', unsafe_allow_html=True)
        
        if category_spending:
            # Create pie chart
            fig_pie = px.pie(
                values=list(category_spending.values()),
                names=list(category_spending.keys()),
                title="Distribution of Expenses by Category",
                hole=0.4,  # Donut chart
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            
            fig_pie.update_traces(
                textposition='inside',
                textinfo='percent+label',
                hovertemplate='<b>%{label}</b><br>Amount: ₹%{value:.2f}<br>Percentage: %{percent}<extra></extra>'
            )
            
            fig_pie.update_layout(
                showlegend=True,
                height=400
            )
            
            st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        st.markdown('<p class="sub-header">Top Categories</p>', unsafe_allow_html=True)
        
        # Sort categories by spending
        sorted_categories = sorted(category_spending.items(), key=lambda x: x[1], reverse=True)
        
        for i, (category, amount) in enumerate(sorted_categories[:5], 1):
            percentage = (amount / sum(category_spending.values())) * 100
            st.markdown(f"**{i}. {category}**")
            st.progress(percentage / 100)
            st.caption(f"₹{amount:.2f} ({percentage:.1f}%)")
            st.markdown("")
    
    st.markdown("---")
    
    # Row 2: Monthly spending line chart
    st.markdown('<p class="sub-header">Monthly Spending Trend</p>', unsafe_allow_html=True)
    
    if monthly_spending:
        # Prepare data for line chart
        months = list(monthly_spending.keys())
        amounts = list(monthly_spending.values())
        
        # Create line chart
        fig_line = go.Figure()
        
        fig_line.add_trace(go.Scatter(
            x=months,
            y=amounts,
            mode='lines+markers',
            name='Monthly Spending',
            line=dict(color='#1f77b4', width=3),
            marker=dict(size=10, color='#1f77b4'),
            hovertemplate='<b>%{x}</b><br>Total: ₹%{y:.2f}<extra></extra>'
        ))
        
        fig_line.update_layout(
            title="Total Spending per Month",
            xaxis_title="Month",
            yaxis_title="Amount (₹)",
            hovermode='x unified',
            height=400,
            showlegend=False
        )
        
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.info("Not enough data for monthly trends yet.")
    
    st.markdown("---")
    
    # Row 3: Additional statistics
    st.markdown('<p class="sub-header">Additional Statistics</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Highest Single Expense",
            f"₹{df['amount'].max():.2f}",
            delta=None
        )
        max_expense = df.loc[df['amount'].idxmax()]
        st.caption(f"{max_expense['description']} ({max_expense['category']})")
    
    with col2:
        st.metric(
            "Lowest Single Expense",
            f"₹{df['amount'].min():.2f}",
            delta=None
        )
        min_expense = df.loc[df['amount'].idxmin()]
        st.caption(f"{min_expense['description']} ({min_expense['category']})")
    
    with col3:
        # Calculate number of different categories used
        num_categories = df['category'].nunique()
        st.metric(
            "Categories Used",
            num_categories,
            delta=None
        )
        st.caption(f"Out of available categories")


def ai_insights_page():
    """
    Page for AI-powered expense insights using Perplexity API.
    """
    st.markdown('<p class="main-header">🤖 AI Financial Insights</p>', unsafe_allow_html=True)
    
    st.write(
        "Get personalized insights about your spending patterns, "
        "overspending categories, and actionable savings suggestions powered by AI."
    )
    
    # Load expenses
    df = data_helper.load_expenses()
    
    if df.empty:
        st.warning("📭 No expenses recorded yet. Add some expenses first to get AI insights!")
        return
    
    st.markdown("---")
    
    # Auto-load API key from environment
    api_key = os.getenv('PERPLEXITY_API_KEY', '')
    
    if not api_key:
        st.warning(
            "⚠️ API key not found in .env file. Please add PERPLEXITY_API_KEY to your .env file."
        )
        st.info(
            "💡 **Tip:** Create a `.env` file in the project directory with:\n\n"
            "`PERPLEXITY_API_KEY=your_api_key_here`"
        )
    
    st.markdown("---")
    
    # Generate insights button
    st.markdown('<p class="sub-header">Generate Insights</p>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        generate_button = st.button("🚀 Analyze My Expenses", use_container_width=True, type="primary")
    
    if generate_button:
        if not api_key:
            st.error("❌ API key not found. Please add PERPLEXITY_API_KEY to your .env file.")
        else:
            with st.spinner("🤔 Analyzing your expenses... This may take a moment."):
                # Get AI insights
                result = ai_helper.get_ai_insights(df, api_key)
                
                if result['success']:
                    st.markdown("---")
                    st.markdown('<p class="sub-header">💡 Your Personalized Insights</p>', unsafe_allow_html=True)
                    
                    # Display insights
                    st.markdown(result['insights'])
                    
                    # Show token usage
                    st.caption(f"_Tokens used: {result.get('tokens_used', 'N/A')}_")
                    
                    st.success("✅ Analysis complete!")
                else:
                    st.error(f"❌ {result['message']}")
    
    # Show expense summary for context
    st.markdown("---")
    st.markdown('<p class="sub-header">📊 Your Expense Summary</p>', unsafe_allow_html=True)
    
    summary = data_helper.get_expense_summary(df)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Expenses", f"{summary['num_expenses']}")
    with col2:
        st.metric("Total Amount", f"₹{summary['total_spent']:.2f}")
    with col3:
        st.metric("Top Category", f"{summary['highest_category']}")
    
    # Show category breakdown
    category_spending = data_helper.get_category_spending(df)
    
    st.markdown("**Spending by Category:**")
    for category, amount in sorted(category_spending.items(), key=lambda x: x[1], reverse=True):
        percentage = (amount / summary['total_spent']) * 100
        st.write(f"• {category}: ₹{amount:.2f} ({percentage:.1f}%)")


if __name__ == "__main__":
    main()
