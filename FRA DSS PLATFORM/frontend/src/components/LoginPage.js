import React from 'react';
import './LoginPage.css';

function LoginPage() {
  return (
    <div className="login-container">
      <div className="login-card">
        <div className="login-logo">
          {/* You can replace this with an actual <img> tag for your logo */}
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2L2 7V17L12 22L22 17V7L12 2Z" stroke="#4A90E2" strokeWidth="2" strokeLinejoin="round"/>
            <path d="M2 7L12 12L22 7" stroke="#4A90E2" strokeWidth="2" strokeLinejoin="round"/>
            <path d="M12 12V22" stroke="#4A90E2" strokeWidth="2" strokeLinejoin="round"/>
          </svg>
          <span className="logo-text">FRA DSS Platform</span>
        </div>
        
        <h2>AI-Powered FRA Atlas & Decision Support System</h2>

        <form className="login-form">
          <div className="input-group">
            <label htmlFor="username">Username</label>
            <input type="text" id="username" name="username" placeholder="Enter your username" />
          </div>
          <div className="input-group">
            <label htmlFor="password">Password</label>
            <input type="password" id="password" name="password" placeholder="Enter your password" />
          </div>
          <div className="login-options">
            <label>
              <input type="checkbox" name="remember" /> Remember me
            </label>
            <a href="#">Forgot Password?</a>
          </div>
          <button type="submit" className="login-button">Login</button>
        </form>
      </div>
    </div>
  );
}

export default LoginPage;