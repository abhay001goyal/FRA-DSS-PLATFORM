import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const Analytics = () => {
  const statusData = [
    { name: 'Approved', value: 892 },
    { name: 'Pending', value: 278 },
    { name: 'Rejected', value: 77 },
  ];

  const stateData = [
    { name: 'Madhya Pradesh', claims: 560 },
    { name: 'Odisha', claims: 375 },
    { name: 'Tripura', claims: 185 },
    { name: 'Telangana', claims: 127 },
  ];

  const COLORS = ['#28a745', '#ffc107', '#dc3545'];

  return (
    <div>
      <h2>Analytics & Reports</h2>
      
      <div className="dashboard-grid">
        <div className="card">
          <h3>Claims by Status</h3>
          <div style={{ height: '300px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={statusData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                  label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                >
                  {statusData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
        
        <div className="card">
          <h3>Claims by State</h3>
          <div style={{ height: '300px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={stateData}
                margin={{
                  top: 5, right: 30, left: 20, bottom: 5,
                }}
              >
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="claims" fill="#2c5530" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
      
      <div className="card">
        <h3>Monthly Progress</h3>
        <p>Detailed analytics and reporting features will be implemented here to track FRA implementation progress over time.</p>
      </div>
    </div>
  );
};

export default Analytics;