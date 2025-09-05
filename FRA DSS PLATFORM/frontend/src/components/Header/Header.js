import React from 'react';
import './Header.css';

const Header = ({ sidebarOpen, setSidebarOpen }) => {
  return (
    <header className="header">
      <div className="header-left">
        <button 
          className="menu-toggle"
          onClick={() => setSidebarOpen(!sidebarOpen)}
        >
          ☰
        </button>
        <h1 className="header-title">FRA Atlas & Decision Support System</h1>
      </div>
      <div className="header-right">
        <div className="user-profile">
          <span className="user-name">Admin User</span>
          <div className="user-avatar">AU</div>
        </div>
      </div>
    </header>
  );
};

export default Header;