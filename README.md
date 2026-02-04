# Sensor Data Cleaning Tool

An interactive web-based application for cleaning sensor data by selecting and deleting intervals directly on a chart.

## Features

- **Load CSV files** - Upload your sensor data in CSV format (single or multiple columns)
- **Smart header detection** - Automatically skips metadata/header rows before actual data
- **Multi-column support** - Select which column to visualize from dropdown menu
- **Interactive visualization** - View your data as a line chart
- **Vertical cursor line** - Hover to see a vertical line for precise point selection
- **Horizontal zoom** - Use mouse wheel to zoom in/out on the time axis only
- **Zoom preservation** - Zoom level is maintained during interval selection
- **Pan navigation** - Click and drag to move left/right through your data
- **Visual selection feedback** - Red line appears immediately when you select the first point
- **Click-to-select intervals** - Click two points on the chart to define an interval
- **Delete selections** - Remove unwanted data intervals with a button click (applies to all columns)
- **Undo functionality** - Restore the last deletion if needed
- **Export cleaned data** - Download the cleaned dataset as CSV with all columns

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
   - The file can contain one or multiple numeric columns
   - The tool will automatically detect all numeric columns

4. **Select column to display:**
   - If your CSV has multiple columns, use the dropdown menu to select which one to visualize
   - The chart will update to show the selected column
   - You can switch between columns at any time

5. **Navigate the chart:**
   - **Zoom horizontally:** Scroll with your mouse wheel to zoom in/out on the x-axis
   - **Pan left/right:** Click and drag to move through your data
   - The y-axis (vertical scale) remains fixed for easier comparison
   - Double-click to reset the zoom level

6. **Select and delete intervals:**
   - Click on the chart at the START point of the interval you want to delete
   - Click again at the END point of the interval
   - The selected interval will be highlighted in red
   - Click the "Delete Selection" button to remove the data
   - **Note:** Deletion removes the interval from ALL columns, not just the displayed one
   - Use "Undo Last Delete" if you made a mistake
   - Click "Clear Selection" to start a new selection

7. **Export cleaned data:**
   - Click "Export Cleaned Data" to download the cleaned CSV file
   - The file will be named `cleaned_sensor_data.csv`
   - All columns will be included in the export

## CSV Format

Your CSV file should have at least one column with numerical data. The tool automatically detects and skips header/metadata rows. Examples:

**Simple format:**
```
measurement
23.5
24.1
23.8
```

**With column headers:**
```
temperature,humidity,pressure
23.5,65.2,1013.2
24.1,64.8,1013.5
23.8,65.5,1013.1
```

**With metadata headers (automatically skipped):**
```
# Sensor Data Export
# Device: TempSensor-3000
# Location: Lab A
temperature,humidity,pressure
23.5,65.2,1013.2
24.1,64.8,1013.5
```

The tool will:
- Automatically detect where the actual numeric data starts
- Skip any comment lines, metadata, or configuration rows at the top
- Identify column header rows if present
- Detect all numeric columns
- Present them in a dropdown menu for selection
- Allow you to visualize and clean any column
- Export all columns together (deletions apply to all columns)

## Example

A sample CSV file is included for testing:
- `example_with_headers.csv` - File with metadata header lines before data (demonstrates automatic header detection) and multiple columns (temperature, humidity, pressure)


## Tips

- **Files with headers:** The tool automatically detects and skips metadata/comment lines at the top of your CSV
- **Vertical cursor line:** Hover over the chart to see a gray vertical line for precise point selection
- **Zoom stays intact:** When you select the first point, your zoom level is preserved
- **First point feedback:** A solid red line appears immediately after selecting the first point
- **Second point completes selection:** After selecting the second point, the interval is highlighted in red
- **Multi-column files:** Switch between columns using the dropdown to examine different measurements
- **Deletions affect all columns:** When you delete an interval, it's removed from all columns simultaneously
- **Mouse wheel zooms horizontally only** - the y-axis stays fixed so you can easily compare values across different zoom levels
- Use click-and-drag to pan left and right when zoomed in
- Double-click the chart to reset zoom to full view
- The x-axis shows the index (row number) of your data
- You can use the toolbar in the top-right for additional options
- Selections are inclusive of both endpoints
- You can make multiple deletions - each one can be undone individually
- The exported file maintains all original column names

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
