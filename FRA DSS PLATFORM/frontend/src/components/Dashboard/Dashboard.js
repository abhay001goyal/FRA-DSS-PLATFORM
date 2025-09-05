import React, { useState } from 'react';
import { MapContainer, TileLayer, GeoJSON, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import './Dashboard.css';
// You would use a library like Chart.js or D3 for actual charts
import { Pie, Bar } from 'react-chartjs-2'; 
import { Chart as ChartJS, ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement } from 'chart.js';

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement);


// Mock data - replace with API calls
const mockGeoJsonData = {
  "type": "FeatureCollection",
  "features": [
    {"type": "Feature", "properties": {"name": "Claim A", "status": "Approved"}, "geometry": {"type": "Polygon", "coordinates": [[[77.59, 12.97], [77.60, 12.97], [77.60, 12.98], [77.59, 12.98], [77.59, 12.97]]]}},
    {"type": "Feature", "properties": {"name": "Claim B", "status": "Pending"}, "geometry": {"type": "Polygon", "coordinates": [[[77.57, 12.95], [77.58, 12.95], [77.58, 12.96], [77.57, 12.96], [77.57, 12.95]]]}}
  ]
};

const claimsStatusData = {
  labels: ['Approved', 'Pending', 'Rejected'],
  datasets: [{
    data: [120, 85, 30],
    backgroundColor: ['#4CAF50', '#FFC107', '#F44336'],
  }],
};

function Dashboard() {
  const [claimsData, setClaimsData] = useState(mockGeoJsonData);

  const getStyle = (feature) => {
    switch (feature.properties.status) {
      case 'Approved': return { color: '#4CAF50', weight: 2, opacity: 0.8, fillColor: '#4CAF50', fillOpacity: 0.4 };
      case 'Pending': return { color: '#FFC107', weight: 2, opacity: 0.8, fillColor: '#FFC107', fillOpacity: 0.4 };
      default: return { color: '#F44336' };
    }
  };

  return (
    <div className="dashboard-container">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h3>FRA Atlas Analytics</h3>
        </div>
        <div className="widget">
          <h4>Claims by Status</h4>
          <Pie data={claimsStatusData} />
        </div>
        <div className="widget">
          <h4>Area Under Review (Hectares)</h4>
          {/* Placeholder for another chart */}
          <p>Bar chart would go here.</p>
        </div>
      </aside>
      <main className="main-content">
        <MapContainer center={[12.97, 77.59]} zoom={12} className="map-container">
          <TileLayer
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          />
          <GeoJSON data={claimsData} style={getStyle}>
            <Popup>
              {(layer) => `<b>Claimant:</b> ${layer.feature.properties.name}<br/><b>Status:</b> ${layer.feature.properties.status}`}
            </Popup>
          </GeoJSON>
        </MapContainer>
      </main>
    </div>
  );
}

export default Dashboard;