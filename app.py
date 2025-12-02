import pandas as pd
from dash import Dash, html, dcc, dash_table, no_update
from dash.dependencies import Input, Output, State
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# 1. CARGA DE DATOS Y CONFIGURACIÓN
# ==========================================

# Intentamos cargar el archivo
try:
    df = pd.read_csv("df_final_id.csv")
    # Aseguramos que los IDs sean strings para evitar problemas de comparación
    # df['id'] = df['id'].astype(str) 
    df_tabla = df[['id', 'nombre']]
except Exception as e:
    print(f"Error cargando datos: {e}")
    df = pd.DataFrame()
    df_tabla = pd.DataFrame(columns=['id', 'nombre'])

# --- CONFIGURACIÓN DE COLUMNAS ---
# Ajusta estos nombres a los de tu CSV real

COLS_EMOCIONES = ['emo_anger', 'emo_disgust','emo_fear','emo_joy','emo_others', 'emo_sadness', 'emo_surprise']
COLS_SENTIMIENTOS = ['sent_neg', 'sent_neu', 'sent_pos'] 

COL_COMENTARIO = 'comentario'
COL_INTENSION = 'Intensión'
COL_SECTOR = 'Sector'
COL_PREDICCION = 'Predicción'

# --- CORRECCIÓN AQUÍ ---
# Ahora la decisión apunta a la misma columna que la predicción
COL_DECISION = 'Predicción' 

app = Dash(__name__, suppress_callback_exceptions=True)
server = app.server

# ==========================================
# 2. LAYOUT
# ==========================================
app.layout = html.Div(className="page", children=[
    html.Div(className="grid", children=[
        
        # --- HEADER ---
        html.Div(html.H1("Dashboard Elecciones 2025"), className="card header"),

        # --- TABLA (REGISTROS) ---
        html.Div(className="card card--table", children=[
            html.Div("Registros", className="card__title"),
            html.Div(style={'flex': '1', 'overflow': 'hidden', 'display': 'flex', 'flexDirection': 'column'}, children=[
                dash_table.DataTable(
                    id='card--table',
                    data=df_tabla.to_dict('records'),
                    columns=[{"name": str(i), "id": str(i)} for i in df_tabla.columns],
                    style_table={'height': '100%', 'overflowY': 'auto', 'width': '100%'},
                    fixed_rows={'headers': True},
                    style_cell={
                        'backgroundColor': '#111827', 'color': '#ffffff',
                        'borderBottom': '1px solid rgba(255, 255, 255, 0.1)',
                        'textAlign': 'left', 'padding': '12px', 'fontFamily': 'sans-serif',
                        'border': 'none', 'borderBottom': '1px solid rgba(255,255,255,0.1)'
                    },
                    style_header={
                        'backgroundColor': '#1f2937', 'fontWeight': 'bold', 'color': '#e5e7eb',
                        'borderBottom': '2px solid rgba(255, 255, 255, 0.2)'
                    },
                    style_data_conditional=[{
                        'if': {'state': 'active'},
                        'backgroundColor': 'rgba(59, 130, 246, 0.2)',
                        'border': '1px solid #3b82f6'
                    }],
                    row_selectable=False,
                    cell_selectable=True, 
                ),
            ])
        ]),

        # --- GRÁFICO EMOCIONES ---
        html.Div(className="card card--emo", children=[ 
            html.Div("Análisis de Emociones", className="card__title"),
            html.Div(className="graph-container", children=[
                dcc.Graph(id='graph-emo', style={'height': '80%', 'width': '80%'}, config={'displayModeBar': False})
            ])
        ]),

        # --- GRÁFICO SENTIMIENTOS ---
        html.Div(className="card card--sent", children=[ 
            html.Div("Sentimientos", className="card__title"),
             html.Div(className="graph-container", children=[
                dcc.Graph(id='graph-sent', style={'height': '80%', 'width': '80%'}, config={'displayModeBar': False})
            ])
        ]),

        # --- COMENTARIOS ---
        html.Div(className="card card--comment", children=[ 
            html.Div("Comentario del Usuario", className="card__title"),
            html.Div(id='content-comment', className='comment-box', children="Selecciona un usuario para ver su comentario.")
        ]),

        # --- INTENSIÓN ---
        html.Div(className="card card--intension", children=[ 
            html.Div("Detalle de Intensión", className="card__title"),
            html.Div(id='content-intension', style={'flex': '1', 'display': 'flex', 'alignItems': 'center'})
        ]),

        # --- DECISIÓN ---
        html.Div(className="card card--decision", children=[ 
            html.Div("Decisión Proyectada", className="card__title"),
            html.Div(id='content-decision', style={'flex': '1'})
        ]),
    ])
])

