# OASIS - BMI Calculator

A comprehensive Body Mass Index (BMI) calculator application with both command-line and graphical user interfaces. OASIS provides user authentication, data storage, and BMI visualization features.

## Features

- **Dual Interface**: 
  - Command-line interface (CLI) for quick calculations
  - Graphical user interface (GUI) for advanced features
- **User Authentication**: Secure user registration and login system
- **Data Storage**: Persistent storage of BMI records and user information
- **BMI Categorization**: Automatic categorization of BMI results (Underweight, Normal weight, Overweight, Obese)
- **Data Visualization**: Charts and graphs to track BMI trends over time
- **Input Validation**: Comprehensive validation for weight and height inputs

## Project Structure

```
OASIS/
├── main.py              # Entry point for the application
├── requirements.txt     # Project dependencies
├── bmi_calculator/      # Main package
│   ├── __init__.py
│   ├── auth.py          # User authentication module
│   ├── cli.py           # Command-line interface
│   ├── core.py          # Core BMI calculation logic
│   ├── gui.py           # Graphical user interface
│   └── storage.py       # Data persistence module
└── data/
    ├── bmi_records.json # Stored BMI calculation records
    └── users.json       # Registered user information
```

## Requirements

- Python 3.8 or higher
- matplotlib >= 3.8.0

## Installation

1. **Clone or download the repository**:
   ```bash
   cd OASIS
   ```

2. **Create a virtual environment (optional but recommended)**:
   ```bash
   # On Windows
   python -m venv venv
   venv\Scripts\activate

   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Running the Application

**Graphical Interface (Default)**:
```bash
python main.py gui
```
or simply:
```bash
python main.py
```

**Command-Line Interface**:
```bash
python main.py cli
```

**Help**:
```bash
python main.py --help
```

## How to Use

### GUI Mode
1. Launch the application with `python main.py gui`
2. Register a new account or log in with existing credentials
3. Enter your weight (in kg) and height (in meters)
4. View your BMI calculation, category, and historical data
5. Visualize trends with built-in charts

### CLI Mode
1. Launch with `python main.py cli`
2. Follow the prompts to authenticate
3. Input your weight and height
4. View your BMI calculation and category information
5. Results are automatically saved to your account

## BMI Categories

| Category | BMI Range | Description |
|----------|-----------|-------------|
| Underweight | < 18.5 | Below the healthy weight range |
| Normal weight | 18.5 - 24.9 | Within the healthy weight range |
| Overweight | 25.0 - 29.9 | Above the healthy weight range |
| Obese | ≥ 30.0 | Significantly above the healthy weight range |

## Data Storage

- User credentials and profile information are stored in `data/users.json`
- BMI calculation records are saved in `data/bmi_records.json`
- All data is stored locally in JSON format

## System Requirements

- **OS**: Windows, macOS, or Linux
- **Memory**: Minimal (< 100 MB)
- **Storage**: ~1 MB for dependencies and data files

## Troubleshooting

**"Module not found" error**:
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Verify you're in the correct directory

**GUI doesn't display**:
- Check that matplotlib is properly installed
- Ensure your system has a graphical display available

**Authentication issues**:
- Ensure `data/users.json` is not corrupted
- Try deleting and recreating your account

## Development Notes

- The core BMI calculation logic is implemented in `bmi_calculator/core.py`
- User validation ranges: Weight (2.0 - 500.0 kg), Height (0.5 - 3.0 m)
- The application uses frozen dataclasses for immutable configuration

## License

This project is provided as-is for personal and educational use.

## Support

For issues or questions, please review the code documentation or check the implementation in the respective modules.
