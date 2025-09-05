import React, { useEffect, useState } from 'react';
import { MapContainer, TileLayer, GeoJSON, Marker, Popup } from 'react-leaflet';
import { claimsAPI } from '../../services/api';
import 'leaflet/dist/leaflet.css';
import './FraMap.css';
import L from 'leaflet';

// Fix for default markers in react-leaflet
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: require('leaflet/dist/images/marker-icon-2x.png'),
  iconUrl: require('leaflet/dist/images/marker-icon.png'),
  shadowUrl: require('leaflet/dist/images/marker-shadow.png'),
});

const FraMap = () => {
  const [claims, setClaims] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchClaims = async () => {
      try {
        const response = await claimsAPI.getAll();
        setClaims(response.data);
      } catch (err) {
        setError('Failed to load claims data');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchClaims();
  }, []);

  const getColorByStatus = (status) => {
    switch (status) {
      case 'Approved': return '#28a745';
      case 'Pending': return '#ffc107';
      case 'Rejected': return '#dc3545';
      default: return '#6c757d';
    }
  };

  const onEachFeature = (feature, layer) => {
    if (feature.properties) {
      const popupContent = `
        <div class="map-popup">
          <h3>${feature.properties.claimant_name}</h3>
          <p><strong>Status:</strong> <span class="status-badge ${feature.properties.status.toLowerCase()}">${feature.properties.status}</span></p>
          <p><strong>Area:</strong> ${feature.properties.area_hectares} ha</p>
        </div>
      `;
      layer.bindPopup(popupContent);
    }
  };

  const pointToLayer = (feature, latlng) => {
    return L.circleMarker(latlng, {
      radius: 8,
      fillColor: getColorByStatus(feature.properties.status),
      color: '#000',
      weight: 1,
      opacity: 1,
      fillOpacity: 0.8
    });
  };

  if (loading) return <div className="map-container loading">Loading map data...</div>;
  if (error) return <div className="map-container error">{error}</div>;

  return (
    <div className="map-container">
      <MapContainer 
        center={[20.5937, 78.9629]} 
        zoom={5} 
        style={{ height: '100%', width: '100%' }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {claims.features && (
          <GeoJSON 
            data={claims} 
            onEachFeature={onEachFeature}
            pointToLayer={pointToLayer}
          />
        )}
      </MapContainer>
    </div>
  );
};

export default FraMap;