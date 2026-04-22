# app.py - For Plotly Dash Enterprise
import dash
from dash import dcc, html, Input, Output, callback
import plotly.graph_objs as go
import random
from datetime import datetime
import pandas as pd

# Initialize Dash app for Dash Enterprise
app = dash.Dash(__name__, suppress_callback_exceptions=True)
server = app.server  # Required for Dash Enterprise deployment

# Simulated data generator (same logic as before)
class DataSimulator:
    def __init__(self):
        self.temperature = 1395
        self.fuel_rate = 9.5
        self.feed_rate = 150
        self.fan_speed = 85
        self.moisture = 5
        self.history = []
        
    def get_data(self):
        # Add random variations
        self.temperature += random.uniform(-3, 3)
        self.temperature = max(1350, min(1450, self.temperature))
        
        self.fuel_rate += random.uniform(-0.3, 0.3)
        self.fuel_rate = max(8, min(12, self.fuel_rate))
        
        self.feed_rate += random.uniform(-2, 2)
        self.feed_rate = max(140, min(160, self.feed_rate))
        
        self.fan_speed += random.uniform(-1.5, 1.5)
        self.fan_speed = max(75, min(95, self.fan_speed))
        
        self.moisture += random.uniform(-0.3, 0.3)
        self.moisture = max(2, min(8, self.moisture))
        
        # Optimize fuel mix based on temperature
        temp_diff = 1400 - self.temperature
        
        if abs(temp_diff) < 2:
            coal = 70
            tyre = 30
            alt = 0
            fuel_status = "Stable"
            recommendation = "✅ Target temperature achieved. Maintain current fuel mix."
        elif temp_diff > 0:
            coal = min(85, 70 + temp_diff / 10)
            tyre = 30 - (coal - 70) / 2
            alt = (coal - 70) / 2
            fuel_status = "Increasing Heat"
            recommendation = "⚠️ Temperature below target. Increase coal ratio by 3%."
        else:
            alt = min(20, abs(temp_diff) / 10)
            coal = 70 - alt
            tyre = 30
            fuel_status = "Reducing Heat"
            recommendation = "⚠️ Temperature above target. Increase alternative fuel ratio."
        
        # Calculate savings
        cost_saving = ((120 - (coal/100*120 + tyre/100*80 + alt/100*60)) / 120) * 100
        co2_saving = ((2.5 - (coal/100*2.5 + tyre/100*1.8 + alt/100*1.2)) / 2.5) * 100
        
        data = {
            'timestamp': datetime.now(),
            'temperature': round(self.temperature, 1),
            'coal_percent': round(coal, 1),
            'tyre_percent': round(tyre, 1),
            'alt_percent': round(alt, 1),
            'cost_savings': round(max(0, cost_saving), 1),
            'co2_savings': round(max(0, co2_saving), 1),
            'fuel_rate': round(self.fuel_rate, 1),
            'feed_rate': round(self.feed_rate, 0),
            'fan_speed': round(self.fan_speed, 0),
            'moisture': round(self.moisture, 1),
            'fuel_status': fuel_status,
            'recommendation': recommendation
        }
        
        # Store history for trend charts
        self.history.append(data)
        if len(self.history) > 20:  # Keep last 20 data points
            self.history.pop(0)
            
        return data

# Initialize simulator
simulator = DataSimulator()

# Define color scheme
colors = {
    'background': '#1a1a2e',
    'card': 'rgba(0, 0, 0, 0.5)',
    'text': '#ffffff',
    'text_muted': '#bdc3c7',
    'primary': '#e74c3c',
    'success': '#2ecc71',
    'warning': '#f1c40f',
    'info': '#3498db'
}

