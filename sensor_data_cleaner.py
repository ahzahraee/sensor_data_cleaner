import pandas as pd
import plotly.graph_objs as go
from dash import Dash, dcc, html, Input, Output, State, ctx
import dash_bootstrap_components as dbc
from dash.exceptions import PreventUpdate

app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

# Add custom CSS for the graph
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            .js-plotly-plot {
                cursor: crosshair;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# Global variables to store data and selections
data_store = {'df': None, 'filename': None}
selection_store = {'points': []}

app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H2("Sensor Data Cleaning Tool", className="mt-3 mb-4"),
        ])
    ]),
    
    dbc.Row([
        dbc.Col([
            dbc.Label("Load CSV File:"),
            dcc.Upload(
                id='upload-data',
                children=html.Div([
                    'Drag and Drop or ',
                    html.A('Select CSV File')
                ]),
                style={
                    'width': '100%',
                    'height': '60px',
                    'lineHeight': '60px',
                    'borderWidth': '1px',
                    'borderStyle': 'dashed',
                    'borderRadius': '5px',
                    'textAlign': 'center',
                    'margin': '10px'
                },
                multiple=False
            ),
        ], width=12)
    ]),
    
    dbc.Row([
        dbc.Col([
            html.Div(id='file-info', className="mt-2 mb-3"),
        ])
    ]),
    
    dbc.Row([
        dbc.Col([
            dbc.Label("Select Column to Display:"),
            dcc.Dropdown(
                id='column-selector',
                placeholder="Select a column...",
                clearable=False,
                className="mb-3"
            ),
        ], width=4)
    ]),
    
    dbc.Row([
        dbc.Col([
            dcc.Graph(
                id='data-plot', 
                config={
                    'displayModeBar': True,
                    'scrollZoom': True,
                    'modeBarButtonsToRemove': ['zoomIn2d', 'zoomOut2d', 'autoScale2d'],
                    'doubleClick': 'reset'
                }
            ),
        ])
    ]),
    
    dbc.Row([
        dbc.Col([
            html.Div(id='selection-info', className="mt-2"),
        ], width=6),
        dbc.Col([
            dbc.ButtonGroup([
                dbc.Button("Delete Selection", id="delete-btn", color="danger", className="me-2"),
                dbc.Button("Clear Selection", id="clear-btn", color="warning", className="me-2"),
                dbc.Button("Undo Last Delete", id="undo-btn", color="info", className="me-2"),
                dbc.Button("Export Cleaned Data", id="export-btn", color="success"),
            ], className="mt-2")
        ], width=6, className="text-end")
    ]),
    
    dcc.Download(id="download-data"),
    dcc.Store(id='data-store'),
    dcc.Store(id='selection-store'),
    dcc.Store(id='undo-store'),
    dcc.Store(id='relayout-store'),
], fluid=True)


def parse_csv_contents(contents, filename):
    """Parse uploaded CSV file, skipping any header rows before actual data"""
    import base64
    import io
    
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)
    
    try:
        # First, read the raw content to detect where data starts
        raw_content = decoded.decode('utf-8')
        lines = raw_content.split('\n')
        
        # Find the first row that looks like it contains numeric data
        data_start_row = 0
        for i, line in enumerate(lines):
            if not line.strip():  # Skip empty lines
                continue
            
            # Try to parse this line as CSV
            values = line.split(',')
            
            # Check if this line contains mostly numbers (could be data row)
            numeric_count = 0
            for val in values:
                val = val.strip()
                try:
                    float(val)
                    numeric_count += 1
                except:
                    pass
            
            # If more than half the values are numeric, assume data starts here
            if numeric_count > len(values) / 2 and len(values) > 0:
                data_start_row = i
                break
        
        # Now read the CSV starting from the detected data row
        # First, check if the row before data_start_row could be column headers
        header_row = None
        if data_start_row > 0:
            potential_header = lines[data_start_row - 1].strip()
            if potential_header:
                # Check if this looks like headers (non-numeric text)
                header_values = potential_header.split(',')
                non_numeric_count = 0
                for val in header_values:
                    val = val.strip()
                    try:
                        float(val)
                    except:
                        if val:  # Non-empty and non-numeric
                            non_numeric_count += 1
                
                # If most values are non-numeric, treat as header
                if non_numeric_count > len(header_values) / 2:
                    header_row = data_start_row - 1
        
        # Read the CSV with appropriate settings
        if header_row is not None:
            df = pd.read_csv(io.StringIO(raw_content), skiprows=range(0, header_row))
        elif data_start_row > 0:
            df = pd.read_csv(io.StringIO(raw_content), skiprows=range(0, data_start_row), header=None)
        else:
            df = pd.read_csv(io.StringIO(raw_content))
        
        # Store all numeric columns
        numeric_columns = df.select_dtypes(include=['number']).columns.tolist()
        
        if len(numeric_columns) == 0:
            # Try to convert columns to numeric
            for col in df.columns:
                try:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                    # Only keep if we got some valid numbers
                    if df[col].notna().sum() > 0:
                        numeric_columns.append(col)
                except:
                    pass
        
        if len(numeric_columns) == 0:
            return None, None, None, None
        
        # Remove rows with NaN values in all numeric columns
        df = df.dropna(subset=numeric_columns, how='all')
        
        # Reset index after dropping rows
        df = df.reset_index(drop=True)
        
        # Default column selection priority
        default_col = None
        for name in ['value', 'measurement', 'data', 'sensor']:
            if name in numeric_columns:
                default_col = name
                break
        
        if default_col is None:
            default_col = numeric_columns[0]
        
        return df, filename, numeric_columns, default_col
    except Exception as e:
        print(f"Error loading file: {e}")
        import traceback
        traceback.print_exc()
        return None, None, None, None


