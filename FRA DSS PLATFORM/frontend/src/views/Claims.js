import React, { useState, useEffect } from 'react';
import { claimsAPI } from '../services/api';

const Claims = () => {
  const [claims, setClaims] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchClaims = async () => {
      try {
        const response = await claimsAPI.getAll();
        setClaims(response.data.features || []);
      } catch (error) {
        console.error('Error fetching claims:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchClaims();
  }, []);

  if (loading) return <div>Loading claims...</div>;

  return (
    <div>
      <h2>FRA Claims Management</h2>
      <div className="card">
        <div className="table-responsive">
          <table className="table">
            <thead>
              <tr>
                <th>Claim ID</th>
                <th>Claimant Name</th>
                <th>Status</th>
                <th>Area (ha)</th>
                <th>State</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {claims.map((claim, index) => (
                <tr key={index}>
                  <td>{(claim.properties && claim.properties.id) || `CLM-${index + 1}`}</td>
                  <td>{(claim.properties && claim.properties.claimant_name) || 'N/A'}</td>
                  <td>
                    <span className={`status-badge ${(claim.properties && claim.properties.status) || 'pending'}`}>
                      {(claim.properties && claim.properties.status) || 'Pending'}
                    </span>
                  </td>
                  <td>{(claim.properties && claim.properties.area_hectares) || 'N/A'}</td>
                  <td>{(claim.properties && claim.properties.state) || 'N/A'}</td>
                  <td>
                    <button className="btn btn-secondary">View Details</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Claims;