# Define layout
app.layout = html.Div([
    # Hidden div for interval trigger
    dcc.Interval(id='interval-component', interval=5000, n_intervals=0),
    
    # Main container
    html.Div([
        # Navbar
        html.Div([
            html.Div([
                html.Span("🏭 Berber Cement - AI Fuel Optimization", 
                         style={'fontSize': '24px', 'fontWeight': 'bold'})
            ]),
            html.Div([
                html.Span("👤 Plant Manager", style={'marginRight': '20px'}),
                html.Span("🎭 Ammar", style={'marginRight': '20px'}),
                html.Button("Logout", id="logout-btn", n_clicks=0, 
                           style={'backgroundColor': colors['primary'], 
                                  'border': 'none', 'padding': '10px 20px',
                                  'borderRadius': '5px', 'cursor': 'pointer'})
            ], style={'display': 'flex', 'alignItems': 'center'})
        ], style={
            'background': 'rgba(44, 62, 80, 0.95)',
            'padding': '15px 30px',
            'borderRadius': '10px',
            'marginBottom': '30px',
            'display': 'flex',
            'justifyContent': 'space-between',
            'alignItems': 'center'
        }),
        
        # Header
        html.Div([
            html.H1("🔥 AI-Powered Kiln Optimization Platform", 
                   style={'textAlign': 'center', 'marginBottom': '10px'}),
            html.P("Real-time temperature prediction & fuel optimization using AI",
                  style={'textAlign': 'center', 'marginBottom': '20px'})
        ]),
        
        # Row 1: Temperature and Fuel Mix
        html.Div([
            # Temperature Gauge Card
            html.Div([
                html.H3("Current Kiln Temperature", style={'textAlign': 'center'}),
                dcc.Graph(id="temperature-gauge", config={'displayModeBar': False}),
                html.Div(id="temp-status", style={'marginTop': '10px', 'padding': '10px', 'borderRadius': '5px'}),
                html.Div("Target: 1400°C", style={'textAlign': 'center', 'color': colors['text_muted']})
            ], style={'background': colors['card'], 'borderRadius': '15px', 'padding': '20px', 'backdropFilter': 'blur(10px)'}),
            
            # Fuel Mix Card
            html.Div([
                html.H3("Optimized Fuel Mix", style={'textAlign': 'center'}),
                dcc.Graph(id="fuel-mix-chart", config={'displayModeBar': False}),
                html.Div(id="fuel-status", style={'textAlign': 'center', 'marginTop': '15px'})
            ], style={'background': colors['card'], 'borderRadius': '15px', 'padding': '20px', 'backdropFilter': 'blur(10px)'})
        ], style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '20px', 'marginBottom': '20px'}),
        
        # Row 2: Metrics
        html.Div([
            # Cost Savings Card
            html.Div([
                html.Div("💰 Cost Savings", style={'textAlign': 'center'}),
                html.Div(id="cost-savings", style={'fontSize': '36px', 'fontWeight': 'bold', 'textAlign': 'center', 'margin': '10px 0'}),
                html.Div("vs 100% Coal", style={'textAlign': 'center', 'color': colors['text_muted']})
            ], style={'background': colors['card'], 'borderRadius': '15px', 'padding': '20px', 'textAlign': 'center'}),
            
            # CO2 Savings Card
            html.Div([
                html.Div("🌿 CO₂ Savings", style={'textAlign': 'center'}),
                html.Div(id="co2-savings", style={'fontSize': '36px', 'fontWeight': 'bold', 'textAlign': 'center', 'margin': '10px 0'}),
                html.Div("Reduced Emissions", style={'textAlign': 'center', 'color': colors['text_muted']})
            ], style={'background': colors['card'], 'borderRadius': '15px', 'padding': '20px', 'textAlign': 'center'}),
            
            # AI Confidence Card
            html.Div([
                html.Div("🎯 AI Confidence", style={'textAlign': 'center'}),
                html.Div("94.5%", style={'fontSize': '36px', 'fontWeight': 'bold', 'textAlign': 'center', 'margin': '10px 0'}),
                html.Div("Prediction Accuracy", style={'textAlign': 'center', 'color': colors['text_muted']})
            ], style={'background': colors['card'], 'borderRadius': '15px', 'padding': '20px', 'textAlign': 'center'})
        ], style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr 1fr', 'gap': '20px', 'marginBottom': '20px'}),
        
        # Row 3: Process Parameters
        html.Div([
            html.H3("📊 Real-Time Process Parameters", style={'marginBottom': '20px'}),
            html.Div([
                # Fuel Rate
                html.Div([
                    html.Div("Fuel Rate", style={'textAlign': 'center'}),
                    html.Div(id="fuel-rate", style={'fontSize': '20px', 'fontWeight': 'bold', 'marginTop': '5px', 'textAlign': 'center'})
                ], style={'padding': '10px', 'background': 'rgba(255, 255, 255, 0.1)', 'borderRadius': '10px'}),
                
                # Feed Rate
                html.Div([
                    html.Div("Feed Rate", style={'textAlign': 'center'}),
                    html.Div(id="feed-rate", style={'fontSize': '20px', 'fontWeight': 'bold', 'marginTop': '5px', 'textAlign': 'center'})
                ], style={'padding': '10px', 'background': 'rgba(255, 255, 255, 0.1)', 'borderRadius': '10px'}),
                
                # Fan Speed
                html.Div([
                    html.Div("Fan Speed", style={'textAlign': 'center'}),
                    html.Div(id="fan-speed", style={'fontSize': '20px', 'fontWeight': 'bold', 'marginTop': '5px', 'textAlign': 'center'})
                ], style={'padding': '10px', 'background': 'rgba(255, 255, 255, 0.1)', 'borderRadius': '10px'}),
                
                # Raw Moisture
                html.Div([
                    html.Div("Raw Moisture", style={'textAlign': 'center'}),
                    html.Div(id="moisture", style={'fontSize': '20px', 'fontWeight': 'bold', 'marginTop': '5px', 'textAlign': 'center'})
                ], style={'padding': '10px', 'background': 'rgba(255, 255, 255, 0.1)', 'borderRadius': '10px'})
            ], style={'display': 'grid', 'gridTemplateColumns': 'repeat(4, 1fr)', 'gap': '15px'})
        ], style={'background': colors['card'], 'borderRadius': '15px', 'padding': '20px', 'marginBottom': '20px'}),
        
        # Row 4: AI Recommendation
        html.Div([
            html.H3("🤖 AI Recommendation", style={'marginBottom': '10px'}),
            html.Div(id="recommendation", style={'padding': '10px', 'borderRadius': '5px'})
        ], style={'background': colors['card'], 'borderRadius': '15px', 'padding': '20px', 'marginBottom': '20px'}),
        
        # Row 5: Temperature Trend
        html.Div([
            html.H3("📈 Temperature Trend (Last 20 readings)", style={'marginBottom': '20px'}),
            dcc.Graph(id="temperature-trend", config={'displayModeBar': False})
        ], style={'background': colors['card'], 'borderRadius': '15px', 'padding': '20px'})
        
    ], style={'maxWidth': '1400px', 'margin': '0 auto', 'padding': '20px'})
], style={
    'fontFamily': "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
    'background': f'linear-gradient(135deg, {colors["background"]} 0%, #16213e 50%, #0f3460 100%)',
    'color': colors['text'],
    'minHeight': '100vh',
    'padding': '20px'
})

