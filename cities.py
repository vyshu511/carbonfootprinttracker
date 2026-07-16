from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

USERNAME = "helllo123"  # your GeoNames username

# Average CO2 emissions per person per day in kg (global average)
CO2_PER_PERSON_KG = 15  # kg CO2 per person per day

def get_emission_level(yearly_co2):
    """Categorize CO2 emission level based on total yearly emissions"""
    # Emission thresholds in tons per year
    if yearly_co2 < 1000000:    # Below 1 million tons/year
        return "low", "#4CAF50", "🌿 Low Impact"
    elif yearly_co2 < 5000000:  # 1-5 million tons/year
        return "medium", "#FF9800", "⚠️ Medium Impact"
    else:                       # Above 5 million tons/year
        return "high", "#F44336", "🔴 High Impact"

def get_emission_sources(population, yearly_co2):
    """Calculate estimated CO2 emissions by source"""
    # Global average distribution of CO2 emissions by sector
    sources = {
        "electricity": yearly_co2 * 0.35,      # 35% from electricity generation
        "transportation": yearly_co2 * 0.25,   # 25% from transportation
        "industry": yearly_co2 * 0.20,         # 20% from industrial processes
        "residential": yearly_co2 * 0.10,      # 10% from residential buildings
        "waste": yearly_co2 * 0.05,            # 5% from waste management
        "other": yearly_co2 * 0.05             # 5% from other sources
    }
    return sources

def get_city_recommendations(emission_level, yearly_co2, population):
    """Get recommendations based on emission level"""
    per_capita = (yearly_co2 * 1000) / population if population > 0 else 0
    
    key_impacts = []
    solutions = []
    reduction_goals = []
    
    if emission_level == "high":
        key_impacts = [
            "Significant contributor to climate change",
            "High air pollution affecting public health",
            "Substantial carbon footprint per person",
            "Major strain on local ecosystems"
        ]
        solutions = [
            "Transition to renewable energy sources immediately",
            "Implement congestion pricing and improve public transit",
            "Enforce strict industrial emission standards",
            "Launch city-wide tree planting initiative"
        ]
        reduction_goals = [
            "40% reduction in 3 years",
            "Switch 50% of energy to renewables",
            "Reduce vehicle emissions by 60%",
            "Achieve carbon neutrality in 10 years"
        ]
    elif emission_level == "medium":
        key_impacts = [
            "Moderate climate change contribution",
            "Noticeable air quality issues",
            "Average carbon footprint levels",
            "Some ecosystem pressure"
        ]
        solutions = [
            "Increase renewable energy adoption",
            "Expand electric vehicle infrastructure",
            "Promote energy-efficient buildings",
            "Enhance waste management systems"
        ]
        reduction_goals = [
            "25% reduction in 4 years",
            "30% renewable energy target",
            "20% increase in public transport use",
            "Carbon neutral by 2035"
        ]
    else:  # low
        key_impacts = [
            "Minimal climate impact",
            "Good air quality standards",
            "Sustainable carbon footprint",
            "Healthy local ecosystems"
        ]
        solutions = [
            "Maintain sustainable practices",
            "Continue renewable energy expansion",
            "Promote green urban planning",
            "Support local environmental initiatives"
        ]
        reduction_goals = [
            "Maintain low emission levels",
            "Achieve 100% renewable energy",
            "Become carbon positive community",
            "Set example for other cities"
        ]
    
    return key_impacts, solutions, reduction_goals

def get_common_causes_analysis(cities_data):
    """Analyze common causes of emissions across cities"""
    if not cities_data:
        return ""
    
    # Count emission levels
    levels = [city['emissionLevel'] for city in cities_data]
    high_count = levels.count('high')
    medium_count = levels.count('medium')
    
    analysis = []
    
    if high_count >= len(cities_data) * 0.5:  # More than 50% are high
        analysis.append("🏭 **Industrial Dominance**: Most cities show high industrial activity and energy consumption")
        analysis.append("🚗 **Transportation Issues**: Heavy reliance on private vehicles and fossil fuels")
        analysis.append("⚡ **Energy Intensive**: High electricity demand from residential and commercial sectors")
    elif medium_count >= len(cities_data) * 0.5:  # More than 50% are medium
        analysis.append("⚖️ **Balanced Development**: Cities show moderate industrial and residential emissions")
        analysis.append("🚌 **Mixed Transportation**: Combination of public and private transport systems")
        analysis.append("🏠 **Urban Lifestyle**: Standard urban energy consumption patterns")
    else:  # Mostly low emissions
        analysis.append("🌿 **Sustainable Practices**: Cities demonstrate efficient energy use")
        analysis.append("🚲 **Eco-friendly Transport**: Good public transportation and low vehicle dependency")
        analysis.append("💡 **Clean Energy**: Higher adoption of renewable energy sources")
    
    return analysis

