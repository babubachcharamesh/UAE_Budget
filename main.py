import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime
import base64
from io import BytesIO

# Page configuration
st.set_page_config(
    page_title="UAE Federal Budget 2026 | Interactive Dashboard",
    page_icon="🇦🇪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for mind-blowing design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Inter:wght@300;400;600;800&display=swap');

    :root {
        --primary-gold: #FFD700;
        --deep-gold: #B8860B;
        --emerald: #00D9A5;
        --dark-bg: #0a0a0a;
        --card-bg: rgba(255,255,255,0.03);
    }

    .main {
        background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
        color: #ffffff;
    }

    .stApp {
        background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
    }

    h1, h2, h3 {
        font-family: 'Orbitron', sans-serif !important;
        background: linear-gradient(90deg, #FFD700, #00D9A5, #FFD700);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .metric-card {
        background: linear-gradient(135deg, rgba(255,215,0,0.1) 0%, rgba(0,217,165,0.1) 100%);
        border: 1px solid rgba(255,215,0,0.3);
        border-radius: 20px;
        padding: 20px;
        box-shadow: 0 8px 32px rgba(255,215,0,0.1);
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }

    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 40px rgba(255,215,0,0.2);
        border-color: rgba(255,215,0,0.6);
    }

    .glass-container {
        background: rgba(255,255,255,0.05);
        backdrop-filter: blur(20px);
        border-radius: 24px;
        border: 1px solid rgba(255,255,255,0.1);
        padding: 30px;
        margin: 20px 0;
    }

    .animated-border {
        position: relative;
        background: rgba(255,255,255,0.03);
        border-radius: 16px;
        overflow: hidden;
    }

    .animated-border::before {
        content: '';
        position: absolute;
        top: -2px;
        left: -2px;
        right: -2px;
        bottom: -2px;
        background: linear-gradient(45deg, #FFD700, #00D9A5, #FFD700, #00D9A5);
        background-size: 400% 400%;
        z-index: -1;
        animation: gradient 15s ease infinite;
        border-radius: 18px;
    }

    @keyframes gradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    .stButton>button {
        background: linear-gradient(90deg, #FFD700, #B8860B);
        color: #000;
        font-weight: 800;
        border: none;
        border-radius: 12px;
        padding: 12px 24px;
        font-family: 'Orbitron', sans-serif;
        transition: all 0.3s;
    }

    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 0 20px rgba(255,215,0,0.5);
    }

    .tab-content {
        animation: fadeIn 0.5s ease-in;
    }

    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .highlight-text {
        background: linear-gradient(90deg, #FFD700, #00D9A5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }

    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
    }

    ::-webkit-scrollbar-track {
        background: #0a0a0a;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #FFD700, #00D9A5);
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'
if 'animation_enabled' not in st.session_state:
    st.session_state.animation_enabled = True

# Sidebar controls
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 20px;">
        <h2 style="font-family: 'Orbitron'; color: #FFD700;">🇦🇪 UAE 2026</h2>
        <p style="color: #888; font-size: 12px;">Federal Budget Explorer</p>
    </div>
    """, unsafe_allow_html=True)

    # Theme toggle
    theme = st.toggle("🌙 Dark Mode", value=True)
    st.session_state.theme = 'dark' if theme else 'light'

    # Animation toggle
    st.session_state.animation_enabled = st.toggle("✨ Animations", value=True)

    st.markdown("---")

    # Navigation
    page = st.radio("Navigate", [
        "🏠 Executive Overview",
        "📊 Expenditure Deep Dive", 
        "💰 Revenue Analysis",
        "📈 5-Year Trends",
        "🎯 Budget Simulator",
        "📑 Reports & Export"
    ])

    st.markdown("---")
    st.info("💡 **Tip:** Hover over charts for detailed breakdowns!")

# Data preparation
expenditure_data = {
    'Category': ['Social Development & Pensions', 'Government Affairs', 'Financial Investments', 
                 'Federal Expenses', 'Infrastructure & Economic Development'],
    'Amount_AED_B': [34.6, 27.1, 15.4, 12.7, 2.6],
    'Percentage': [37.4, 29.3, 16.7, 13.7, 2.8],
    'Change_2025': [24.0, 6.3, 431.0, 0, 0],
    'Color': ['#00D9A5', '#FFD700', '#FF6B6B', '#4ECDC4', '#95E1D3']
}

social_breakdown = {
    'Sub_Category': ['Public & University Education', 'Pensions', 'Healthcare & Community Protection', 
                     'Social Affairs', 'Public Services'],
    'Amount_AED_B': [17.6, 5.5, 5.5, 3.7, 1.8],
    'Percentage_of_Total': [19.0, 6.0, 6.0, 4.0, 2.0],
    'Color': ['#FFD700', '#00D9A5', '#FF6B6B', '#4ECDC4', '#95E1D3']
}

yearly_comparison = {
    'Year': [2022, 2023, 2024, 2025, 2026],
    'Budget_AED_B': [58.9, 63.1, 64.1, 71.5, 92.4],
    'Growth_Rate': [0, 7.1, 1.6, 11.5, 29.2]
}

revenue_sources = {
    'Source': ['Hydrocarbon Income', 'Corporate Income Tax (incl. DMTT)', 
               'Emirates Investment Authority Dividends', 'Other Non-Oil Revenues (VAT, Fees, Customs)'],
    'Estimated_Contribution': ['High', 'Growing', 'Significant', 'Moderate'],
    'Notes': [
        'Expected increase as OPEC cuts unwind',
        '15% Domestic Minimum Top-up Tax on multinationals (OECD aligned)',
        'Sovereign wealth fund returns and investments',
        '5% VAT, government fees, customs duties'
    ],
    'Color': ['#FFD700', '#00D9A5', '#FF6B6B', '#4ECDC4']
}

# Convert to DataFrames
df_exp = pd.DataFrame(expenditure_data)
df_social = pd.DataFrame(social_breakdown)
df_yearly = pd.DataFrame(yearly_comparison)
df_revenue = pd.DataFrame(revenue_sources)

# Page routing
if page == "🏠 Executive Overview":
    # Hero section
    st.markdown("""
    <div style="text-align: center; padding: 40px 0;">
        <h1 style="font-size: 4em; margin-bottom: 10px;">UAE FEDERAL BUDGET 2026</h1>
        <p style="font-size: 1.5em; color: #888; font-family: 'Inter';">
            Historic AED 92.4 Billion Investment in the Nation's Future
        </p>
        <div style="margin-top: 30px;">
            <span style="background: linear-gradient(90deg, #FFD700, #00D9A5); padding: 10px 20px; 
                        border-radius: 20px; color: #000; font-weight: bold;">
                ✨ Largest Budget in UAE History
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Key metrics with animation
    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        ("AED 92.4B", "Total Budget", "+29.2% vs 2025"),
        ("AED 34.6B", "Social Development", "+24% Increase"),
        ("431%", "Investment Surge", "Financial Investments"),
        ("$25.2B", "USD Equivalent", "4.6% of GDP")
    ]

    for i, (col, (value, label, delta)) in enumerate(zip([col1, col2, col3, col4], metrics)):
        with col:
            st.markdown(f"""
            <div class="metric-card" style="animation: fadeIn 0.5s ease {i*0.1}s backwards;">
                <h2 style="margin: 0; font-size: 2.5em; font-family: 'Orbitron';">{value}</h2>
                <p style="margin: 5px 0; color: #888; font-size: 0.9em;">{label}</p>
                <p style="margin: 0; color: #00D9A5; font-size: 0.8em; font-weight: 600;">{delta}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Main visualization
    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.markdown("""
        <div class="glass-container">
            <h3 style="margin-top: 0;">📊 Expenditure Distribution</h3>
        </div>
        """, unsafe_allow_html=True)

        # Sunburst chart
        fig_sunburst = go.Figure(go.Sunburst(
            labels=['Total Budget<br>AED 92.4B', 'Social Development<br>AED 34.6B', 'Government Affairs<br>AED 27.1B',
                   'Financial Investments<br>AED 15.4B', 'Federal Expenses<br>AED 12.7B', 'Infrastructure<br>AED 2.6B',
                   'Education<br>AED 17.6B', 'Pensions<br>AED 5.5B', 'Healthcare<br>AED 5.5B', 'Social Affairs<br>AED 3.7B', 'Public Services<br>AED 1.8B'],
            parents=['', 'Total Budget<br>AED 92.4B', 'Total Budget<br>AED 92.4B', 'Total Budget<br>AED 92.4B', 
                    'Total Budget<br>AED 92.4B', 'Total Budget<br>AED 92.4B',
                    'Social Development<br>AED 34.6B', 'Social Development<br>AED 34.6B', 'Social Development<br>AED 34.6B',
                    'Social Development<br>AED 34.6B', 'Social Development<br>AED 34.6B'],
            values=[92.4, 34.6, 27.1, 15.4, 12.7, 2.6, 17.6, 5.5, 5.5, 3.7, 1.8],
            branchvalues='total',
            marker=dict(
                colors=['#1a1a2e', '#00D9A5', '#FFD700', '#FF6B6B', '#4ECDC4', '#95E1D3',
                       '#FFD700', '#00D9A5', '#FF6B6B', '#4ECDC4', '#95E1D3'],
                line=dict(width=2, color='#0a0a0a')
            ),
            textfont=dict(size=12, color='white', family='Orbitron'),
            hovertemplate='<b>%{label}</b><br>Amount: AED %{value}B<extra></extra>'
        ))

        fig_sunburst.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=600,
            margin=dict(t=0, b=0, l=0, r=0)
        )

        st.plotly_chart(fig_sunburst, use_container_width=True)

    with col_right:
        st.markdown("""
        <div class="glass-container" style="height: 600px; overflow-y: auto;">
            <h3 style="margin-top: 0;">🎯 Strategic Priorities</h3>
            <div style="margin-top: 20px;">
                <div style="padding: 15px; background: rgba(255,215,0,0.1); border-radius: 12px; margin-bottom: 15px; border-left: 4px solid #FFD700;">
                    <h4 style="margin: 0; color: #FFD700;">We The UAE 2031</h4>
                    <p style="margin: 5px 0; font-size: 0.9em; color: #ccc;">Double GDP by 2031</p>
                </div>
                <div style="padding: 15px; background: rgba(0,217,165,0.1); border-radius: 12px; margin-bottom: 15px; border-left: 4px solid #00D9A5;">
                    <h4 style="margin: 0; color: #00D9A5;">Zero Deficit</h4>
                    <p style="margin: 5px 0; font-size: 0.9em; color: #ccc;">4th Consecutive Year</p>
                </div>
                <div style="padding: 15px; background: rgba(255,107,107,0.1); border-radius: 12px; margin-bottom: 15px; border-left: 4px solid #FF6B6B;">
                    <h4 style="margin: 0; color: #FF6B6B;">Investment Surge</h4>
                    <p style="margin: 5px 0; font-size: 0.9em; color: #ccc;">+431% Financial Investments</p>
                </div>
                <div style="padding: 15px; background: rgba(78,205,196,0.1); border-radius: 12px; margin-bottom: 15px; border-left: 4px solid #4ECDC4;">
                    <h4 style="margin: 0; color: #4ECDC4;">Social Welfare</h4>
                    <p style="margin: 5px 0; font-size: 0.9em; color: #ccc;">37.4% of Total Budget</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Quick stats row
    st.markdown("---")
    st.subheader("📈 Key Performance Indicators")

    cols = st.columns(5)
    stats = [
        ("AED 347B", "5-Year Plan Total", "2022-2026"),
        ("Top 20", "Global FDI Target", "By 2031"),
        ("AED 238.7B", "Annual FDI Target", "2031 Goal"),
        ("15%", "Corporate Tax Rate", "OECD Aligned DMTT"),
        ("AED 170B", "Transport Plan", "By 2030")
    ]

    for col, (val, desc, note) in zip(cols, stats):
        with col:
            st.markdown(f"""
            <div style="text-align: center; padding: 20px; background: rgba(255,255,255,0.03); border-radius: 16px;">
                <div style="font-size: 1.8em; font-weight: 800; color: #FFD700; font-family: 'Orbitron';">{val}</div>
                <div style="font-size: 0.9em; color: #888; margin-top: 5px;">{desc}</div>
                <div style="font-size: 0.7em; color: #00D9A5; margin-top: 3px;">{note}</div>
            </div>
            """, unsafe_allow_html=True)

elif page == "📊 Expenditure Deep Dive":
    st.title("📊 Expenditure Analysis")
    st.markdown("### Deep dive into AED 92.4 Billion allocation")

    # Treemap visualization
    st.markdown("""
    <div class="glass-container">
        <h3>Hierarchical Budget Allocation (Treemap)</h3>
    </div>
    """, unsafe_allow_html=True)

    # Create hierarchical data
    treemap_data = pd.DataFrame({
        'Category': ['Social Development', 'Social Development', 'Social Development', 'Social Development', 'Social Development',
                    'Government Affairs', 'Financial Investments', 'Federal Expenses', 'Infrastructure'],
        'Subcategory': ['Education', 'Pensions', 'Healthcare', 'Social Affairs', 'Public Services',
                       'Government Affairs', 'Financial Investments', 'Federal Expenses', 'Infrastructure'],
        'Value': [17.6, 5.5, 5.5, 3.7, 1.8, 27.1, 15.4, 12.7, 2.6],
        'Parent': ['Social', 'Social', 'Social', 'Social', 'Social', 'Gov', 'Invest', 'Federal', 'Infra']
    })

    fig_treemap = px.treemap(treemap_data, path=['Category', 'Subcategory'], values='Value',
                            color='Value', color_continuous_scale=['#16213e', '#FFD700'],
                            title='Budget Allocation Hierarchy')

    fig_treemap.update_traces(
        texttemplate='<b>%{label}</b><br>AED %{value}B',
        textfont=dict(size=14, family='Orbitron'),
        hovertemplate='<b>%{label}</b><br>Amount: AED %{value}B<extra></extra>'
    )

    fig_treemap.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=600
    )

    st.plotly_chart(fig_treemap, use_container_width=True)

    # Detailed breakdown tabs
    tab1, tab2, tab3 = st.tabs(["📋 Main Categories", "🎓 Social Development Detail", "📊 Comparative Analysis"])

    with tab1:
        col1, col2 = st.columns([3, 2])

        with col1:
            # 3D-style bar chart
            fig_bar = go.Figure(data=[go.Bar(
                x=df_exp['Category'],
                y=df_exp['Amount_AED_B'],
                text=df_exp['Amount_AED_B'].apply(lambda x: f'AED {x}B'),
                textposition='outside',
                marker=dict(
                    color=df_exp['Color'],
                    line=dict(color='rgba(255,255,255,0.5)', width=2),
                    opacity=0.9
                ),
                hovertemplate='<b>%{x}</b><br>Amount: AED %{y}B<extra></extra>'
            )])

            fig_bar.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white', family='Orbitron'),
                xaxis=dict(tickangle=-45, gridcolor='rgba(255,255,255,0.1)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title='Amount (AED Billion)'),
                height=500,
                showlegend=False,
                margin=dict(t=50, b=100)
            )

            st.plotly_chart(fig_bar, use_container_width=True)

        with col2:
            st.markdown("""
            <div class="glass-container">
                <h4>Category Insights</h4>
            """, unsafe_allow_html=True)

            for idx, row in df_exp.iterrows():
                change_color = "#00D9A5" if row['Change_2025'] > 0 else "#888"
                change_text = f"+{row['Change_2025']}%" if row['Change_2025'] > 0 else "Baseline"

                st.markdown(f"""
                <div style="margin: 15px 0; padding: 15px; background: rgba(255,255,255,0.03); border-radius: 12px; border-left: 4px solid {row['Color']};">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="font-weight: 600; color: {row['Color']};">{row['Category']}</span>
                        <span style="font-size: 1.2em; font-weight: 800;">AED {row['Amount_AED_B']}B</span>
                    </div>
                    <div style="margin-top: 8px; font-size: 0.85em; color: #888;">
                        {row['Percentage']}% of total budget
                        <span style="color: {change_color}; margin-left: 10px;">▲ {change_text} vs 2025</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

    with tab2:
        st.markdown("### Social Development & Pensions Breakdown (AED 34.6 Billion)")

        col1, col2 = st.columns([2, 1])

        with col1:
            # Waterfall chart for social breakdown
            fig_waterfall = go.Figure(go.Waterfall(
                name="Social Budget",
                orientation="v",
                measure=["relative", "relative", "relative", "relative", "relative", "total"],
                x=df_social['Sub_Category'].tolist() + ['Total'],
                y=df_social['Amount_AED_B'].tolist() + [0],
                connector={"line": {"color": "rgba(255, 255, 255, 0.3)"}},
                decreasing={"marker": {"color": "#FF6B6B"}},
                increasing={"marker": {"color": "#00D9A5"}},
                totals={"marker": {"color": "#FFD700"}}
            ))

            fig_waterfall.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white', family='Orbitron'),
                height=500,
                showlegend=False
            )

            st.plotly_chart(fig_waterfall, use_container_width=True)

        with col2:
            st.markdown("""
            <div class="glass-container">
                <h4>Education Focus</h4>
                <p style="color: #ccc; font-size: 0.9em;">
                    Education dominates social spending at <span class="highlight-text">50.9%</span> of the social development budget.
                </p>
                <div style="margin-top: 20px;">
                    <div style="background: linear-gradient(90deg, #FFD700 0%, #FFD700 50.9%, rgba(255,255,255,0.1) 50.9%); height: 30px; border-radius: 15px; margin: 10px 0;"></div>
                    <div style="text-align: center; font-size: 0.8em; color: #888;">Education share of Social Budget</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Gauge chart for education
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=50.9,
                title={'text': "Education Share %", 'font': {'color': 'white', 'family': 'Orbitron'}},
                gauge={
                    'axis': {'range': [0, 100], 'tickcolor': 'white'},
                    'bar': {'color': '#FFD700'},
                    'bgcolor': 'rgba(0,0,0,0)',
                    'borderwidth': 2,
                    'bordercolor': 'white',
                    'steps': [
                        {'range': [0, 50], 'color': 'rgba(255,255,255,0.1)'},
                        {'range': [50, 100], 'color': 'rgba(255,215,0,0.2)'}
                    ],
                    'threshold': {
                        'line': {'color': 'red', 'width': 4},
                        'thickness': 0.75,
                        'value': 50.9
                    }
                }
            ))

            fig_gauge.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                height=300,
                margin=dict(t=0, b=0)
            )

            st.plotly_chart(fig_gauge, use_container_width=True)

    with tab3:
        st.markdown("### Year-over-Year Comparison")

        # Animated line chart
        fig_line = go.Figure()

        fig_line.add_trace(go.Scatter(
            x=df_yearly['Year'],
            y=df_yearly['Budget_AED_B'],
            mode='lines+markers+text',
            name='Budget',
            line=dict(color='#FFD700', width=4),
            marker=dict(size=15, color='#00D9A5', line=dict(color='#FFD700', width=2)),
            text=df_yearly['Budget_AED_B'].apply(lambda x: f'AED {x}B'),
            textposition='top center',
            textfont=dict(color='white', family='Orbitron')
        ))

        # Add growth rate as secondary y-axis
        fig_line.add_trace(go.Bar(
            x=df_yearly['Year'],
            y=df_yearly['Growth_Rate'],
            name='Growth %',
            marker=dict(color='rgba(255,107,107,0.6)'),
            yaxis='y2',
            text=df_yearly['Growth_Rate'].apply(lambda x: f'{x}%' if x > 0 else ''),
            textposition='outside',
            textfont=dict(color='white')
        ))

        fig_line.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white', family='Orbitron'),
            xaxis=dict(gridcolor='rgba(255,255,255,0.1)', tickmode='linear'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title='Budget (AED Billion)', range=[50, 100]),
            yaxis2=dict(gridcolor='rgba(255,255,255,0.1)', title='Growth Rate (%)', overlaying='y', side='right', range=[0, 35]),
            height=500,
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            hovermode='x unified'
        )

        st.plotly_chart(fig_line, use_container_width=True)

        # Highlight 2026 surge
        st.success("🚀 **2026 Surge**: The 29.2% increase in 2026 represents the largest year-over-year growth in the 5-year plan, driven primarily by the 431% increase in Financial Investments.")

