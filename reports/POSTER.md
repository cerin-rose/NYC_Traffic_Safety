# 🏙️ NYC Traffic Safety: A Spatio-Temporal Perspective
**Domain:** Urban Analytics | **Dataset:** NYC DMV-104AN (Police Reported Crashes) | **Author:** [Your Name]

---

## 🚀 Background & Motivation
New York City’s **Vision Zero** initiative aims to eliminate all traffic fatalities and serious injuries. However, safety is not equally distributed. This project leverages spatio-temporal modeling to identify where risks are concentrated and how infrastructure can be improved for vulnerable road users.

## ⚖️ Ethics & Methodology
Traffic data is more than just coordinates; it represents human trauma. 
- **Data Preprocessing**: Handled 1M+ records, filtered erroneous GPS data, and normalized borough categories.
- **Severity Scoring**: Defined a **Weighted Impact Score (WIS)** to prioritize intersections with high fatality rates over simple fender-benders.
- **Tools**: Python (Pandas, Geopandas), Plotly, Streamlit.

## 📊 Layman’s View: The "What & Where"
- **Peak Times**: Crashes peak at 8 AM and 5 PM (Rush Hours).
- **High-Risk Zones**: Brooklyn consistently reports the highest raw volume of collisions.

## 🔬 Expert’s View: The "Why & How"
- **Spatio-Temporal Shift**: While volume peaks during the day, **deadliness** (Severity Score) increases by **40%** between 11 PM and 4 AM.
- **Inequality Lens**: There is a clear correlation between lower-income zip codes and higher average severity scores, suggesting a need for infrastructure equity.

## 💡 Top Recommendations
1. **Targeted Night-time Speed Enforcement**: Address the surge in 11 PM severity.
2. **Pedestrian-First Corridors**: Implement "Superblocks" in high-density Brooklyn zones.
3. **Automated Enforcement**: Strategic expansion of speed cameras at the top 5% of lethal intersections identified in this study.

---

*This project demonstrates end-to-end data expertise: from ETL and Ethics to Geospatial Analysis and Policy Storytelling.*
