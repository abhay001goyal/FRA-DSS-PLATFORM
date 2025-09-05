import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Header from './components/Header/Header';
import Sidebar from './components/Sidebar/Sidebar';
import Home from './views/Home';
import Claims from './views/Claims';
import Analytics from './views/Analytics';
import Schemes from './views/Schemes';
import './App.css';

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <Router>
      <div className="App">
        <Header sidebarOpen={sidebarOpen} setSidebarOpen={setSidebarOpen} />
        <div className="main-container">
          <Sidebar sidebarOpen={sidebarOpen} setSidebarOpen={setSidebarOpen} />
          <div className="content">
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/claims" element={<Claims />} />
              <Route path="/analytics" element={<Analytics />} />
              <Route path="/schemes" element={<Schemes />} />
            </Routes>
          </div>
        </div>
      </div>
    </Router>
  );
}

export default App;