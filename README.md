# Sensor Data Cleaning Tool

An interactive web-based application for cleaning sensor data by selecting and deleting intervals directly on a chart.

## Features

- **Load CSV files** - Upload your sensor data in CSV format
- **Interactive visualization** - View your data as a line chart
- **Horizontal zoom** - Use mouse wheel to zoom in/out on the time axis only
- **Pan navigation** - Click and drag to move left/right through your data
- **Click-to-select intervals** - Click two points on the chart to define an interval
- **Delete selections** - Remove unwanted data intervals with a button click
- **Undo functionality** - Restore the last deletion if needed
- **Export cleaned data** - Download the cleaned dataset as CSV

## Installation

1. Install the required packages:
```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install pandas plotly dash dash-bootstrap-components
```

## Usage

1. **Start the application:**
```bash
python sensor_data_cleaner.py
```

2. **Open your browser** and navigate to:
```
http://127.0.0.1:8050
```

3. **Upload your CSV file:**
   - Click the upload area or drag and drop your CSV file
   - The file should contain a column with your sensor measurements
   - The tool will automatically detect the data column

4. **Navigate the chart:**
   - **Zoom horizontally:** Scroll with your mouse wheel to zoom in/out on the x-axis
   - **Pan left/right:** Click and drag to move through your data
   - The y-axis (vertical scale) remains fixed for easier comparison
   - Double-click to reset the zoom level

5. **Select and delete intervals:**
   - Click on the chart at the START point of the interval you want to delete
   - Click again at the END point of the interval
   - The selected interval will be highlighted in red
   - Click the "Delete Selection" button to remove the data
   - Use "Undo Last Delete" if you made a mistake
   - Click "Clear Selection" to start a new selection

6. **Export cleaned data:**
   - Click "Export Cleaned Data" to download the cleaned CSV file
   - The file will be named `cleaned_sensor_data.csv`

## CSV Format

Your CSV file should have at least one column with numerical data. Examples:

**Single column:**
```
measurement
23.5
24.1
23.8
```

**Multiple columns:**
```
timestamp,value,temperature
2024-01-01,23.5,20.1
2024-01-02,24.1,20.3
```

The tool will automatically use:
- The first column if there's only one column
- A column named 'value', 'measurement', 'data', or 'sensor' if available
- Otherwise, the first column

## Example

A sample CSV file (`example_sensor_data.csv`) is included for testing. It contains simulated sensor data with some outlier intervals that you can practice removing.

## Tips

- **Mouse wheel zooms horizontally only** - the y-axis stays fixed so you can easily compare values across different zoom levels
- Use click-and-drag to pan left and right when zoomed in
- Double-click the chart to reset zoom to full view
- The x-axis shows the index (row number) of your data
- You can use the toolbar in the top-right for additional options
- Selections are inclusive of both endpoints
- You can make multiple deletions - each one can be undone individually
- The exported file maintains the original column name(s)

## Troubleshooting

**Port already in use:**
If port 8050 is already in use, you can change it by modifying the last line in `sensor_data_cleaner.py`:
```python
app.run_server(debug=True, port=8051)  # Use a different port
```

**CSV not loading:**
Make sure your CSV file:
- Has at least one column with numerical data
- Uses standard CSV format (comma-separated)
- Doesn't have special characters that might cause encoding issues