@app.callback(
    [Output('data-store', 'data'),
     Output('file-info', 'children'),
     Output('column-selector', 'options'),
     Output('column-selector', 'value')],
    Input('upload-data', 'contents'),
    State('upload-data', 'filename')
)
def load_data(contents, filename):
    """Load CSV data"""
    if contents is None:
        raise PreventUpdate
    
    df, fname, numeric_cols, default_col = parse_csv_contents(contents, filename)
    
    if df is None:
        return None, dbc.Alert("Error loading file! Make sure it contains numeric data.", color="danger"), [], None
    
    # Store all data columns
    data_dict = {
        'index': list(range(len(df))),
        'columns': {}
    }
    
    for col in numeric_cols:
        data_dict['columns'][col] = df[col].tolist()
    
    # Create dropdown options
    column_options = [{'label': col, 'value': col} for col in numeric_cols]
    
    info = dbc.Alert([
        html.Strong(f"Loaded: {fname}"),
        html.Br(),
        f"Data points: {len(df)} | Available columns: {', '.join(numeric_cols)}"
    ], color="success")
    
    return data_dict, info, column_options, default_col


@app.callback(
    Output('relayout-store', 'data'),
    Input('data-plot', 'relayoutData'),
    State('relayout-store', 'data')
)
def store_relayout(relayout_data, current_relayout):
    """Store the current zoom/pan state"""
    if relayout_data is None:
        raise PreventUpdate
    
    # Only store if it's an actual zoom/pan event
    if 'xaxis.range[0]' in relayout_data or 'xaxis.range' in relayout_data:
        return relayout_data
    
    # Keep current state if no zoom/pan change
    return current_relayout if current_relayout else {}


@app.callback(
    Output('data-plot', 'figure'),
    [Input('data-store', 'data'),
     Input('selection-store', 'data'),
     Input('column-selector', 'value')],
    State('relayout-store', 'data')
)
def update_plot(data_dict, selection_data, selected_column, relayout_data):
    """Update the plot with current data and selection"""
    if data_dict is None or selected_column is None:
        return go.Figure()
    
    indices = data_dict['index']
    values = data_dict['columns'][selected_column]
    
    fig = go.Figure()
    
    # Main data line
    fig.add_trace(go.Scatter(
        x=indices,
        y=values,
        mode='lines',
        name=f'{selected_column}',
        line=dict(color='blue', width=2)
    ))
    
    # Highlight selected interval if exists
    if selection_data and len(selection_data.get('points', [])) > 0:
        points = selection_data['points']
        
        if len(points) == 1:
            # Show first point selection with a red vertical line
            fig.add_vline(x=points[0], line_dash="solid", line_color="red", opacity=0.8, line_width=2)
            
        elif len(points) == 2:
            x_start = min(points[0], points[1])
            x_end = max(points[0], points[1])
            
            # Find values in the selected range
            selected_indices = [i for i in indices if x_start <= i <= x_end]
            selected_values = [values[indices.index(i)] for i in selected_indices]
            
            # Highlight selection
            fig.add_trace(go.Scatter(
                x=selected_indices,
                y=selected_values,
                mode='lines',
                name='Selected Interval',
                line=dict(color='red', width=3)
            ))
            
            # Add vertical lines at selection boundaries
            fig.add_vline(x=x_start, line_dash="dash", line_color="red", opacity=0.7)
            fig.add_vline(x=x_end, line_dash="dash", line_color="red", opacity=0.7)
    
    fig.update_layout(
        title=f"Sensor Data ({selected_column}) - Click on chart to select interval endpoints",
        xaxis_title="Index",
        yaxis_title=selected_column,
        hovermode='x',
        height=600,
        dragmode='pan',
        xaxis=dict(
            fixedrange=False,
            showspikes=True,
            spikemode='across',
            spikesnap='cursor',
            spikecolor='gray',
            spikethickness=1,
            spikedash='solid',
        ),
        yaxis=dict(
            fixedrange=True,  # Lock vertical axis
        )
    )
    
    # Apply stored zoom/pan state if available
    if relayout_data:
        if 'xaxis.range[0]' in relayout_data and 'xaxis.range[1]' in relayout_data:
            fig.update_xaxes(range=[relayout_data['xaxis.range[0]'], relayout_data['xaxis.range[1]']])
        elif 'xaxis.range' in relayout_data:
            fig.update_xaxes(range=relayout_data['xaxis.range'])
    
    return fig


