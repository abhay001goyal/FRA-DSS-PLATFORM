import React, { useState } from 'react';

const Schemes = () => {
  const [communityData, setCommunityData] = useState({
    population: '',
    livelihood: '',
    state: '',
    resources: ''
  });

  const [recommendations, setRecommendations] = useState([]);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setCommunityData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // Mock recommendations - in real app, this would come from API
    const mockRecommendations = [
      { id: 1, name: 'PM-KISAN', description: 'Income support scheme for farmers', eligibility: 'All landholding farmers' },
      { id: 2, name: 'MGNREGA', description: 'Guaranteed wage employment', eligibility: 'Rural households' },
      { id: 3, name: 'Forest Rights Act', description: 'Land rights for forest dwellers', eligibility: 'Traditional forest dwellers' },
    ];
    setRecommendations(mockRecommendations);
  };

  return (
    <div>
      <h2>Scheme Recommendations</h2>
      
      <div className="dashboard-grid">
        <div className="card">
          <h3>Community Information</h3>
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label className="form-label">Population</label>
              <input
                type="number"
                className="form-input"
                name="population"
                value={communityData.population}
                onChange={handleInputChange}
                placeholder="Enter population size"
              />
            </div>
            
            <div className="form-group">
              <label className="form-label">Primary Livelihood</label>
              <select 
                className="form-input"
                name="livelihood"
                value={communityData.livelihood}
                onChange={handleInputChange}
              >
                <option value="">Select livelihood</option>
                <option value="agriculture">Agriculture</option>
                <option value="forest_produce">Forest Produce</option>
                <option value="livestock">Livestock</option>
                <option value="handicrafts">Handicrafts</option>
              </select>
            </div>
            
            <div className="form-group">
              <label className="form-label">State</label>
              <select 
                className="form-input"
                name="state"
                value={communityData.state}
                onChange={handleInputChange}
              >
                <option value="">Select state</option>
                <option value="mp">Madhya Pradesh</option>
                <option value="orissa">Odisha</option>
                <option value="tripura">Tripura</option>
                <option value="telangana">Telangana</option>
              </select>
            </div>
            
            <div className="form-group">
              <label className="form-label">Available Resources</label>
              <textarea
                className="form-input"
                name="resources"
                value={communityData.resources}
                onChange={handleInputChange}
                placeholder="Describe available resources and assets"
                rows="3"
              ></textarea>
            </div>
            
            <button type="submit" className="btn">Get Recommendations</button>
          </form>
        </div>
        
        <div className="card">
          <h3>Recommended Schemes</h3>
          {recommendations.length > 0 ? (
            <div className="schemes-list">
              {recommendations.map(scheme => (
                <div key={scheme.id} className="scheme-item">
                  <h4>{scheme.name}</h4>
                  <p>{scheme.description}</p>
                  <div className="eligibility">
                    <strong>Eligibility:</strong> {scheme.eligibility}
                  </div>
                  <button className="btn btn-secondary">Apply Now</button>
                </div>
              ))}
            </div>
          ) : (
            <p>Enter community information and click "Get Recommendations" to see suitable government schemes.</p>
          )}
        </div>
      </div>
    </div>
  );
};

export default Schemes;