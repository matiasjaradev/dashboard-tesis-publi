import pandas as pd
from dash import Dash, html, dcc, dash_table
from dash.dependencies import Input, Output, State
import plotly.express as px

df = pd.read_csv("df_final_id.csv")
df_tabla = df[['id', 'nombre']]

app = Dash()
server = app.server

app.layout = html.Div(className="page", children=[
    html.Div(className="grid", children=[
        html.Div("Dahboard Elecciones 2025", className="card header"),            # <-- header (grid-area: header)

        html.Div(className="card card--table", children=[
            html.Div("Registros", className="card__title"),
            
            # --- NUEVO CONTENEDOR FLEXIBLE ---
            # Este Div actuará como wrapper para ocupar el espacio restante
            html.Div(style={'flex': '1', 'overflow': 'hidden', 'display': 'flex', 'flexDirection': 'column'}, children=[
                dash_table.DataTable(
                    id='card--table',
                    data=df_tabla.to_dict('records'),
                    columns=[{"name": str(i), "id": str(i)} for i in df_tabla.columns],
                    
                    # --- ESTILOS DE LA TABLA ---
                    style_table={
                        'height': '100%',  # CAMBIO: Ahora usa el 100% del contenedor flexible
                        'overflowY': 'auto',
                        'width': '90%',
                        'marginLeft': 'auto',
                        'marginRight': 'auto',
                    },
                    fixed_rows={'headers': True}, 
                    
                    style_cell={
                        'backgroundColor': '#111827',
                        'color': '#ffffff',
                        'borderBottom': '1px solid rgba(255, 255, 255, 0.1)',
                        'borderLeft': 'none',
                        'borderRight': 'none',
                        'borderTop': 'none',
                        'textAlign': 'left',
                        'padding': '12px',
                        'fontFamily': 'sans-serif'
                    },
                    style_header={
                        'backgroundColor': '#1f2937',
                        'fontWeight': 'bold',
                        'color': '#e5e7eb',
                        'border': 'none',
                        'borderBottom': '2px solid rgba(255, 255, 255, 0.2)'
                    },
                    style_data_conditional=[
                        {
                            'if': {'state': 'active'},
                            'backgroundColor': 'rgba(255, 0, 100, 0.2)',
                            'border': '1px solid #ff0064'
                        }
                    ]
                )
            ])
        ]),

        html.Div(className="card card--emo", children=[ html.Div("Análisis", className="card__title") ]),
        html.Div(className="card card--sent", children=[ html.Div("Emociones", className="card__title") ]),

        html.Div(className="card card--comment", children=[ html.Div("Comments", className="card__title") ]),
        html.Div(className="card card--intension", children=[ html.Div("Intension", className="card__title") ]),
        html.Div(className="card card--decision", children=[ html.Div("Decision", className="card__title") ]),
    ])
])
if __name__ == "__main__":
    app.run(debug=True)