# Callbacks
@callback(
    [Output("temperature-gauge", "figure"),
     Output("fuel-mix-chart", "figure"),
     Output("cost-savings", "children"),
     Output("co2-savings", "children"),
     Output("fuel-rate", "children"),
     Output("feed-rate", "children"),
     Output("fan-speed", "children"),
     Output("moisture", "children"),
     Output("fuel-status", "children"),
     Output("recommendation", "children"),
     Output("recommendation", "style"),
     Output("temp-status", "children"),
     Output("temp-status", "style"),
     Output("temperature-trend", "figure")],
    Input("interval-component", "n_intervals")
)
def update_dashboard(n):
    # Get latest data
    data = simulator.get_data()
    
    # Create temperature gauge
    temp_gauge = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = data['temperature'],
        title = {'text': "Temperature (°C)", 'font': {'size': 16, 'color': 'white'}},
        number = {'font': {'size': 40, 'color': 'white'}},
        gauge = {
            'axis': {'range': [1350, 1450], 'tickwidth': 1, 'tickcolor': "white"},
            'bar': {'color': colors['primary']},
            'bgcolor': "rgba(0,0,0,0)",
            'borderwidth': 2,
            'bordercolor': "white",
            'steps': [
                {'range': [1350, 1380], 'color': "rgba(46, 204, 113, 0.3)"},
                {'range': [1380, 1420], 'color': "rgba(46, 204, 113, 0.6)"},
                {'range': [1420, 1450], 'color': "rgba(231, 76, 60, 0.3)"}
            ],
            'threshold': {
                'line': {'color': "white", 'width': 4},
                'thickness': 0.75,
                'value': 1400
            }
        }
    ))
    
    temp_gauge.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': 'white'},
        height=300,
        margin=dict(l=20, r=20, t=50, b=20)
    )
    
    # Create fuel mix pie chart
    fuel_mix = go.Figure(data=[go.Pie(
        labels=['Coal', 'Tyre Chips', 'Alternative'],
        values=[data['coal_percent'], data['tyre_percent'], data['alt_percent']],
        hole=0.4,
        marker_colors=[colors['primary'], colors['warning'], colors['success']],
        textfont={'color': 'white', 'size': 14},
        textinfo='label+percent',
        insidetextorientation='radial'
    )])
    
    fuel_mix.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': 'white'},
        height=300,
        margin=dict(l=20, r=20, t=20, b=20)
    )
    
    # Determine status styles
    temp_diff = abs(data['temperature'] - 1400)
    if temp_diff < 10:
        temp_status_text = "✅ Temperature within optimal range"
        temp_status_style = {'backgroundColor': 'rgba(46, 204, 113, 0.3)', 'borderLeft': f'4px solid {colors["success"]}', 'padding': '10px', 'borderRadius': '5px'}
        fuel_status_style = {'color': colors['success']}
    elif data['temperature'] > 1400:
        temp_status_text = "⚠️ Temperature above target"
        temp_status_style = {'backgroundColor': 'rgba(241, 196, 15, 0.3)', 'borderLeft': f'4px solid {colors["warning"]}', 'padding': '10px', 'borderRadius': '5px'}
        fuel_status_style = {'color': colors['warning']}
    else:
        temp_status_text = "⚠️ Temperature below target"
        temp_status_style = {'backgroundColor': 'rgba(241, 196, 15, 0.3)', 'borderLeft': f'4px solid {colors["warning"]}', 'padding': '10px', 'borderRadius': '5px'}
        fuel_status_style = {'color': colors['warning']}
    
    # Recommendation style
    if "✅" in data['recommendation']:
        rec_style = {'backgroundColor': 'rgba(46, 204, 113, 0.3)', 'borderLeft': f'4px solid {colors["success"]}', 'padding': '10px', 'borderRadius': '5px'}
    else:
        rec_style = {'backgroundColor': 'rgba(241, 196, 15, 0.3)', 'borderLeft': f'4px solid {colors["warning"]}', 'padding': '10px', 'borderRadius': '5px'}
    
    # Create temperature trend chart
    trend_df = pd.DataFrame(simulator.history)
    if len(trend_df) > 0:
        trend_chart = go.Figure()
        trend_chart.add_trace(go.Scatter(
            x=trend_df['timestamp'],
            y=trend_df['temperature'],
            mode='lines+markers',
            name='Temperature',
            line=dict(color=colors['primary'], width=2),
            marker=dict(size=6, color=colors['primary'])
        ))
        trend_chart.add_hline(y=1400, line_dash="dash", line_color="white", 
                              annotation_text="Target (1400°C)", annotation_position="top right")
        trend_chart.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font={'color': 'white'},
            xaxis_title="Time",
            yaxis_title="Temperature (°C)",
            xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)'),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)', range=[1350, 1450]),
            height=400,
            margin=dict(l=50, r=50, t=50, b=50)
        )
    else:
        trend_chart = go.Figure()
        trend_chart.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font={'color': 'white'},
            annotations=[dict(text="Collecting data...", x=0.5, y=0.5, showarrow=False)]
        )
    
    return (
        temp_gauge,
        fuel_mix,
        f"{data['cost_savings']}%",
        f"{data['co2_savings']}%",
        f"{data['fuel_rate']} T/h",
        f"{data['feed_rate']} T/h",
        f"{data['fan_speed']} %",
        f"{data['moisture']} %",
        html.Span(f"Status: {data['fuel_status']}", style=fuel_status_style),
        data['recommendation'],
        rec_style,
        temp_status_text,
        temp_status_style,
        trend_chart
    )

# Run the app
if __name__ == '__main__':
    app.run_server(debug=True, port=8050)