import React, { useState } from 'react';
import LoginPage from './components/LoginPage';
import Navbar from './components/Navbar';
import CustomerPortal from './components/CustomerPortal';
import AdminDashboard from './components/AdminDashboard';
import { setAuthToken } from './services/api';

export default function App() {
  const [currentUser, setCurrentUser] = useState(null);
  const [activeTab, setActiveTab] = useState('customer');

  // Called by LoginPage on successful authentication
  const handleLoginSuccess = (user) => {
    setCurrentUser(user);
    // Admins land on the admin workbench by default
    setActiveTab(user.role === 'admin' ? 'admin' : 'customer');
  };

  // Logout: clear token, clear user state → returns to LoginPage
  const handleLogout = () => {
    setAuthToken('');
    setCurrentUser(null);
  };

  // ── Not authenticated → show full-screen Login Page ──
  if (!currentUser) {
    return <LoginPage onLoginSuccess={handleLoginSuccess} />;
  }

  // ── Authenticated → show dashboard ──
  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>

      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        currentUser={currentUser}
        onLogout={handleLogout}
      />

      <main style={{ flex: 1 }}>
        {activeTab === 'customer' ? (
          <CustomerPortal />
        ) : (
          <AdminDashboard currentUser={currentUser} />
        )}
      </main>

      <footer className="glass-panel" style={{
        borderRadius: 0, borderBottom: 'none', borderLeft: 'none', borderRight: 'none',
        padding: '1rem 2rem', textAlign: 'center', fontSize: '0.75rem', color: 'var(--text-muted)',
      }}>
        ABC Bank Enterprise Autonomous Engine © 2026 — MCP HTTP/SSE + LangGraph Multi-Agent Architecture
      </footer>

    </div>
  );
}
