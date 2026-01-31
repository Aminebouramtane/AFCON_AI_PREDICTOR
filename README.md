# AFCON 2025 AI Predictor - Professional Web Interface

A powerful, professional web application for predicting Africa Cup of Nations 2025 match outcomes using historical data and AI-powered analytics.

## 🌟 Features

- **Interactive Dashboard**: Real-time statistics and visualizations
- **AI Match Predictor**: Predict match outcomes based on historical data
- **Team Analytics**: Comprehensive team performance statistics
- **FIFA Rankings**: Current FIFA rankings for African teams
- **Market Values**: Economic valuations of national teams
- **Historical Data**: Analysis of matches from 2000-2025
- **Beautiful UI**: Modern, responsive design with dark theme
- **Real-time Charts**: Interactive visualizations using Chart.js

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Navigate to the project directory**:
   ```bash
   cd /home/abouramt/Desktop/PAPROJECT
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Linux/Mac
   # or
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify data files** are in the `data/` directory:
   - `afcon_country_matches_2000-2025.csv`
   - `Fifa_Ranking_CAF.csv`
   - `Market_Value.csv`

### Running the Application

1. **Start the Flask server**:
   ```bash
   python app.py
   ```

2. **Open your browser** and navigate to:
   ```
   http://localhost:5000
   ```

3. **Enjoy the application!** 🎉

## 📊 Application Sections

### 1. Overview Dashboard
- Total matches, teams, and goals statistics
- Goals timeline chart showing trends over years
- Top performing teams visualization
- Recent matches display

### 2. Teams
- Comprehensive team statistics table
- Win/Draw/Loss records
- Goals for/against and goal difference
- Points and win percentage

### 3. AI Predictor
- Select home and away teams
- Get AI-powered match predictions
- View win/draw/loss probabilities
- Head-to-head historical record

### 4. Rankings
- FIFA rankings for African teams
- Market values in millions of euros
- Side-by-side comparison

## 🛠️ Technology Stack

### Backend
- **Flask**: Python web framework
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computing
- **Scikit-learn**: Machine learning capabilities

### Frontend
- **HTML5/CSS3**: Modern markup and styling
- **JavaScript**: Interactive functionality
- **Chart.js**: Beautiful, responsive charts
- **Font Awesome**: Professional icons

## 📁 Project Structure

```
PAPROJECT/
├── app.py                 # Flask application (backend)
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── data/                 # Data files
│   ├── afcon_country_matches_2000-2025.csv
│   ├── Fifa_Ranking_CAF.csv
│   └── Market_Value.csv
├── templates/            # HTML templates
│   └── index.html       # Main dashboard
└── static/              # Static files
    ├── style.css        # Styles
    └── app.js          # JavaScript logic
```

## 🔧 API Endpoints

The application provides the following REST API endpoints:

- `GET /api/stats/overview` - Overall statistics
- `GET /api/stats/top-teams` - Top performing teams
- `GET /api/stats/recent-matches` - Recent match results
- `GET /api/stats/goals-timeline` - Goals over time
- `GET /api/fifa/rankings` - FIFA rankings
- `GET /api/market/values` - Market values
- `GET /api/teams/list` - List of all teams
- `POST /api/predict/match` - Predict match outcome

## 🎨 Design Features

- **Dark Theme**: Easy on the eyes for extended use
- **Gradient Accents**: Modern color schemes
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Smooth Animations**: Polished user experience
- **Professional Layout**: Clean, organized interface

## 📈 Prediction Algorithm

The AI predictor uses:
- Historical head-to-head records
- Team performance statistics
- Win/draw/loss probability calculations
- Confidence scoring based on data availability

## 🤝 Contributing

To contribute to this project:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

This project is for educational and analytical purposes.

## 🎯 Future Enhancements

- Advanced machine learning models (Random Forest, Neural Networks)
- Player-level statistics integration
- Tournament simulation (Monte Carlo)
- Mobile app version
- Real-time match updates
- Social sharing features
- Export predictions to PDF

## 💡 Tips

- Use the predictor with teams that have historical match data for better accuracy
- Check the overview dashboard for insights before making predictions
- The app uses Flask's debug mode - for production, set `debug=False` in `app.py`

## 🐛 Troubleshooting

**Port already in use:**
```bash
# Change the port in app.py:
app.run(debug=True, port=5001)  # Use different port
```

**Data files not found:**
- Ensure all CSV files are in the `data/` directory
- Check file names match exactly

**Module not found:**
```bash
pip install -r requirements.txt  # Reinstall dependencies
```

## 📧 Support

For questions or issues, please check the existing documentation or create an issue in the repository.

---

**Built with ❤️ for African Football Analytics**

🏆 May the best team win! 🏆
