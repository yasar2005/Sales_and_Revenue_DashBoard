import base64, io
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, State, callback_context
from data_loader import load_data

app = Dash(__name__)
app.title = "Sales & Revenue Dashboard"

DEFAULT_FILE = "sample_data.csv"
df_default = load_data(DEFAULT_FILE)

# ── Layout ────────────────────────────────────────────────────────────────────
app.layout = html.Div(style={"fontFamily": "Segoe UI, sans-serif", "backgroundColor": "#f4f6f9", "minHeight": "100vh", "padding": "20px"}, children=[

    html.H1("📊 Sales & Revenue Analysis Dashboard",
            style={"textAlign": "center", "color": "#2c3e50", "marginBottom": "5px"}),

    # ── File Upload ──
    html.Div([
        dcc.Upload(
            id="upload-data",
            children=html.Div(["📁 Drag & Drop or ", html.A("Select CSV / Excel File")]),
            style={"borderWidth": "2px", "borderStyle": "dashed", "borderRadius": "8px",
                   "borderColor": "#aaa", "textAlign": "center", "padding": "12px",
                   "backgroundColor": "#fff", "cursor": "pointer", "marginBottom": "15px"},
            multiple=False
        ),
        html.Div(id="upload-status", style={"textAlign": "center", "color": "#27ae60", "marginBottom": "10px"}),
    ], style={"maxWidth": "600px", "margin": "0 auto"}),

    dcc.Store(id="stored-data"),

    # ── Filters ──
    html.Div([
        html.Div([
            html.Label("Region", style={"fontWeight": "bold"}),
            dcc.Dropdown(id="filter-region", multi=True, placeholder="All Regions",
                         style={"minWidth": "180px"})
        ], style={"flex": "1", "marginRight": "15px"}),

        html.Div([
            html.Label("Category", style={"fontWeight": "bold"}),
            dcc.Dropdown(id="filter-category", multi=True, placeholder="All Categories",
                         style={"minWidth": "180px"})
        ], style={"flex": "1", "marginRight": "15px"}),

        html.Div([
            html.Label("Product", style={"fontWeight": "bold"}),
            dcc.Dropdown(id="filter-product", multi=True, placeholder="All Products",
                         style={"minWidth": "200px"})
        ], style={"flex": "1", "marginRight": "15px"}),

        html.Div([
            html.Label("Date Range", style={"fontWeight": "bold"}),
            dcc.DatePickerRange(id="filter-date", display_format="YYYY-MM-DD")
        ], style={"flex": "1"}),
    ], style={"display": "flex", "flexWrap": "wrap", "gap": "10px",
              "backgroundColor": "#fff", "padding": "15px", "borderRadius": "10px",
              "boxShadow": "0 2px 6px rgba(0,0,0,0.08)", "marginBottom": "20px"}),

    # ── KPI Cards ──
    html.Div(id="kpi-cards", style={"display": "flex", "gap": "15px", "marginBottom": "20px", "flexWrap": "wrap"}),

    # ── Charts Row 1 ──
    html.Div([
        html.Div(dcc.Graph(id="chart-revenue-trend"), style={"flex": "2", "backgroundColor": "#fff",
            "borderRadius": "10px", "boxShadow": "0 2px 6px rgba(0,0,0,0.08)", "padding": "10px"}),
        html.Div(dcc.Graph(id="chart-category-pie"), style={"flex": "1", "backgroundColor": "#fff",
            "borderRadius": "10px", "boxShadow": "0 2px 6px rgba(0,0,0,0.08)", "padding": "10px"}),
    ], style={"display": "flex", "gap": "15px", "marginBottom": "20px", "flexWrap": "wrap"}),

    # ── Charts Row 2 ──
    html.Div([
        html.Div(dcc.Graph(id="chart-top-products"), style={"flex": "1", "backgroundColor": "#fff",
            "borderRadius": "10px", "boxShadow": "0 2px 6px rgba(0,0,0,0.08)", "padding": "10px"}),
        html.Div(dcc.Graph(id="chart-region-bar"), style={"flex": "1", "backgroundColor": "#fff",
            "borderRadius": "10px", "boxShadow": "0 2px 6px rgba(0,0,0,0.08)", "padding": "10px"}),
        html.Div(dcc.Graph(id="chart-profit-margin"), style={"flex": "1", "backgroundColor": "#fff",
            "borderRadius": "10px", "boxShadow": "0 2px 6px rgba(0,0,0,0.08)", "padding": "10px"}),
    ], style={"display": "flex", "gap": "15px", "flexWrap": "wrap"}),
])


# ── Helpers ───────────────────────────────────────────────────────────────────
def kpi_card(title, value, color):
    return html.Div([
        html.P(title, style={"margin": "0", "fontSize": "13px", "color": "#7f8c8d"}),
        html.H3(value, style={"margin": "5px 0 0", "color": color}),
    ], style={"flex": "1", "minWidth": "160px", "backgroundColor": "#fff", "borderRadius": "10px",
              "padding": "15px 20px", "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
              "borderLeft": f"5px solid {color}"})