# ==========================================
# 3. CALLBACKS (Lógica)
# ==========================================
@app.callback(
    [Output('graph-emo', 'figure'),
     Output('graph-sent', 'figure'),
     Output('content-comment', 'children'),
     Output('content-intension', 'children'),
     Output('content-decision', 'children')],
    [Input('card--table', 'active_cell')],
    [State('card--table', 'derived_virtual_data')]
)
def update_dashboard(active_cell, rows):
    # Estilo vacío por defecto
    empty_fig = {
        "layout": {
            "xaxis": {"visible": False}, "yaxis": {"visible": False},
            "paper_bgcolor": "rgba(0,0,0,0)", "plot_bgcolor": "rgba(0,0,0,0)",
            "font": {"color": "white"}
        }
    }
    
    if not active_cell or not rows:
        return empty_fig, empty_fig, "Selecciona un usuario en la tabla", "", ""

    try:
        row_index = active_cell['row']
        selected_id = rows[row_index]['id']
        user_data = df[df['id'] == selected_id].iloc[0]
    except Exception as e:
        return empty_fig, empty_fig, "Error al seleccionar", "", ""

    # 1. Gráfico de Emociones
    emo_values = [user_data.get(col, 0) for col in COLS_EMOCIONES]
    fig_emo = px.bar(
        x=COLS_EMOCIONES, y=emo_values,
        labels={'x': 'Emoción', 'y': 'Valor'}, color=COLS_EMOCIONES,
    )
    fig_emo.update_layout(
        margin=dict(l=20, r=20, t=20, b=30),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'), showlegend=False,
        xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
    )
    fig_emo.update_traces(marker_line_width=0)

    # 2. Gráfico de Sentimientos
    sent_values = [user_data.get(col, 0) for col in COLS_SENTIMIENTOS]
    fig_sent = px.bar(
        x=COLS_SENTIMIENTOS, y=sent_values,
        color=COLS_SENTIMIENTOS, color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig_sent.update_layout(
        margin=dict(l=20, r=20, t=20, b=30),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'), showlegend=False,
        xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
    )

    # 3. Comentario
    comment_text = user_data.get(COL_COMENTARIO, "Sin comentario")

    # 4. Tabla de Intensión
    intension_val = user_data.get(COL_INTENSION, "-")
    sector_val = user_data.get(COL_SECTOR, "-")
    pred_val = user_data.get(COL_PREDICCION, "-")

    intension_content = html.Table(className="mini-table", children=[
        html.Thead(html.Tr([html.Th("INTENSIÓN"), html.Th("SECTOR"), html.Th("PREDICCIÓN")])),
        html.Tbody(html.Tr([
            html.Td(str(intension_val)),
            html.Td(str(sector_val)),
            html.Td(str(pred_val))
        ]))
    ])

    # 5. DECISIÓN (Con Mapeo de Nombre)
    # Obtenemos el valor de la columna que definimos arriba (ahora apunta a 'Predicción')
    raw_decision = user_data.get(COL_DECISION, "Indeciso")
    
    # --- LÓGICA DE LIMPIEZA DE TEXTO ---
    nombre_formateado = str(raw_decision)
    
    # Limpiamos si empieza con 'programa_'
    if "programa_" in nombre_formateado:
        # Quitamos 'programa_', cambiamos '_' por espacios y ponemos mayúsculas
        nombre_formateado = nombre_formateado.replace("programa_", "").replace("_", " ").title()
    elif nombre_formateado == "nan" or nombre_formateado == "None":
         nombre_formateado = "Indeciso"

    decision_content = html.Div(className="decision-box", children=[
        html.Div("Candidato Elegido", className="decision-label"),
        html.Div(nombre_formateado, className="decision-value")
    ])

    return fig_emo, fig_sent, comment_text, intension_content, decision_content

if __name__ == "__main__":
    app.run_server(host="0.0.0.0", port=8050, debug=False)