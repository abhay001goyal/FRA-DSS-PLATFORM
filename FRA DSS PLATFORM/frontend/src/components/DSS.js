import React, { useState } from 'react';
import './DSS.css';

// Mock data - replace with API calls
const mockSchemes = [
  { id: 1, name: 'Pradhan Mantri Fasal Bima Yojana', eligibility: 'Farmers with landholdings', category: 'Agriculture' },
  { id: 2, name: 'Startup India Seed Fund Scheme', eligibility: 'Startups recognized by DPIIT', category: 'Business' },
  { id: 3, name: 'National Livelihood Mission', eligibility: 'Forest-dwelling communities', category: 'Livelihood' },
];

function DSS() {
  const [community, setCommunity] = useState('');
  const [livelihood, setLivelihood] = useState('');
  const [population, setPopulation] = useState('');
  const [recommendedSchemes, setRecommendedSchemes] = useState([]);

  const handleSubmit = (event) => {
    event.preventDefault();
    // In a real app, you would send this data to your backend AI model
    // Here, we'll just filter our mock data as an example
    const filteredSchemes = mockSchemes.filter(scheme => 
      livelihood ? scheme.category === livelihood : true
    );
    setRecommendedSchemes(filteredSchemes);
  };

  return (
    <div className="dss-container">
      <div className="dss-form-card">
        <h3>Find a Government Scheme</h3>
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Select Community / Region</label>
            <select value={community} onChange={e => setCommunity(e.target.value)}>
              <option value="">Select a region</option>
              <option value="madhya_pradesh">Madhya Pradesh</option>
              <option value="tripura">Tripura</option>
              <option value="odisha">Odisha</option>
            </select>
          </div>
          <div className="form-group">
            <label>Primary Livelihood Type</label>
            <select value={livelihood} onChange={e => setLivelihood(e.target.value)}>
              <option value="">Any</option>
              <option value="Agriculture">Agriculture</option>
              <option value="Livelihood">Forest Produce</option>
              <option value="Business">Small Business</option>
            </select>
          </div>
          <div className="form-group">
            <label>Population Size</label>
            <input type="number" value={population} onChange={e => setPopulation(e.target.value)} placeholder="e.g., 200" />
          </div>
          <button type="submit" className="dss-submit-button">Get Recommendations</button>
        </form>
      </div>
      <div className="dss-results-card">
        <h3>Recommended Schemes</h3>
        <div className="schemes-list">
          {recommendedSchemes.length > 0 ? (
            recommendedSchemes.map(scheme => (
              <div key={scheme.id} className="scheme-item">
                <h4>{scheme.name}</h4>
                <p><strong>Eligibility:</strong> {scheme.eligibility}</p>
                <button className="apply-button">View Details</button>
              </div>
            ))
          ) : (
            <p className="no-results">Submit the form to see recommendations.</p>
          )}
        </div>
      </div>
    </div>
  );
}

export default DSS;