# ── Upload callback ───────────────────────────────────────────────────────────
@app.callback(
    Output("stored-data", "data"),
    Output("upload-status", "children"),
    Input("upload-data", "contents"),
    State("upload-data", "filename"),
    prevent_initial_call=True
)
def store_uploaded(contents, filename):
    if contents is None:
        return None, ""
    content_type, content_string = contents.split(",")
    decoded = base64.b64decode(content_string)
    try:
        if filename.endswith(".csv"):
            df = pd.read_csv(io.StringIO(decoded.decode("utf-8")))
        else:
            df = pd.read_excel(io.BytesIO(decoded))
        df["Date"] = pd.to_datetime(df["Date"])
        df["Month"] = df["Date"].dt.to_period("M").astype(str)
        df["Profit"] = df["Revenue"] - df["Cost"]
        return df.to_json(date_format="iso"), f"✅ Loaded: {filename}"
    except Exception as e:
        return None, f"❌ Error: {e}"


# ── Filter options callback ───────────────────────────────────────────────────
@app.callback(
    Output("filter-region", "options"),
    Output("filter-category", "options"),
    Output("filter-product", "options"),
    Output("filter-date", "min_date_allowed"),
    Output("filter-date", "max_date_allowed"),
    Output("filter-date", "start_date"),
    Output("filter-date", "end_date"),
    Input("stored-data", "data"),
)
def update_filter_options(stored):
    df = pd.read_json(io.StringIO(stored), convert_dates=["Date"]) if stored else df_default
    opts = lambda col: [{"label": v, "value": v} for v in sorted(df[col].unique())]
    mn, mx = df["Date"].min().date(), df["Date"].max().date()
    return opts("Region"), opts("Category"), opts("Product"), mn, mx, mn, mx


# ── Main dashboard callback ───────────────────────────────────────────────────
@app.callback(
    Output("kpi-cards", "children"),
    Output("chart-revenue-trend", "figure"),
    Output("chart-category-pie", "figure"),
    Output("chart-top-products", "figure"),
    Output("chart-region-bar", "figure"),
    Output("chart-profit-margin", "figure"),
    Input("stored-data", "data"),
    Input("filter-region", "value"),
    Input("filter-category", "value"),
    Input("filter-product", "value"),
    Input("filter-date", "start_date"),
    Input("filter-date", "end_date"),
)
def update_dashboard(stored, regions, categories, products, start_date, end_date):
    df = pd.read_json(io.StringIO(stored), convert_dates=["Date"]) if stored else df_default.copy()

    if start_date:
        df = df[df["Date"] >= start_date]
    if end_date:
        df = df[df["Date"] <= end_date]
    if regions:
        df = df[df["Region"].isin(regions)]
    if categories:
        df = df[df["Category"].isin(categories)]
    if products:
        df = df[df["Product"].isin(products)]

    # KPIs
    total_revenue = df["Revenue"].sum()
    total_units = df["Units_Sold"].sum()
    total_profit = df["Profit"].sum()
    margin = (total_profit / total_revenue * 100) if total_revenue else 0

    cards = [
        kpi_card("Total Revenue", f"${total_revenue:,.0f}", "#2980b9"),
        kpi_card("Total Units Sold", f"{total_units:,}", "#27ae60"),
        kpi_card("Total Profit", f"${total_profit:,.0f}", "#8e44ad"),
        kpi_card("Profit Margin", f"{margin:.1f}%", "#e67e22"),
    ]

    # Revenue trend (monthly)
    trend = df.groupby("Month")["Revenue"].sum().reset_index().sort_values("Month")
    fig_trend = px.line(trend, x="Month", y="Revenue", markers=True,
                        title="Monthly Revenue Trend",
                        color_discrete_sequence=["#2980b9"])
    fig_trend.update_layout(margin=dict(t=40, b=20), plot_bgcolor="#fff")

    # Category pie
    cat_rev = df.groupby("Category")["Revenue"].sum().reset_index()
    fig_pie = px.pie(cat_rev, names="Category", values="Revenue",
                     title="Revenue by Category", hole=0.4)
    fig_pie.update_layout(margin=dict(t=40, b=20))

    # Top products bar
    prod_rev = df.groupby("Product")["Revenue"].sum().reset_index().sort_values("Revenue", ascending=True)
    fig_products = px.bar(prod_rev, x="Revenue", y="Product", orientation="h",
                          title="Top Products by Revenue",
                          color="Revenue", color_continuous_scale="Blues")
    fig_products.update_layout(margin=dict(t=40, b=20), plot_bgcolor="#fff", coloraxis_showscale=False)

    # Region bar
    reg_rev = df.groupby("Region")["Revenue"].sum().reset_index()
    fig_region = px.bar(reg_rev, x="Region", y="Revenue", title="Revenue by Region",
                        color="Region", color_discrete_sequence=px.colors.qualitative.Set2)
    fig_region.update_layout(margin=dict(t=40, b=20), plot_bgcolor="#fff", showlegend=False)

    # Profit margin by product
    pm = df.groupby("Product").agg(Revenue=("Revenue", "sum"), Profit=("Profit", "sum")).reset_index()
    pm["Margin %"] = (pm["Profit"] / pm["Revenue"] * 100).round(1)
    fig_margin = px.bar(pm.sort_values("Margin %", ascending=False),
                        x="Product", y="Margin %", title="Profit Margin % by Product",
                        color="Margin %", color_continuous_scale="RdYlGn")
    fig_margin.update_layout(margin=dict(t=40, b=20), plot_bgcolor="#fff", coloraxis_showscale=False)

    return cards, fig_trend, fig_pie, fig_products, fig_region, fig_margin


if __name__ == "__main__":
    app.run(debug=True)