@app.callback(
    [Output('selection-store', 'data'),
     Output('selection-info', 'children')],
    [Input('data-plot', 'clickData'),
     Input('clear-btn', 'n_clicks')],
    State('selection-store', 'data')
)
def handle_selection(click_data, clear_clicks, selection_data):
    """Handle point selection on the chart"""
    if selection_data is None:
        selection_data = {'points': []}
    
    triggered_id = ctx.triggered_id
    
    if triggered_id == 'clear-btn':
        return {'points': []}, html.Div("No selection", className="text-muted")
    
    if click_data is None:
        raise PreventUpdate
    
    # Get clicked x-coordinate (index)
    clicked_x = click_data['points'][0]['x']
    points = selection_data.get('points', [])
    
    # Toggle selection: collect up to 2 points
    if len(points) < 2:
        points.append(clicked_x)
    else:
        points = [clicked_x]  # Start new selection
    
    selection_data['points'] = points
    
    # Create info message
    if len(points) == 1:
        info = dbc.Alert(f"First point selected at index {points[0]}. Click another point to complete the interval.", 
                        color="info")
    elif len(points) == 2:
        start = min(points)
        end = max(points)
        info = dbc.Alert(f"Interval selected: [{start}, {end}] ({end - start + 1} points). Click 'Delete Selection' to remove.", 
                        color="warning")
    else:
        info = html.Div("No selection", className="text-muted")
    
    return selection_data, info


@app.callback(
    [Output('data-store', 'data', allow_duplicate=True),
     Output('undo-store', 'data'),
     Output('selection-store', 'data', allow_duplicate=True)],
    Input('delete-btn', 'n_clicks'),
    [State('data-store', 'data'),
     State('selection-store', 'data'),
     State('undo-store', 'data')],
    prevent_initial_call=True
)
def delete_selection(n_clicks, data_dict, selection_data, undo_data):
    """Delete the selected interval from data"""
    if n_clicks is None or data_dict is None or selection_data is None:
        raise PreventUpdate
    
    points = selection_data.get('points', [])
    if len(points) != 2:
        raise PreventUpdate
    
    # Save current state for undo
    undo_data = {
        'index': data_dict['index'].copy(),
        'columns': {col: vals.copy() for col, vals in data_dict['columns'].items()}
    }
    
    # Get selection range
    x_start = min(points)
    x_end = max(points)
    
    # Filter out data in the selected range
    indices = data_dict['index']
    
    new_indices = []
    new_columns = {col: [] for col in data_dict['columns'].keys()}
    
    for idx, i in enumerate(indices):
        if not (x_start <= i <= x_end):
            new_indices.append(i)
            for col in data_dict['columns'].keys():
                new_columns[col].append(data_dict['columns'][col][idx])
    
    # Update data
    data_dict['index'] = new_indices
    data_dict['columns'] = new_columns
    
    # Clear selection
    selection_data = {'points': []}
    
    return data_dict, undo_data, selection_data


@app.callback(
    Output('data-store', 'data', allow_duplicate=True),
    Input('undo-btn', 'n_clicks'),
    State('undo-store', 'data'),
    prevent_initial_call=True
)
def undo_delete(n_clicks, undo_data):
    """Undo the last deletion"""
    if n_clicks is None or undo_data is None:
        raise PreventUpdate
    
    return undo_data


@app.callback(
    Output("download-data", "data"),
    Input("export-btn", "n_clicks"),
    State('data-store', 'data'),
    prevent_initial_call=True
)
def export_data(n_clicks, data_dict):
    """Export cleaned data to CSV"""
    if n_clicks is None or data_dict is None:
        raise PreventUpdate
    
    # Create dataframe with all columns
    export_dict = {'index': data_dict['index']}
    for col_name, col_values in data_dict['columns'].items():
        export_dict[col_name] = col_values
    
    df = pd.DataFrame(export_dict)
    
    return dcc.send_data_frame(df.to_csv, "cleaned_sensor_data.csv", index=False)


if __name__ == '__main__':
    print("\n" + "="*60)
    print("Sensor Data Cleaning Tool")
    print("="*60)
    print("\nStarting server...")
    print("Open your browser and go to: http://127.0.0.1:8050")
    print("\nInstructions:")
    print("1. Upload your CSV file")
    print("2. Use mouse wheel to zoom in/out horizontally")
    print("3. Click and drag to pan left/right")
    print("4. Click on the chart to select the START of an interval")
    print("5. Click again to select the END of the interval")
    print("6. Click 'Delete Selection' to remove that data")
    print("7. Use 'Undo' if needed")
    print("8. Export cleaned data when finished")
    print("="*60 + "\n")
    
    app.run(debug=True)