elif page == "💰 Revenue Analysis":
    st.title("💰 Revenue Structure")
    st.markdown("### Understanding the AED 92.4 Billion Revenue Mix")

    st.info("ℹ️ **Note**: The UAE Ministry of Finance consolidates revenue reporting. Detailed line-item breakdowns are not publicly disclosed for strategic sensitivity. Below is an analytical reconstruction based on disclosed financing mechanisms.")

    col1, col2 = st.columns([2, 1])

    with col1:
        # Create a polar area chart for revenue sources
        fig_polar = go.Figure(go.Barpolar(
            r=[40, 25, 20, 15],  # Estimated proportions
            theta=['Hydrocarbon<br>Income', 'Corporate<br>Tax & DMTT', 'Investment<br>Dividends', 'Non-Oil<br>Revenues'],
            marker=dict(
                color=['#FFD700', '#00D9A5', '#FF6B6B', '#4ECDC4'],
                line=dict(color='white', width=2)
            ),
            opacity=0.8,
            text=['~40%', '~25%', '~20%', '~15%'],
            hovertemplate='<b>%{theta}</b><br>Est. Share: %{text}<extra></extra>'
        ))

        fig_polar.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            polar=dict(
                bgcolor='rgba(0,0,0,0)',
                radialaxis=dict(visible=False, range=[0, 50]),
                angularaxis=dict(gridcolor='rgba(255,255,255,0.2)', tickfont=dict(color='white', size=12))
            ),
            font=dict(family='Orbitron'),
            height=500
        )

        st.plotly_chart(fig_polar, use_container_width=True)

        st.caption("*Estimated revenue mix based on disclosed financing mechanisms and economic context")

    with col2:
        st.markdown("""
        <div class="glass-container">
            <h4>🔍 Revenue Insights</h4>
        """, unsafe_allow_html=True)

        for idx, row in df_revenue.iterrows():
            st.markdown(f"""
            <div style="margin: 20px 0; padding: 20px; background: rgba(255,255,255,0.03); border-radius: 16px; border-left: 4px solid {row['Color']};">
                <div style="display: flex; align-items: center; margin-bottom: 10px;">
                    <div style="width: 12px; height: 12px; background: {row['Color']}; border-radius: 50%; margin-right: 10px;"></div>
                    <span style="font-weight: 700; color: {row['Color']};">{row['Source']}</span>
                </div>
                <div style="font-size: 0.9em; color: #ccc; margin-bottom: 8px;">
                    <b>Contribution:</b> {row['Estimated_Contribution']}
                </div>
                <div style="font-size: 0.8em; color: #888; line-height: 1.4;">
                    {row['Notes']}
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # New tax section
    st.markdown("---")
    st.subheader("🆕 New Revenue Driver: Domestic Minimum Top-up Tax (DMTT)")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="metric-card" style="text-align: center;">
            <div style="font-size: 3em; margin-bottom: 10px;">15%</div>
            <div style="font-size: 1.2em; color: #FFD700; font-weight: 700;">Tax Rate</div>
            <div style="font-size: 0.9em; color: #888; margin-top: 10px;">OECD Pillar Two Aligned</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="metric-card" style="text-align: center;">
            <div style="font-size: 3em; margin-bottom: 10px;">Jan 2025</div>
            <div style="font-size: 1.2em; color: #00D9A5; font-weight: 700;">Effective Date</div>
            <div style="font-size: 0.9em; color: #888; margin-top: 10px;">Applied to Multinationals</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="metric-card" style="text-align: center;">
            <div style="font-size: 3em; margin-bottom: 10px;">Global</div>
            <div style="font-size: 1.2em; color: #FF6B6B; font-weight: 700;">Standard</div>
            <div style="font-size: 0.9em; color: #888; margin-top: 10px;">International Tax Reform</div>
        </div>
        """, unsafe_allow_html=True)

    # Interactive revenue calculator
    st.markdown("---")
    st.subheader("🧮 Revenue Contribution Calculator")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("""
        <div class="glass-container">
            <h4>Adjust Parameters</h4>
            <p style="font-size: 0.8em; color: #888;">Estimate revenue mix impact</p>
        </div>
        """, unsafe_allow_html=True)

        hydrocarbon = st.slider("Hydrocarbon Revenue %", 30, 50, 40)
        tax_rate = st.slider("Effective Tax Rate %", 10, 25, 15)
        investment_return = st.slider("Investment Return %", 5, 30, 15)

        # Calculate estimated revenue
        total_estimated = 92.4
        hydrocarbon_revenue = total_estimated * (hydrocarbon / 100)
        tax_revenue = total_estimated * 0.25 * (tax_rate / 15)  # Scaled estimate
        investment_revenue = total_estimated * 0.20 * (investment_return / 15)
        other = total_estimated - hydrocarbon_revenue - tax_revenue - investment_revenue

    with col2:
        # Dynamic pie chart based on sliders
        fig_pie = go.Figure(data=[go.Pie(
            labels=['Hydrocarbon', 'Corporate Tax', 'Investment Dividends', 'Other Non-Oil'],
            values=[hydrocarbon_revenue, tax_revenue, investment_revenue, other],
            hole=0.4,
            marker=dict(colors=['#FFD700', '#00D9A5', '#FF6B6B', '#4ECDC4'],
                       line=dict(color='#0a0a0a', width=2)),
            textinfo='label+percent',
            textfont=dict(size=12, color='white', family='Orbitron'),
            hovertemplate='<b>%{label}</b><br>AED %{value:.1f}B<br>%{percent}<extra></extra>'
        )])

        fig_pie.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white', family='Orbitron'),
            height=400,
            showlegend=True,
            legend=dict(orientation='h', yanchor='bottom', y=-0.1, xanchor='center', x=0.5),
            annotations=[dict(text=f'AED<br>{total_estimated}B', x=0.5, y=0.5, font_size=20, showarrow=False, font=dict(color='white', family='Orbitron'))]
        )

        st.plotly_chart(fig_pie, use_container_width=True)