@app.route('/')
def home():
    # Directly return HTML without templates
    return """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>City Population & CO2 Calculator</title>
  <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.0.0"></script>
  <style>
    * {
      margin: 0;
      padding: 0;
      box-sizing: border-box;
      font-family: "Poppins", sans-serif;
    }

    body {
      min-height: 100vh;
      background: linear-gradient(135deg, #0c4b33, #2d936c, #51b788);
      color: #333;
      padding: 20px;
    }

    .container {
      max-width: 1400px;
      margin: 0 auto;
      background: rgba(255, 255, 255, 0.98);
      border-radius: 25px;
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.25);
      padding: 40px;
      backdrop-filter: blur(10px);
      animation: fadeIn 0.8s ease;
    }

    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(30px); }
      to { opacity: 1; transform: translateY(0); }
    }

    h1 {
      color: #0c4b33;
      margin-bottom: 15px;
      text-align: center;
      font-weight: 800;
      font-size: 3rem;
    }

    .subtitle {
      text-align: center;
      color: #2d936c;
      margin-bottom: 40px;
      font-weight: 600;
      font-size: 1.3rem;
    }

    .input-section {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 20px;
      margin-bottom: 30px;
    }

    .city-input-group {
      display: flex;
      flex-direction: column;
    }

    input {
      width: 100%;
      padding: 18px;
      border: 3px solid #a8dadc;
      border-radius: 15px;
      font-size: 18px;
      outline: none;
      transition: all 0.3s ease;
      background: #f8fdfa;
      font-weight: 500;
    }

    input:focus {
      border-color: #2d936c;
      background: white;
      box-shadow: 0 0 0 4px rgba(45, 147, 108, 0.15);
    }

    .buttons {
      display: flex;
      gap: 15px;
      justify-content: center;
      margin: 35px 0;
      flex-wrap: wrap;
    }

    button {
      background: linear-gradient(135deg, #2d936c, #0c4b33);
      color: white;
      border: none;
      padding: 18px 30px;
      font-size: 18px;
      border-radius: 15px;
      cursor: pointer;
      transition: all 0.3s ease;
      font-weight: 700;
      box-shadow: 0 6px 20px rgba(12, 75, 51, 0.4);
      min-width: 200px;
    }

    button:hover {
      transform: translateY(-4px);
      box-shadow: 0 10px 25px rgba(12, 75, 51, 0.5);
    }

    button.secondary {
      background: linear-gradient(135deg, #51b788, #2d936c);
    }

    .results-container {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
      gap: 25px;
      margin-top: 40px;
    }

    .city-card {
      background: linear-gradient(135deg, #f8fdfa, #e8f5f0);
      border-radius: 20px;
      padding: 25px;
      box-shadow: 0 8px 25px rgba(0, 0, 0, 0.12);
      position: relative;
    }

    .city-card h3 {
      color: #0c4b33;
      margin-bottom: 20px;
      font-size: 1.5rem;
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .city-info {
      margin-bottom: 20px;
    }

    .city-info p {
      margin: 12px 0;
      display: flex;
      justify-content: space-between;
      font-size: 16px;
    }

    .co2-section {
      background: rgba(12, 75, 51, 0.08);
      padding: 20px;
      border-radius: 15px;
      margin-top: 20px;
    }

    .co2-section h4 {
      color: #0c4b33;
      margin-bottom: 15px;
      font-size: 1.3rem;
    }

    .co2-item {
      display: flex;
      justify-content: space-between;
      margin: 12px 0;
      padding: 8px 0;
      border-bottom: 2px solid rgba(12, 75, 51, 0.1);
    }

    .co2-value {
      font-weight: 700;
      color: #0c4b33;
    }

    .emission-badge {
      position: absolute;
      top: 20px;
      right: 20px;
      padding: 8px 16px;
      border-radius: 25px;
      font-size: 14px;
      font-weight: 700;
      color: white;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }

    .emission-low {
      background: linear-gradient(135deg, #4CAF50, #45a049);
    }

    .emission-medium {
      background: linear-gradient(135deg, #FF9800, #f57c00);
    }

    .emission-high {
      background: linear-gradient(135deg, #F44336, #d32f2f);
    }

    .emission-sources {
      margin-top: 15px;
    }

    .source-item {
      display: flex;
      justify-content: space-between;
      margin: 8px 0;
      padding: 6px 0;
      font-size: 14px;
    }

    .source-name {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    /* Recommendations Sections */
    .recommendation-section {
      margin-top: 20px;
      padding: 15px;
      border-radius: 12px;
      border-left: 4px solid;
    }

    .key-impacts {
      background: rgba(244, 67, 54, 0.1);
      border-left-color: #F44336;
    }

    .solutions {
      background: rgba(76, 175, 80, 0.1);
      border-left-color: #4CAF50;
    }

    .goals {
      background: rgba(255, 152, 0, 0.1);
      border-left-color: #FF9800;
    }

    .recommendation-section h5 {
      margin-bottom: 10px;
      font-size: 1.1rem;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .recommendation-list {
      list-style: none;
      padding-left: 0;
    }

    .recommendation-list li {
      padding: 6px 0;
      border-bottom: 1px solid rgba(0, 0, 0, 0.1);
      font-size: 14px;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .recommendation-list li:before {
      content: "•";
      color: #2d936c;
      font-weight: bold;
    }

    .error {
      color: #e63946;
      font-weight: 600;
      margin-top: 15px;
      text-align: center;
      padding: 15px;
      background: rgba(230, 57, 70, 0.1);
      border-radius: 12px;
    }

    .comparison-summary {
      background: linear-gradient(135deg, #0c4b33, #2d936c);
      color: white;
      padding: 35px;
      border-radius: 20px;
      margin-top: 40px;
    }

    .summary-stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 20px;
      margin-top: 20px;
    }

    .stat-item {
      background: rgba(255, 255, 255, 0.15);
      padding: 20px;
      border-radius: 15px;
    }

    .stat-value {
      font-size: 2rem;
      font-weight: 800;
      margin: 10px 0;
    }

    .emission-stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 15px;
      margin: 25px 0;
    }

    .emission-stat {
      padding: 20px;
      border-radius: 15px;
      text-align: center;
      color: white;
      font-weight: 600;
    }

    .stat-low { background: linear-gradient(135deg, #4CAF50, #45a049); }
    .stat-medium { background: linear-gradient(135deg, #FF9800, #f57c00); }
    .stat-high { background: linear-gradient(135deg, #F44336, #d32f2f); }

    .stat-count {
      font-size: 2.5rem;
      font-weight: 800;
      margin: 10px 0;
    }

    .common-causes {
      background: rgba(255, 255, 255, 0.1);
      padding: 25px;
      border-radius: 15px;
      margin-top: 25px;
    }

    .common-causes h4 {
      margin-bottom: 15px;
      font-size: 1.4rem;
    }

    .cause-list {
      list-style: none;
    }

    .cause-list li {
      padding: 10px 0;
      border-bottom: 1px solid rgba(255, 255, 255, 0.2);
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .chart-section {
      background: white;
      border-radius: 20px;
      padding: 40px;
      margin: 40px 0;
      box-shadow: 0 12px 35px rgba(0, 0, 0, 0.15);
    }

    .chart-wrapper {
      height: 500px;
      background: #f8fdfa;
      border-radius: 15px;
      padding: 20px;
      margin: 20px 0;
    }

    .loading {
      text-align: center;
      color: #2d936c;
      margin: 30px 0;
      font-size: 1.3rem;
    }

    .comparison-tabs {
      display: flex;
      gap: 10px;
      margin-bottom: 20px;
      flex-wrap: wrap;
    }

    .comparison-tab {
      background: #e8f5f0;
      border: none;
      padding: 15px 25px;
      border-radius: 10px;
      cursor: pointer;
      font-weight: 600;
      color: #0c4b33;
      transition: all 0.3s ease;
      font-size: 16px;
    }

    .comparison-tab.active {
      background: #2d936c;
      color: white;
    }

    .comparison-tab:hover {
      background: #51b788;
      color: white;
    }

    .visualization-tabs {
      display: flex;
      gap: 8px;
      margin-bottom: 20px;
      flex-wrap: wrap;
    }

    .visualization-tab {
      background: #f0f0f0;
      border: none;
      padding: 10px 20px;
      border-radius: 8px;
      cursor: pointer;
      font-weight: 500;
      color: #555;
      transition: all 0.3s ease;
      font-size: 14px;
    }

    .visualization-tab.active {
      background: #0c4b33;
      color: white;
    }

    .visualization-tab:hover {
      background: #2d936c;
      color: white;
    }

    .comparison-description {
      background: rgba(12, 75, 51, 0.05);
      padding: 15px;
      border-radius: 10px;
      margin-bottom: 20px;
      border-left: 4px solid #2d936c;
    }

    @media (max-width: 768px) {
      .container {
        padding: 20px;
      }
      h1 {
        font-size: 2rem;
      }
      .buttons {
        flex-direction: column;
      }
      button {
        width: 100%;
      }
      .results-container {
        grid-template-columns: 1fr;
      }
      .chart-wrapper {
        height: 400px;
      }
      .comparison-tabs {
        flex-direction: column;
      }
    }
  </style>
</head>
<body>
  <div class="container">
    <h1>🌍 City Population & CO2 Calculator</h1>
    <p class="subtitle">Compare population and CO2 emissions with detailed analysis</p>

    <div class="input-section" id="inputContainer">
      <!-- Input fields will be generated here -->
    </div>

    <div class="buttons">
      <button onclick="addCityInput()">➕ Add Another City</button>
      <button onclick="getAllPopulations()" class="secondary">🌱 Calculate CO2 Emissions</button>
      <button onclick="clearAllCities()">🗑️ Clear All</button>
    </div>

    <div class="error" id="errorMsg"></div>
    <div class="loading" id="loadingMsg" style="display: none;">Loading data...</div>

    <div class="results-container" id="resultsContainer">
      <!-- Results will be displayed here -->
    </div>

    <div class="comparison-summary" id="comparisonSummary" style="display: none;">
      <!-- Comparison summary will be displayed here -->
    </div>

    <div class="chart-section" id="chartSection" style="display: none;">
      <h3>📊 Multi-Dimensional Emissions Analysis</h3>
      
      <!-- Comparison Type Tabs -->
      <div class="comparison-tabs">
        <button class="comparison-tab active" onclick="showComparison('city-emissions')">🏙️ City Emissions Comparison</button>
        <button class="comparison-tab" onclick="showComparison('emission-sources')">📊 Emission Sources Analysis</button>
        <button class="comparison-tab" onclick="showComparison('population-relationship')">📈 Population Relationship</button>
      </div>

      <!-- Comparison 1: City Emissions -->
      <div id="city-emissions" class="comparison-content">
        <div class="comparison-description">
          <h4>🏙️ City Emissions Comparison</h4>
          <p>Compare total CO2 emissions across different cities with various visualization types</p>
        </div>
        
        <div class="visualization-tabs">
          <button class="visualization-tab active" onclick="showCityEmissionsViz('pie')">Pie Chart</button>
          <button class="visualization-tab" onclick="showCityEmissionsViz('bar')">Bar Chart</button>
          <button class="visualization-tab" onclick="showCityEmissionsViz('polar')">Polar Area</button>
          <button class="visualization-tab" onclick="showCityEmissionsViz('doughnut')">Doughnut Chart</button>
          <button class="visualization-tab" onclick="showCityEmissionsViz('radar')">Radar Chart</button>
        </div>
        
        <div class="chart-wrapper">
          <canvas id="cityEmissionsChart"></canvas>
        </div>
      </div>

      <!-- Comparison 2: Emission Sources -->
      <div id="emission-sources" class="comparison-content" style="display: none;">
        <div class="comparison-description">
          <h4>📊 Emission Sources Analysis</h4>
          <p>Analyze different emission sources across cities with multiple visualization options</p>
        </div>
        
        <div class="visualization-tabs">
          <button class="visualization-tab active" onclick="showEmissionSourcesViz('stacked')">Stacked Bar</button>
          <button class="visualization-tab" onclick="showEmissionSourcesViz('grouped')">Grouped Bar</button>
          <button class="visualization-tab" onclick="showEmissionSourcesViz('percentage')">Percentage Doughnut</button>
          <button class="visualization-tab" onclick="showEmissionSourcesViz('radar-sources')">Radar Profile</button>
          <button class="visualization-tab" onclick="showEmissionSourcesViz('heatmap')">Heat Map</button>
        </div>
        
        <div class="chart-wrapper">
          <canvas id="emissionSourcesChart"></canvas>
        </div>
      </div>

      <!-- Comparison 3: Population Relationship -->
      <div id="population-relationship" class="comparison-content" style="display: none;">
        <div class="comparison-description">
          <h4>📈 Population Relationship</h4>
          <p>Explore relationships between population size and emissions with different chart types</p>
        </div>
        
        <div class="visualization-tabs">
          <button class="visualization-tab active" onclick="showPopulationViz('scatter')">Scatter Plot</button>
          <button class="visualization-tab" onclick="showPopulationViz('line')">Line Chart</button>
          <button class="visualization-tab" onclick="showPopulationViz('bubble')">Bubble Chart</button>
          <button class="visualization-tab" onclick="showPopulationViz('area')">Area Chart</button>
          <button class="visualization-tab" onclick="showPopulationViz('regression')">Regression Line</button>
        </div>
        
        <div class="chart-wrapper">
          <canvas id="populationChart"></canvas>
        </div>
      </div>
    </div>

    <footer style="text-align: center; margin-top: 50px; color: #666;">
      Made with ❤️ using Flask + GeoNames API | CO2 calculations based on global averages<br>
      <small>Emission levels based on total yearly CO2: Low (&lt;1M tons), Medium (1-5M tons), High (&gt;5M tons)</small>
    </footer>
  </div>

  <script>
    let cityCount = 1;
    const maxCities = 4;
    let currentCityData = [];
    let currentComparison = 'city-emissions';
    let currentCityViz = 'pie';
    let currentSourcesViz = 'stacked';
    let currentPopulationViz = 'scatter';

    // Charts
    let cityEmissionsChart = null;
    let emissionSourcesChart = null;
    let populationChart = null;

    // Initialize with one city input
    document.addEventListener('DOMContentLoaded', function() {
      addCityInput();
    });

    function addCityInput() {
      if (cityCount >= maxCities) {
        document.getElementById('errorMsg').textContent = `Maximum ${maxCities} cities allowed`;
        return;
      }
      
      const inputContainer = document.getElementById('inputContainer');
      const inputGroup = document.createElement('div');
      inputGroup.className = 'city-input-group';
      inputGroup.innerHTML = `
        <input type="text" id="cityInput${cityCount}" placeholder="Enter city name ${cityCount + 1}..." />
      `;
      inputContainer.appendChild(inputGroup);
      cityCount++;
      
      document.getElementById('errorMsg').textContent = '';
    }

    function clearAllCities() {
      const inputContainer = document.getElementById('inputContainer');
      inputContainer.innerHTML = '';
      cityCount = 0;
      addCityInput();
      
      document.getElementById('resultsContainer').innerHTML = '';
      document.getElementById('comparisonSummary').style.display = 'none';
      document.getElementById('chartSection').style.display = 'none';
      document.getElementById('errorMsg').textContent = '';
      
      // Destroy all charts
      destroyCharts();
    }

    function destroyCharts() {
      if (cityEmissionsChart) {
        cityEmissionsChart.destroy();
        cityEmissionsChart = null;
      }
      if (emissionSourcesChart) {
        emissionSourcesChart.destroy();
        emissionSourcesChart = null;
      }
      if (populationChart) {
        populationChart.destroy();
        populationChart = null;
      }
    }

    async function getAllPopulations() {
      const errorMsg = document.getElementById('errorMsg');
      const loadingMsg = document.getElementById('loadingMsg');
      const resultsContainer = document.getElementById('resultsContainer');
      const comparisonSummary = document.getElementById('comparisonSummary');
      const chartSection = document.getElementById('chartSection');
      
      errorMsg.textContent = '';
      resultsContainer.innerHTML = '';
      comparisonSummary.style.display = 'none';
      chartSection.style.display = 'none';
      loadingMsg.style.display = 'block';

      const cities = [];
      for (let i = 0; i < cityCount; i++) {
        const cityInput = document.getElementById(`cityInput${i}`);
        if (cityInput && cityInput.value.trim()) {
          cities.push(cityInput.value.trim());
        }
      }

      if (cities.length === 0) {
        errorMsg.textContent = "⚠️ Please enter at least one city name.";
        loadingMsg.style.display = 'none';
        return;
      }

      try {
        const responses = await Promise.all(
          cities.map(city => 
            fetch("/api/get-population", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ city }),
            })
          )
        );

        const data = await Promise.all(responses.map(r => r.json()));
        loadingMsg.style.display = 'none';
        displayResults(data, cities);
        
      } catch (error) {
        loadingMsg.style.display = 'none';
        errorMsg.textContent = "⚠️ Error connecting to server.";
      }
    }

    function getEmissionLevel(yearlyCO2) {
      if (yearlyCO2 < 1000000) {
        return { level: "low", color: "#4CAF50", description: "🌿 Low Impact" };
      } else if (yearlyCO2 < 5000000) {
        return { level: "medium", color: "#FF9800", description: "⚠️ Medium Impact" };
      } else {
        return { level: "high", color: "#F44336", description: "🔴 High Impact" };
      }
    }

    function getEmissionSources(yearlyCO2) {
      return {
        "electricity": yearlyCO2 * 0.35,
        "transportation": yearlyCO2 * 0.25,
        "industry": yearlyCO2 * 0.20,
        "residential": yearlyCO2 * 0.10,
        "waste": yearlyCO2 * 0.05,
        "other": yearlyCO2 * 0.05
      };
    }

    function getCityRecommendations(emissionLevel, yearlyCO2, population) {
      const keyImpacts = [];
      const solutions = [];
      const reductionGoals = [];
      
      if (emissionLevel === "high") {
        keyImpacts.push("Significant contributor to climate change");
        keyImpacts.push("High air pollution affecting public health");
        keyImpacts.push("Substantial carbon footprint per person");
        keyImpacts.push("Major strain on local ecosystems");
        
        solutions.push("Transition to renewable energy sources immediately");
        solutions.push("Implement congestion pricing and improve public transit");
        solutions.push("Enforce strict industrial emission standards");
        solutions.push("Launch city-wide tree planting initiative");
        
        reductionGoals.push("40% reduction in 3 years");
        reductionGoals.push("Switch 50% of energy to renewables");
        reductionGoals.push("Reduce vehicle emissions by 60%");
        reductionGoals.push("Achieve carbon neutrality in 10 years");
      } else if (emissionLevel === "medium") {
        keyImpacts.push("Moderate climate change contribution");
        keyImpacts.push("Noticeable air quality issues");
        keyImpacts.push("Average carbon footprint levels");
        keyImpacts.push("Some ecosystem pressure");
        
        solutions.push("Increase renewable energy adoption");
        solutions.push("Expand electric vehicle infrastructure");
        solutions.push("Promote energy-efficient buildings");
        solutions.push("Enhance waste management systems");
        
        reductionGoals.push("25% reduction in 4 years");
        reductionGoals.push("30% renewable energy target");
        reductionGoals.push("20% increase in public transport use");
        reductionGoals.push("Carbon neutral by 2035");
      } else {
        keyImpacts.push("Minimal climate impact");
        keyImpacts.push("Good air quality standards");
        keyImpacts.push("Sustainable carbon footprint");
        keyImpacts.push("Healthy local ecosystems");
        
        solutions.push("Maintain sustainable practices");
        solutions.push("Continue renewable energy expansion");
        solutions.push("Promote green urban planning");
        solutions.push("Support local environmental initiatives");
        
        reductionGoals.push("Maintain low emission levels");
        reductionGoals.push("Achieve 100% renewable energy");
        reductionGoals.push("Become carbon positive community");
        reductionGoals.push("Set example for other cities");
      }
      
      return { keyImpacts, solutions, reductionGoals };
    }

    function getSourceIcon(source) {
      const icons = {
        "electricity": "⚡",
        "transportation": "🚗",
        "industry": "🏭",
        "residential": "🏠",
        "waste": "🗑️",
        "other": "📊"
      };
      return icons[source] || "●";
    }

    function getCommonCausesAnalysis(citiesData) {
      if (!citiesData.length) return [];
      
      const levels = citiesData.map(city => city.emissionLevel);
      const highCount = levels.filter(level => level === 'high').length;
      const mediumCount = levels.filter(level => level === 'medium').length;
      
      const analysis = [];
      
      if (highCount >= citiesData.length * 0.5) {
        analysis.push("🏭 Industrial Dominance: Most cities show high industrial activity and energy consumption");
        analysis.push("🚗 Transportation Issues: Heavy reliance on private vehicles and fossil fuels");
        analysis.push("⚡ Energy Intensive: High electricity demand from residential and commercial sectors");
      } else if (mediumCount >= citiesData.length * 0.5) {
        analysis.push("⚖️ Balanced Development: Cities show moderate industrial and residential emissions");
        analysis.push("🚌 Mixed Transportation: Combination of public and private transport systems");
        analysis.push("🏠 Urban Lifestyle: Standard urban energy consumption patterns");
      } else {
        analysis.push("🌿 Sustainable Practices: Cities demonstrate efficient energy use");
        analysis.push("🚲 Eco-friendly Transport: Good public transportation and low vehicle dependency");
        analysis.push("💡 Clean Energy: Higher adoption of renewable energy sources");
      }
      
      return analysis;
    }

    function displayResults(data, originalCities) {
      const resultsContainer = document.getElementById('resultsContainer');
      const comparisonSummary = document.getElementById('comparisonSummary');
      const chartSection = document.getElementById('chartSection');
      
      resultsContainer.innerHTML = '';
      currentCityData = [];
      
      let totalPopulation = 0;
      let totalDailyCO2 = 0;
      let validCities = 0;
      let lowCount = 0, mediumCount = 0, highCount = 0;

      data.forEach((cityData, index) => {
        if (cityData.success && cityData.population && cityData.population !== 'Not available') {
          validCities++;
          const population = parseInt(cityData.population);
          totalPopulation += population;
          
          // Calculate CO2 emissions
          const dailyCO2 = population * 0.015;
          totalDailyCO2 += dailyCO2;
          
          const weeklyCO2 = dailyCO2 * 7;
          const monthlyCO2 = dailyCO2 * 30;
          const yearlyCO2 = dailyCO2 * 365;
          
          // Get emission level, sources, and recommendations
          const emissionInfo = getEmissionLevel(yearlyCO2);
          const emissionSources = getEmissionSources(yearlyCO2);
          const recommendations = getCityRecommendations(emissionInfo.level, yearlyCO2, population);
          
          // Update counters
          if (emissionInfo.level === "low") lowCount++;
          else if (emissionInfo.level === "medium") mediumCount++;
          else if (emissionInfo.level === "high") highCount++;
          
          const cityCard = document.createElement('div');
          cityCard.className = 'city-card';
          
          let sourcesHTML = '';
          for (const [source, amount] of Object.entries(emissionSources)) {
            sourcesHTML += `
              <div class="source-item">
                <div class="source-name">
                  ${getSourceIcon(source)} ${source.charAt(0).toUpperCase() + source.slice(1)}
                </div>
                <div>${amount.toFixed(0).toLocaleString()} tons</div>
              </div>
            `;
          }
          
          // Build recommendations HTML
          const recommendationsHTML = `
            <div class="recommendation-section key-impacts">
              <h5>🔴 Key Impacts</h5>
              <ul class="recommendation-list">
                ${recommendations.keyImpacts.map(impact => `<li>${impact}</li>`).join('')}
              </ul>
            </div>
            
            <div class="recommendation-section solutions">
              <h5>🟢 Solutions</h5>
              <ul class="recommendation-list">
                ${recommendations.solutions.map(solution => `<li>${solution}</li>`).join('')}
              </ul>
            </div>
            
            <div class="recommendation-section goals">
              <h5>🎯 Reduction Goals</h5>
              <ul class="recommendation-list">
                ${recommendations.reductionGoals.map(goal => `<li>${goal}</li>`).join('')}
              </ul>
            </div>
          `;
          
          cityCard.innerHTML = `
            <div class="emission-badge emission-${emissionInfo.level}">
              ${emissionInfo.level.toUpperCase()}
            </div>
            <h3>🏙️ ${cityData.city}</h3>
            <div class="city-info">
              <p><strong>Population:</strong> ${population.toLocaleString()}</p>
              <p><strong>Emission Level:</strong> <span style="color: ${emissionInfo.color}; font-weight: 700;">${emissionInfo.description}</span></p>
              <p><strong>Latitude:</strong> ${cityData.latitude}</p>
              <p><strong>Longitude:</strong> ${cityData.longitude}</p>
            </div>
            <div class="co2-section">
              <h4>🌿 CO2 Emissions (tons)</h4>
              <div class="co2-item"><span>Daily:</span> <span class="co2-value">${dailyCO2.toFixed(0).toLocaleString()}</span></div>
              <div class="co2-item"><span>Weekly:</span> <span class="co2-value">${weeklyCO2.toFixed(0).toLocaleString()}</span></div>
              <div class="co2-item"><span>Monthly:</span> <span class="co2-value">${monthlyCO2.toFixed(0).toLocaleString()}</span></div>
              <div class="co2-item"><span>Yearly:</span> <span class="co2-value">${yearlyCO2.toFixed(0).toLocaleString()}</span></div>
              
              <div class="emission-sources">
                <h5>📊 Emission Sources (Yearly):</h5>
                ${sourcesHTML}
              </div>
            </div>
            
            ${recommendationsHTML}
          `;
          
          currentCityData.push({
            city: cityData.city,
            population: population,
            yearlyCO2: yearlyCO2,
            dailyCO2: dailyCO2,
            emissionLevel: emissionInfo.level,
            emissionColor: emissionInfo.color,
            emissionSources: emissionSources,
            perCapita: (yearlyCO2 * 1000) / population
          });
          
          resultsContainer.appendChild(cityCard);
        } else {
          const errorCard = document.createElement('div');
          errorCard.className = 'city-card';
          errorCard.innerHTML = `
            <h3>❌ ${originalCities[index]}</h3>
            <div class="error">No population data found for this city</div>
          `;
          resultsContainer.appendChild(errorCard);
        }
      });

      if (validCities > 0) {
        const commonCauses = getCommonCausesAnalysis(currentCityData);
        let causesHTML = '';
        if (commonCauses.length > 0) {
          causesHTML = `
            <div class="common-causes">
              <h4>🔍 Common Emission Causes Analysis</h4>
              <ul class="cause-list">
                ${commonCauses.map(cause => `<li>${cause}</li>`).join('')}
              </ul>
            </div>
          `;
        }

        comparisonSummary.innerHTML = `
          <h3>📊 Comparison Summary</h3>
          <p>Based on ${validCities} cities with available data</p>
          
          <div class="emission-stats">
            <div class="emission-stat stat-low">
              <div>🌿 Low</div>
              <div class="stat-count">${lowCount}</div>
              <div>Cities</div>
            </div>
            <div class="emission-stat stat-medium">
              <div>⚠️ Medium</div>
              <div class="stat-count">${mediumCount}</div>
              <div>Cities</div>
            </div>
            <div class="emission-stat stat-high">
              <div>🔴 High</div>
              <div class="stat-count">${highCount}</div>
              <div>Cities</div>
            </div>
          </div>
          
          <div class="summary-stats">
            <div class="stat-item">
              <div>Total Population</div>
              <div class="stat-value">${totalPopulation.toLocaleString()}</div>
            </div>
            <div class="stat-item">
              <div>Daily CO2 Emissions</div>
              <div class="stat-value">${totalDailyCO2.toFixed(0).toLocaleString()} tons</div>
            </div>
            <div class="stat-item">
              <div>Yearly CO2 Emissions</div>
              <div class="stat-value">${(totalDailyCO2 * 365).toFixed(0).toLocaleString()} tons</div>
            </div>
          </div>
          
          ${causesHTML}
          
          <div style="margin-top: 20px; font-size: 0.9rem; opacity: 0.9;">
            <strong>Emission Level Criteria (Yearly Total):</strong><br>
            • Low: &lt; 1,000,000 tons CO₂/year<br>
            • Medium: 1,000,000 - 5,000,000 tons CO₂/year<br>
            • High: &gt; 5,000,000 tons CO₂/year
          </div>
        `;
        comparisonSummary.style.display = 'block';
        
        // Initialize charts
        createCityEmissionsChart('pie');
        chartSection.style.display = 'block';
      }
    }

    // Comparison Navigation
    function showComparison(comparisonId) {
      currentComparison = comparisonId;
      
      // Update comparison tabs
      document.querySelectorAll('.comparison-tab').forEach(tab => {
        tab.classList.remove('active');
      });
      event.target.classList.add('active');
      
      // Hide all comparison content
      document.querySelectorAll('.comparison-content').forEach(content => {
        content.style.display = 'none';
      });
      
      // Show selected comparison
      document.getElementById(comparisonId).style.display = 'block';
      
      // Initialize the chart for the selected comparison
      if (comparisonId === 'city-emissions') {
        createCityEmissionsChart(currentCityViz);
      } else if (comparisonId === 'emission-sources') {
        createEmissionSourcesChart(currentSourcesViz);
      } else if (comparisonId === 'population-relationship') {
        createPopulationChart(currentPopulationViz);
      }
    }

    // City Emissions Visualizations
    function showCityEmissionsViz(vizType) {
      currentCityViz = vizType;
      
      // Update visualization tabs
      updateVizTabs('city-emissions', vizType);
      
      // Create the chart
      createCityEmissionsChart(vizType);
    }

    function createCityEmissionsChart(vizType) {
      const ctx = document.getElementById('cityEmissionsChart').getContext('2d');
      
      if (cityEmissionsChart) {
        cityEmissionsChart.destroy();
      }
      
      const colors = {
        low: '#4CAF50',
        medium: '#FF9800',
        high: '#F44336'
      };
      
      const chartData = {
        labels: currentCityData.map(city => city.city),
        datasets: [{
          label: 'Yearly CO2 Emissions (tons)',
          data: currentCityData.map(city => city.yearlyCO2),
          backgroundColor: currentCityData.map(city => colors[city.emissionLevel]),
          borderColor: '#ffffff',
          borderWidth: 2
        }]
      };
      
      const chartOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          title: {
            display: true,
            text: 'Total Yearly CO2 Emissions by City',
            font: { size: 16 }
          },
          legend: {
            position: 'bottom',
            labels: {
              padding: 20,
              font: { size: 14 }
            }
          },
          tooltip: {
            callbacks: {
              label: function(context) {
                const city = currentCityData[context.dataIndex];
                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                const percentage = ((context.parsed / total) * 100).toFixed(1);
                return `${context.label}: ${context.parsed.toFixed(0).toLocaleString()} tons (${percentage}%) - ${city.emissionLevel.toUpperCase()}`;
              }
            }
          }
        }
      };
      
      switch(vizType) {
        case 'pie':
          cityEmissionsChart = new Chart(ctx, {
            type: 'pie',
            data: chartData,
            options: chartOptions
          });
          break;
          
        case 'bar':
          cityEmissionsChart = new Chart(ctx, {
            type: 'bar',
            data: chartData,
            options: {
              ...chartOptions,
              scales: {
                y: {
                  beginAtZero: true,
                  title: {
                    display: true,
                    text: 'CO2 Emissions (tons)'
                  }
                }
              }
            }
          });
          break;
          
        case 'polar':
          cityEmissionsChart = new Chart(ctx, {
            type: 'polarArea',
            data: chartData,
            options: chartOptions
          });
          break;
          
        case 'doughnut':
          cityEmissionsChart = new Chart(ctx, {
            type: 'doughnut',
            data: chartData,
            options: chartOptions
          });
          break;
          
        case 'radar':
          // For radar chart, we need to structure data differently
          const radarData = {
            labels: currentCityData.map(city => city.city),
            datasets: [{
              label: 'Yearly CO2 Emissions',
              data: currentCityData.map(city => city.yearlyCO2),
              backgroundColor: 'rgba(45, 147, 108, 0.2)',
              borderColor: '#2d936c',
              pointBackgroundColor: currentCityData.map(city => colors[city.emissionLevel]),
              borderWidth: 2
            }]
          };
          
          cityEmissionsChart = new Chart(ctx, {
            type: 'radar',
            data: radarData,
            options: {
              ...chartOptions,
              scales: {
                r: {
                  beginAtZero: true
                }
              }
            }
          });
          break;
      }
    }

    // Emission Sources Visualizations
    function showEmissionSourcesViz(vizType) {
      currentSourcesViz = vizType;
      
      // Update visualization tabs
      updateVizTabs('emission-sources', vizType);
      
      // Create the chart
      createEmissionSourcesChart(vizType);
    }

    function createEmissionSourcesChart(vizType) {
      const ctx = document.getElementById('emissionSourcesChart').getContext('2d');
      
      if (emissionSourcesChart) {
        emissionSourcesChart.destroy();
      }
      
      const sourceColors = {
        electricity: '#FF6384',
        transportation: '#36A2EB',
        industry: '#FFCE56',
        residential: '#4BC0C0',
        waste: '#9966FF',
        other: '#FF9F40'
      };
      
      const sources = ['electricity', 'transportation', 'industry', 'residential', 'waste', 'other'];
      const sourceLabels = sources.map(source => getSourceIcon(source) + ' ' + source.charAt(0).toUpperCase() + source.slice(1));
      
      switch(vizType) {
        case 'stacked':
          const stackedDatasets = sources.map(source => {
            return {
              label: sourceLabels[sources.indexOf(source)],
              data: currentCityData.map(city => city.emissionSources[source]),
              backgroundColor: sourceColors[source]
            };
          });
          
          emissionSourcesChart = new Chart(ctx, {
            type: 'bar',
            data: {
              labels: currentCityData.map(city => city.city),
              datasets: stackedDatasets
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                title: {
                  display: true,
                  text: 'Stacked Emission Sources by City',
                  font: { size: 16 }
                }
              },
              scales: {
                x: {
                  stacked: true,
                },
                y: {
                  stacked: true,
                  title: {
                    display: true,
                    text: 'CO2 Emissions (tons)'
                  }
                }
              }
            }
          });
          break;
          
        case 'grouped':
          const groupedDatasets = sources.map(source => {
            return {
              label: sourceLabels[sources.indexOf(source)],
              data: currentCityData.map(city => city.emissionSources[source]),
              backgroundColor: sourceColors[source]
            };
          });
          
          emissionSourcesChart = new Chart(ctx, {
            type: 'bar',
            data: {
              labels: currentCityData.map(city => city.city),
              datasets: groupedDatasets
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                title: {
                  display: true,
                  text: 'Emission Sources by City (Grouped)',
                  font: { size: 16 }
                }
              },
              scales: {
                y: {
                  beginAtZero: true,
                  title: {
                    display: true,
                    text: 'CO2 Emissions (tons)'
                  }
                }
              }
            }
          });
          break;
          
        case 'percentage':
          // Calculate total emissions by source across all cities
          const sourceTotals = {};
          sources.forEach(source => {
            sourceTotals[source] = currentCityData.reduce((sum, city) => sum + city.emissionSources[source], 0);
          });
          
          const totalEmissions = Object.values(sourceTotals).reduce((sum, val) => sum + val, 0);
          
          emissionSourcesChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
              labels: sourceLabels,
              datasets: [{
                data: sources.map(source => sourceTotals[source]),
                backgroundColor: sources.map(source => sourceColors[source]),
                borderColor: '#ffffff',
                borderWidth: 2
              }]
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                title: {
                  display: true,
                  text: 'Overall Emission Sources Distribution',
                  font: { size: 16 }
                },
                tooltip: {
                  callbacks: {
                    label: function(context) {
                      const percentage = ((context.parsed / totalEmissions) * 100).toFixed(1);
                      return `${context.label}: ${context.parsed.toFixed(0).toLocaleString()} tons (${percentage}%)`;
                    }
                  }
                }
              }
            }
          });
          break;
          
        case 'radar-sources':
          // Convert to percentages for radar chart
          const radarDatasets = currentCityData.map(city => {
            const total = Object.values(city.emissionSources).reduce((sum, val) => sum + val, 0);
            const percentages = sources.map(source => (city.emissionSources[source] / total) * 100);
            
            return {
              label: city.city,
              data: percentages,
              borderColor: city.emissionColor,
              backgroundColor: city.emissionColor + '40',
              borderWidth: 2,
              pointBackgroundColor: city.emissionColor
            };
          });
          
          emissionSourcesChart = new Chart(ctx, {
            type: 'radar',
            data: {
              labels: sourceLabels,
              datasets: radarDatasets
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                title: {
                  display: true,
                  text: 'Emission Source Profiles by City (%)',
                  font: { size: 16 }
                }
              },
              scales: {
                r: {
                  beginAtZero: true,
                  max: 100,
                  ticks: {
                    callback: function(value) {
                      return value + '%';
                    }
                  }
                }
              }
            }
          });
          break;
          
        case 'heatmap':
          // Create a heatmap-like visualization using a bar chart with gradient
          const heatmapData = [];
          sources.forEach(source => {
            currentCityData.forEach(city => {
              heatmapData.push({
                x: city.city,
                y: sourceLabels[sources.indexOf(source)],
                v: city.emissionSources[source]
              });
            });
          });
          
          // For simplicity, using a grouped bar chart as heatmap
          const heatmapDatasets = currentCityData.map(city => {
            return {
              label: city.city,
              data: sources.map(source => city.emissionSources[source]),
              backgroundColor: sources.map(source => {
                const value = city.emissionSources[source];
                const maxVal = Math.max(...currentCityData.map(c => c.emissionSources[source]));
                const intensity = value / maxVal;
                return `rgba(255, ${Math.floor(100 * (1 - intensity))}, ${Math.floor(100 * (1 - intensity))}, 0.7)`;
              })
            };
          });
          
          emissionSourcesChart = new Chart(ctx, {
            type: 'bar',
            data: {
              labels: sourceLabels,
              datasets: heatmapDatasets
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                title: {
                  display: true,
                  text: 'Emission Sources Heat Map',
                  font: { size: 16 }
                }
              },
              scales: {
                y: {
                  beginAtZero: true,
                  title: {
                    display: true,
                    text: 'CO2 Emissions (tons)'
                  }
                }
              }
            }
          });
          break;
      }
    }

    // Population Relationship Visualizations
    function showPopulationViz(vizType) {
      currentPopulationViz = vizType;
      
      // Update visualization tabs
      updateVizTabs('population-relationship', vizType);
      
      // Create the chart
      createPopulationChart(vizType);
    }

    function createPopulationChart(vizType) {
      const ctx = document.getElementById('populationChart').getContext('2d');
      
      if (populationChart) {
        populationChart.destroy();
      }
      
      const colors = {
        low: '#4CAF50',
        medium: '#FF9800',
        high: '#F44336'
      };
      
      switch(vizType) {
        case 'scatter':
          populationChart = new Chart(ctx, {
            type: 'scatter',
            data: {
              datasets: [{
                label: 'Cities',
                data: currentCityData.map(city => ({
                  x: city.population,
                  y: city.yearlyCO2
                })),
                backgroundColor: currentCityData.map(city => colors[city.emissionLevel]),
                borderColor: '#ffffff',
                borderWidth: 1,
                pointRadius: 8
              }]
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                title: {
                  display: true,
                  text: 'Population vs Yearly CO2 Emissions',
                  font: { size: 16 }
                },
                tooltip: {
                  callbacks: {
                    label: function(context) {
                      const city = currentCityData[context.dataIndex];
                      return [
                        `City: ${city.city}`,
                        `Population: ${city.population.toLocaleString()}`,
                        `Yearly CO2: ${city.yearlyCO2.toFixed(0).toLocaleString()} tons`,
                        `Per Capita: ${city.perCapita.toFixed(1)} kg/person/year`
                      ];
                    }
                  }
                }
              },
              scales: {
                x: {
                  title: {
                    display: true,
                    text: 'Population'
                  }
                },
                y: {
                  title: {
                    display: true,
                    text: 'Yearly CO2 Emissions (tons)'
                  }
                }
              }
            }
          });
          break;
          
        case 'line':
          // Sort by population for line chart
          const sortedCities = [...currentCityData].sort((a, b) => a.population - b.population);
          
          populationChart = new Chart(ctx, {
            type: 'line',
            data: {
              labels: sortedCities.map(city => city.city),
              datasets: [{
                label: 'Yearly CO2 Emissions',
                data: sortedCities.map(city => city.yearlyCO2),
                borderColor: '#2d936c',
                backgroundColor: 'rgba(45, 147, 108, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4
              }]
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                title: {
                  display: true,
                  text: 'CO2 Emissions by City (Sorted by Population)',
                  font: { size: 16 }
                }
              },
              scales: {
                y: {
                  beginAtZero: true,
                  title: {
                    display: true,
                    text: 'CO2 Emissions (tons)'
                  }
                }
              }
            }
          });
          break;
          
        case 'bubble':
          populationChart = new Chart(ctx, {
            type: 'bubble',
            data: {
              datasets: currentCityData.map(city => ({
                label: city.city,
                data: [{
                  x: city.population,
                  y: city.yearlyCO2,
                  r: Math.sqrt(city.yearlyCO2) / 100 // Bubble size based on emissions
                }],
                backgroundColor: colors[city.emissionLevel],
                borderColor: '#ffffff',
                borderWidth: 1
              }))
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                title: {
                  display: true,
                  text: 'Population vs CO2 Emissions (Bubble Chart)',
                  font: { size: 16 }
                },
                tooltip: {
                  callbacks: {
                    label: function(context) {
                      const city = currentCityData[context.datasetIndex];
                      return [
                        `City: ${city.city}`,
                        `Population: ${city.population.toLocaleString()}`,
                        `Yearly CO2: ${city.yearlyCO2.toFixed(0).toLocaleString()} tons`
                      ];
                    }
                  }
                }
              },
              scales: {
                x: {
                  title: {
                    display: true,
                    text: 'Population'
                  }
                },
                y: {
                  title: {
                    display: true,
                    text: 'Yearly CO2 Emissions (tons)'
                  }
                }
              }
            }
          });
          break;
          
        case 'area':
          // Sort by population for area chart
          const areaSortedCities = [...currentCityData].sort((a, b) => a.population - b.population);
          
          populationChart = new Chart(ctx, {
            type: 'line',
            data: {
              labels: areaSortedCities.map(city => city.city),
              datasets: [{
                label: 'Per Capita CO2 (kg/person/year)',
                data: areaSortedCities.map(city => city.perCapita),
                borderColor: '#FF6384',
                backgroundColor: 'rgba(255, 99, 132, 0.2)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
              }]
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                title: {
                  display: true,
                  text: 'Per Capita CO2 Emissions by City',
                  font: { size: 16 }
                }
              },
              scales: {
                y: {
                  beginAtZero: true,
                  title: {
                    display: true,
                    text: 'CO2 Emissions (kg/person/year)'
                  }
                }
              }
            }
          });
          break;
          
        case 'regression':
          // Simple linear regression for demonstration
          const regressionData = currentCityData.map(city => ({
            x: city.population,
            y: city.yearlyCO2
          }));
          
          // Calculate regression line
          const n = regressionData.length;
          const sumX = regressionData.reduce((sum, point) => sum + point.x, 0);
          const sumY = regressionData.reduce((sum, point) => sum + point.y, 0);
          const sumXY = regressionData.reduce((sum, point) => sum + point.x * point.y, 0);
          const sumXX = regressionData.reduce((sum, point) => sum + point.x * point.x, 0);
          
          const slope = (n * sumXY - sumX * sumY) / (n * sumXX - sumX * sumX);
          const intercept = (sumY - slope * sumX) / n;
          
          const minX = Math.min(...regressionData.map(p => p.x));
          const maxX = Math.max(...regressionData.map(p => p.x));
          
          populationChart = new Chart(ctx, {
            type: 'scatter',
            data: {
              datasets: [
                {
                  label: 'Cities',
                  data: regressionData,
                  backgroundColor: currentCityData.map(city => colors[city.emissionLevel]),
                  borderColor: '#ffffff',
                  borderWidth: 1,
                  pointRadius: 6
                },
                {
                  label: 'Regression Line',
                  data: [
                    { x: minX, y: slope * minX + intercept },
                    { x: maxX, y: slope * maxX + intercept }
                  ],
                  type: 'line',
                  borderColor: '#2d936c',
                  borderWidth: 2,
                  pointRadius: 0,
                  fill: false
                }
              ]
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                title: {
                  display: true,
                  text: 'Population vs CO2 Emissions with Regression Line',
                  font: { size: 16 }
                }
              },
              scales: {
                x: {
                  title: {
                    display: true,
                    text: 'Population'
                  }
                },
                y: {
                  title: {
                    display: true,
                    text: 'Yearly CO2 Emissions (tons)'
                  }
                }
              }
            }
          });
          break;
      }
    }

    // Helper function to update visualization tabs
    function updateVizTabs(comparisonId, activeViz) {
      const vizTabs = document.querySelectorAll(`#${comparisonId} .visualization-tab`);
      vizTabs.forEach(tab => {
        tab.classList.remove('active');
        if (tab.textContent.toLowerCase().includes(activeViz)) {
          tab.classList.add('active');
        }
      });
    }
  </script>
</body>
</html>
    """


@app.route('/api/get-population', methods=['POST'])
def get_population():
    data = request.get_json()
    city = data.get('city')

    if not city:
        return jsonify({"success": False, "error": "City not provided"}), 400

    url = f"http://api.geonames.org/searchJSON?q={city}&maxRows=1&username={USERNAME}"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        result = response.json()

        if 'geonames' in result and len(result['geonames']) > 0:
            place = result['geonames'][0]
            population = place.get('population', 'Not available')
            lat = place.get('lat')
            lng = place.get('lng')
            name = place.get('name', city)

            return jsonify({
                "success": True,
                "city": name,
                "population": population,
                "latitude": lat,
                "longitude": lng
            })
        else:
            return jsonify({"success": False, "error": "No data found"}), 404

    except requests.exceptions.RequestException as e:
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=10001)
