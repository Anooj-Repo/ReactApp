import React from 'react';
import { Landmark, ShieldAlert, Cpu, User, LogOut, Activity, CheckCircle } from 'lucide-react';

export default function Navbar({ activeTab, setActiveTab, currentUser, onLogout }) {
  return (
    <header className="glass-panel" style={{ borderRadius: 0, borderTop: 'none', borderLeft: 'none', borderRight: 'none', padding: '0.85rem 2rem', position: 'sticky', top: 0, zIndex: 100 }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', maxWidth: '1400px', margin: '0 auto' }}>
        
        {/* Left: Enterprise Logo */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
          <div style={{
            width: '42px',
            height: '42px',
            borderRadius: '10px',
            background: 'linear-gradient(135deg, #00d4ff 0%, #6366f1 100%)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 0 15px rgba(0, 212, 255, 0.4)'
          }}>
            <Landmark size={24} color="#000" />
          </div>
          <div>
            <h1 style={{ fontSize: '1.25rem', fontWeight: 800, letterSpacing: '-0.5px', background: 'linear-gradient(90deg, #fff 0%, #94a3b8 100%)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
              ABC BANK
            </h1>
            <p style={{ fontSize: '0.7rem', color: '#00d4ff', fontWeight: 600, letterSpacing: '0.5px' }}>
              AUTONOMOUS MULTI-AGENT ENGINE
            </p>
          </div>
        </div>

        {/* Center: Main Navigation Tabs */}
        <nav style={{ display: 'flex', gap: '0.5rem', background: 'rgba(0,0,0,0.3)', padding: '0.3rem', borderRadius: '10px', border: '1px solid var(--border-color)' }}>
          <button
            onClick={() => setActiveTab('customer')}
            className={`btn-secondary ${activeTab === 'customer' ? 'active' : ''}`}
            style={{
              background: activeTab === 'customer' ? 'var(--primary-glow)' : 'transparent',
              borderColor: activeTab === 'customer' ? 'var(--primary-accent)' : 'transparent',
              color: activeTab === 'customer' ? 'var(--primary-accent)' : 'var(--text-muted)',
            }}
          >
            <User size={16} />
            Customer AI Portal
          </button>

          <button
            onClick={() => setActiveTab('admin')}
            style={{
              background: activeTab === 'admin' ? 'rgba(99, 102, 241, 0.2)' : 'transparent',
              borderColor: activeTab === 'admin' ? 'var(--secondary-accent)' : 'transparent',
              color: activeTab === 'admin' ? '#a5b4fc' : 'var(--text-muted)',
            }}
            className="btn-secondary"
          >
            <ShieldAlert size={16} />
            Admin Operations Workbench
          </button>
        </nav>

        {/* Right: MCP Status & Auth Profile */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem' }}>
          {/* MCP Server Connection Status Pill */}
          <div className="badge badge-info" style={{ padding: '0.4rem 0.85rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span className="pulse-dot"></span>
            <Cpu size={14} />
            <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)' }}>MCP: 127.0.0.1:8001</span>
          </div>

          {/* User Account Button */}
          {/* User Account + Logout */}
          {currentUser && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <div style={{
                display: 'flex', alignItems: 'center', gap: '0.5rem',
                background: 'rgba(255,255,255,0.05)', padding: '0.35rem 0.85rem',
                borderRadius: '8px', border: '1px solid var(--border-color)',
              }}>
                <CheckCircle size={15} color="#10b981" />
                <div>
                  <div style={{ fontSize: '0.75rem', fontWeight: 600 }}>{currentUser.full_name}</div>
                  <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }}>{currentUser.role?.toUpperCase()}</div>
                </div>
              </div>
              <button
                onClick={onLogout}
                className="btn-secondary"
                style={{ padding: '0.45rem 0.85rem', color: '#f87171', borderColor: 'rgba(239,68,68,0.3)', display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.8rem' }}
              >
                <LogOut size={14} />
                Logout
              </button>
            </div>
          )}
        </div>

      </div>
    </header>
  );
}