elif page == "📈 5-Year Trends":
    st.title("📈 Historical Analysis & Trends")
    st.markdown("### 2022-2026 Federal Budget Cycle")

    # Create comprehensive timeline
    timeline_data = {
        'Year': [2022, 2023, 2024, 2025, 2026],
        'Budget': [58.9, 63.1, 64.1, 71.5, 92.4],
        'Cumulative': [58.9, 122.0, 186.1, 257.6, 350.0],
        'Social_Pct': [35, 36, 36, 37, 37.4],
        'Gov_Affairs_Pct': [32, 31, 31, 30, 29.3]
    }
    df_timeline = pd.DataFrame(timeline_data)

    # Area chart with cumulative
    fig_area = go.Figure()

    fig_area.add_trace(go.Scatter(
        x=df_timeline['Year'],
        y=df_timeline['Cumulative'],
        fill='tozeroy',
        name='Cumulative Spend',
        line=dict(color='#FFD700', width=3),
        fillcolor='rgba(255,215,0,0.2)',
        hovertemplate='Year: %{x}<br>Cumulative: AED %{y}B<extra></extra>'
    ))

    fig_area.add_trace(go.Bar(
        x=df_timeline['Year'],
        y=df_timeline['Budget'],
        name='Annual Budget',
        marker=dict(
            color=['#4ECDC4', '#95E1D3', '#FFD700', '#FF6B6B', '#00D9A5'],
            line=dict(color='white', width=1)
        ),
        opacity=0.8,
        hovertemplate='Year: %{x}<br>Budget: AED %{y}B<extra></extra>'
    ))

    fig_area.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white', family='Orbitron'),
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)', title='Fiscal Year'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title='Amount (AED Billion)'),
        height=500,
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        hovermode='x unified'
    )

    st.plotly_chart(fig_area, use_container_width=True)

    # Growth analysis
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="glass-container">
            <h4>📊 Growth Trajectory</h4>
            <table style="width: 100%; color: white; border-collapse: collapse;">
                <tr style="border-bottom: 1px solid rgba(255,255,255,0.2);">
                    <th style="padding: 12px; text-align: left;">Period</th>
                    <th style="padding: 12px; text-align: right;">Growth</th>
                    <th style="padding: 12px; text-align: right;">CAGR</th>
                </tr>
        """, unsafe_allow_html=True)

        # Calculate CAGRs
        cagr_2022_2025 = ((71.5/58.9)**(1/3) - 1) * 100
        cagr_2022_2026 = ((92.4/58.9)**(1/4) - 1) * 100
        jump_2025_2026 = ((92.4-71.5)/71.5) * 100

        periods = [
            ("2022-2025", f"+{((71.5-58.9)/58.9)*100:.1f}%", f"{cagr_2022_2025:.1f}%"),
            ("2025-2026", f"+{jump_2025_2026:.1f}%", "N/A (Single Year)"),
            ("2022-2026", f"+{((92.4-58.9)/58.9)*100:.1f}%", f"{cagr_2022_2026:.1f}%")
        ]

        for period, growth, cagr in periods:
            st.markdown(f"""
                <tr style="border-bottom: 1px solid rgba(255,255,255,0.1);">
                    <td style="padding: 12px; color: #FFD700;">{period}</td>
                    <td style="padding: 12px; text-align: right; color: #00D9A5;">{growth}</td>
                    <td style="padding: 12px; text-align: right; color: #888;">{cagr}</td>
                </tr>
            """, unsafe_allow_html=True)

        st.markdown("</table></div>", unsafe_allow_html=True)

    with col2:
        # Sector shift over time
        fig_shift = go.Figure()

        years = [2022, 2023, 2024, 2025, 2026]
        social_trend = [35, 36, 36, 37, 37.4]
        gov_trend = [32, 31, 31, 30, 29.3]
        invest_trend = [10, 12, 12, 5, 16.7]  # Estimated for pre-2026

        fig_shift.add_trace(go.Scatter(
            x=years, y=social_trend,
            mode='lines+markers',
            name='Social Development %',
            line=dict(color='#00D9A5', width=3),
            marker=dict(size=10)
        ))

        fig_shift.add_trace(go.Scatter(
            x=years, y=gov_trend,
            mode='lines+markers',
            name='Government Affairs %',
            line=dict(color='#FFD700', width=3),
            marker=dict(size=10)
        ))

        fig_shift.add_trace(go.Scatter(
            x=years, y=invest_trend,
            mode='lines+markers',
            name='Financial Investments %',
            line=dict(color='#FF6B6B', width=3),
            marker=dict(size=10)
        ))

        fig_shift.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white', family='Orbitron'),
            xaxis=dict(gridcolor='rgba(255,255,255,0.1)', title='Year'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title='Budget Share %', range=[0, 50]),
            height=400,
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            hovermode='x unified'
        )

        st.plotly_chart(fig_shift, use_container_width=True)

        st.caption("*2022-2025 investment percentages are estimates based on trend analysis")

    # Key milestones
    st.markdown("---")
    st.subheader("🎯 Strategic Milestones")

    milestones = [
        ("2022", "Zero-Based Budgeting", "Introduction of ZBB methodology, Decree-Law No. (26) of 2019 implementation"),
        ("2023", "Social Spending Focus", "Increased allocation to education and healthcare sectors"),
        ("2024", "Balanced Budget", "Maintained zero deficit while expanding social programs"),
        ("2025", "Investment Pivot", "Preparation for major investment surge, 11.5% budget increase"),
        ("2026", "Historic Expansion", "431% investment increase, 29.2% total budget growth, DMTT implementation")
    ]

    cols = st.columns(5)
    for col, (year, title, desc) in zip(cols, milestones):
        with col:
            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.03); border-radius: 16px; padding: 20px; height: 100%; border-top: 4px solid {'#FFD700' if year == '2026' else '#4ECDC4'};">
                <div style="font-size: 2em; font-weight: 800; color: {'#FFD700' if year == '2026' else '#4ECDC4'}; font-family: 'Orbitron';">{year}</div>
                <div style="font-weight: 700; margin: 10px 0; color: white;">{title}</div>
                <div style="font-size: 0.8em; color: #888; line-height: 1.4;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

elif page == "🎯 Budget Simulator":
    st.title("🎯 Interactive Budget Simulator")
    st.markdown("### Reallocate AED 92.4 Billion - See the Impact")

    st.warning("🎮 **Simulator Mode**: Adjust sliders to reallocate budget across sectors. This is an educational tool - actual budget figures are fixed by Cabinet decree.")

    # Initialize session state for simulator
    if 'sim_values' not in st.session_state:
        st.session_state.sim_values = {
            'Social': 34.6,
            'Government': 27.1,
            'Investment': 15.4,
            'Federal': 12.7,
            'Infrastructure': 2.6
        }

    total_budget = 92.4

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("""
        <div class="glass-container">
            <h4>🎛️ Allocation Controls</h4>
            <p style="font-size: 0.8em; color: #888;">Adjust sector allocations (Total must equal 92.4B)</p>
        </div>
        """, unsafe_allow_html=True)

        # Sliders for each category
        social = st.slider("Social Development", 20.0, 50.0, st.session_state.sim_values['Social'], 0.1)
        gov = st.slider("Government Affairs", 15.0, 40.0, st.session_state.sim_values['Government'], 0.1)
        invest = st.slider("Financial Investments", 5.0, 35.0, st.session_state.sim_values['Investment'], 0.1)
        federal = st.slider("Federal Expenses", 5.0, 25.0, st.session_state.sim_values['Federal'], 0.1)
        infra = st.slider("Infrastructure", 0.5, 10.0, st.session_state.sim_values['Infrastructure'], 0.1)

        current_total = social + gov + invest + federal + infra
        remaining = total_budget - current_total

        # Display status
        if abs(remaining) < 0.1:
            st.success(f"✅ Budget Balanced: AED {current_total:.1f}B / {total_budget}B")
        elif remaining > 0:
            st.warning(f"⚠️ Under-allocated: AED {remaining:.1f}B remaining")
        else:
            st.error(f"❌ Over-allocated: AED {abs(remaining):.1f}B over budget")

        # Auto-balance button
        if st.button("🔄 Auto-Balance to Actual 2026"):
            st.session_state.sim_values = {
                'Social': 34.6, 'Government': 27.1, 'Investment': 15.4,
                'Federal': 12.7, 'Infrastructure': 2.6
            }
            st.rerun()

    with col2:
        # Create comparison visualization
        categories = ['Social', 'Gov Affairs', 'Investment', 'Federal', 'Infrastructure']
        actual = [34.6, 27.1, 15.4, 12.7, 2.6]
        simulated = [social, gov, invest, federal, infra]

        fig_sim = go.Figure()

        fig_sim.add_trace(go.Bar(
            name='Actual 2026',
            x=categories,
            y=actual,
            marker=dict(color='rgba(255,215,0,0.7)', line=dict(color='#FFD700', width=2)),
            hovertemplate='%{x}<br>Actual: AED %{y}B<extra></extra>'
        ))

        fig_sim.add_trace(go.Bar(
            name='Your Simulation',
            x=categories,
            y=simulated,
            marker=dict(color='rgba(0,217,165,0.7)', line=dict(color='#00D9A5', width=2)),
            hovertemplate='%{x}<br>Simulated: AED %{y}B<extra></extra>'
        ))

        # Add variance line
        variance = [s - a for s, a in zip(simulated, actual)]
        fig_sim.add_trace(go.Scatter(
            name='Variance',
            x=categories,
            y=variance,
            mode='lines+markers',
            yaxis='y2',
            line=dict(color='#FF6B6B', width=3, dash='dot'),
            marker=dict(size=8, color='#FF6B6B'),
            hovertemplate='%{x}<br>Variance: AED %{y:.1f}B<extra></extra>'
        ))

        fig_sim.update_layout(
            barmode='group',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white', family='Orbitron'),
            xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title='Amount (AED Billion)', range=[0, 50]),
            yaxis2=dict(gridcolor='rgba(255,255,255,0.1)', title='Variance', overlaying='y', side='right', range=[-20, 20]),
            height=500,
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            hovermode='x unified'
        )

        st.plotly_chart(fig_sim, use_container_width=True)

    # Impact analysis
    st.markdown("---")
    st.subheader("📊 Impact Analysis of Your Changes")

    impact_cols = st.columns(5)
    changes = [
        ("Social Development", social - 34.6, "Citizens affected by social programs"),
        ("Government Affairs", gov - 27.1, "Administrative efficiency impact"),
        ("Financial Investments", invest - 15.4, "Future sovereign wealth growth"),
        ("Federal Expenses", federal - 12.7, "Operational continuity"),
        ("Infrastructure", infra - 2.6, "Long-term economic capacity")
    ]

    for col, (name, change, impact) in zip(impact_cols, changes):
        with col:
            color = '#00D9A5' if change > 0 else '#FF6B6B' if change < 0 else '#888'
            symbol = '▲' if change > 0 else '▼' if change < 0 else '—'

            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.03); border-radius: 16px; padding: 20px; text-align: center; border: 1px solid {color};">
                <div style="font-size: 0.9em; color: #888; margin-bottom: 10px;">{name}</div>
                <div style="font-size: 2em; color: {color}; font-weight: 800; font-family: 'Orbitron';">
                    {symbol} {abs(change):.1f}B
                </div>
                <div style="font-size: 0.7em; color: #666; margin-top: 10px; line-height: 1.3;">{impact}</div>
            </div>
            """, unsafe_allow_html=True)

elif page == "📑 Reports & Export":
    st.title("📑 Reports & Data Export")
    st.markdown("### Download comprehensive budget analysis")

    # Create exportable data
    @st.cache_data
    def convert_df_to_csv(df):
        return df.to_csv(index=False).encode('utf-8')

    @st.cache_data
    def create_excel_report():
        import io
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        output = io.BytesIO()
        workbook = Workbook()

        # Sheet 1: Summary
        ws1 = workbook.active
        ws1.title = "Budget Summary"

        headers = ['Metric', 'Value', 'Change', 'Notes']
        ws1.append(headers)

        summary_data = [
            ['Total Budget 2026', 'AED 92.4 Billion', '+29.2%', 'Historic high'],
            ['Social Development', 'AED 34.6 Billion', '+24%', '37.4% of budget'],
            ['Financial Investments', 'AED 15.4 Billion', '+431%', 'Major surge'],
            ['5-Year Plan Total', 'AED 347 Billion', '-', '2022-2026 cycle'],
            ['GDP Percentage', '4.6%', '+1.1pp', 'Up from 3.5% in 2025']
        ]

        for row in summary_data:
            ws1.append(row)

        # Sheet 2: Expenditure Detail
        ws2 = workbook.create_sheet("Expenditure Detail")
        ws2.append(['Category', 'Amount (AED B)', 'Percentage', 'Change from 2025'])
        for _, row in df_exp.iterrows():
            ws2.append([row['Category'], row['Amount_AED_B'], row['Percentage'], row['Change_2025']])

        # Sheet 3: Social Breakdown
        ws3 = workbook.create_sheet("Social Breakdown")
        ws3.append(['Sub-Category', 'Amount (AED B)', '% of Total Budget'])
        for _, row in df_social.iterrows():
            ws3.append([row['Sub_Category'], row['Amount_AED_B'], row['Percentage_of_Total']])

        # Sheet 4: Historical
        ws4 = workbook.create_sheet("Historical Data")
        ws4.append(['Year', 'Budget (AED B)', 'Growth Rate (%)'])
        for _, row in df_yearly.iterrows():
            ws4.append([row['Year'], row['Budget_AED_B'], row['Growth_Rate']])

        workbook.save(output)
        return output.getvalue()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="glass-container" style="text-align: center;">
            <h4>📊 Expenditure Data</h4>
            <p style="font-size: 0.8em; color: #888;">Main categories and allocations</p>
        </div>
        """, unsafe_allow_html=True)

        csv_exp = convert_df_to_csv(df_exp)
        st.download_button(
            label="⬇️ Download CSV",
            data=csv_exp,
            file_name='uae_budget_2026_expenditure.csv',
            mime='text/csv',
            use_container_width=True
        )

    with col2:
        st.markdown("""
        <div class="glass-container" style="text-align: center;">
            <h4>📈 Historical Trends</h4>
            <p style="font-size: 0.8em; color: #888;">2022-2026 comparison data</p>
        </div>
        """, unsafe_allow_html=True)

        csv_hist = convert_df_to_csv(df_yearly)
        st.download_button(
            label="⬇️ Download CSV",
            data=csv_hist,
            file_name='uae_budget_historical_2022_2026.csv',
            mime='text/csv',
            use_container_width=True
        )

    with col3:
        st.markdown("""
        <div class="glass-container" style="text-align: center;">
            <h4>📑 Complete Report</h4>
            <p style="font-size: 0.8em; color: #888;">Full Excel workbook with all sheets</p>
        </div>
        """, unsafe_allow_html=True)

        try:
            excel_data = create_excel_report()
            st.download_button(
                label="⬇️ Download Excel",
                data=excel_data,
                file_name='UAE_Federal_Budget_2026_Complete_Report.xlsx',
                mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                use_container_width=True
            )
        except:
            st.error("Excel export requires openpyxl. CSV downloads available above.")

    # Data preview
    st.markdown("---")
    st.subheader("🔍 Data Preview")

    tab1, tab2, tab3 = st.tabs(["Expenditure", "Social Detail", "Historical"])

    with tab1:
        st.dataframe(df_exp.style.highlight_max(subset=['Amount_AED_B'], color='#FFD700')
                           .highlight_min(subset=['Amount_AED_B'], color='#4ECDC4'),
                    use_container_width=True)

    with tab2:
        st.dataframe(df_social, use_container_width=True)

    with tab3:
        st.dataframe(df_yearly.style.highlight_max(subset=['Budget_AED_B'], color='#FFD700'),
                    use_container_width=True)

    # Methodology note
    st.markdown("---")
    st.markdown("""
    <div style="background: rgba(255,215,0,0.05); border-left: 4px solid #FFD700; padding: 20px; border-radius: 12px;">
        <h4 style="margin-top: 0; color: #FFD700;">📋 Data Methodology</h4>
        <p style="color: #ccc; font-size: 0.9em; line-height: 1.6;">
            All expenditure figures are sourced from official UAE Cabinet announcements (October 27, 2025) and Ministry of Finance disclosures. 
            Revenue breakdowns represent analytical estimates based on disclosed financing mechanisms (hydrocarbon income, corporate tax including DMTT, 
            investment dividends). Detailed revenue line-items are not publicly disclosed for strategic sensitivity. 
            Historical data (2022-2025) compiled from Federal General Budget Plan documentation.
        </p>
        <p style="color: #888; font-size: 0.8em; margin-top: 15px;">
            Last updated: February 2026 | Data confidence: High (Expenditure), Medium (Revenue composition estimates)
        </p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 30px; color: #666; font-size: 0.8em;">
    <p>🇦🇪 UAE Federal Budget 2026 Dashboard | Built with Streamlit & Plotly</p>
    <p style="font-size: 0.7em; margin-top: 10px;">
        Data sources: UAE Ministry of Finance, Cabinet announcements, Oxford Economics<br>
        For official data visit: <a href="https://mof.gov.ae" style="color: #FFD700;">mof.gov.ae</a>
    </p>
</div>
""", unsafe_allow_html=True)