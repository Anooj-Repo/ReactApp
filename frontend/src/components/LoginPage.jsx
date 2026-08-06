import React, { useState } from 'react';
import { Landmark, Lock, Mail, KeyRound, AlertCircle, Cpu, ShieldCheck, Database, GitBranch } from 'lucide-react';
import { api } from '../services/api';

export default function LoginPage({ onLoginSuccess }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await api.login(email, password);
      const user = await api.getMe();
      onLoginSuccess(user);
    } catch (err) {
      setError(err.message || 'Invalid email or password. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const fillCredentials = (role) => {
    if (role === 'admin') {
      setEmail('admin@abcbank.com');
      setPassword('AdminPassword123!');
    } else {
      setEmail('customer@abcbank.com');
      setPassword('CustomerPassword123!');
    }
    setError(null);
  };

  return (
    <div style={{
      minHeight: '100vh',
      display: 'flex',
      background: 'var(--bg-primary)',
      backgroundImage: 'radial-gradient(circle at 20% 20%, rgba(99,102,241,0.12) 0%, transparent 45%), radial-gradient(circle at 80% 80%, rgba(0,212,255,0.12) 0%, transparent 45%)',
    }}>

      {/* Left Panel — Branding */}
      <div style={{
        flex: 1,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        padding: '4rem',
        borderRight: '1px solid var(--border-color)',
        background: 'rgba(0,0,0,0.2)',
      }}>
        {/* Logo */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '3rem' }}>
          <div style={{
            width: '56px', height: '56px', borderRadius: '14px',
            background: 'linear-gradient(135deg, #00d4ff 0%, #6366f1 100%)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            boxShadow: '0 0 30px rgba(0,212,255,0.4)',
          }}>
            <Landmark size={30} color="#000" />
          </div>
          <div>
            <h1 style={{ fontSize: '1.75rem', fontWeight: 800, letterSpacing: '-0.5px' }}>ABC BANK</h1>
            <p style={{ fontSize: '0.8rem', color: 'var(--primary-accent)', fontWeight: 600, letterSpacing: '1px' }}>
              ENTERPRISE AGENTIC AI PLATFORM
            </p>
          </div>
        </div>

        <h2 style={{ fontSize: '2rem', fontWeight: 700, lineHeight: 1.3, marginBottom: '1rem', maxWidth: '420px' }}>
          Autonomous Multi-Agent Banking Engine
        </h2>
        <p style={{ color: 'var(--text-muted)', fontSize: '1rem', lineHeight: 1.7, maxWidth: '420px', marginBottom: '3rem' }}>
          Powered by LangGraph orchestration, Model Context Protocol (MCP), and RAG-grounded compliance intelligence.
        </p>

        {/* Feature Pills */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {[
            { icon: <GitBranch size={18} />, label: 'LangGraph Multi-Agent Graph Engine', desc: 'Router → Worker → Reflection → Provisioning' },
            { icon: <Cpu size={18} />, label: 'MCP HTTP/SSE Tool Server', desc: '5 core banking tools on 127.0.0.1:8001' },
            { icon: <Database size={18} />, label: 'RAG Policy Knowledge Base', desc: 'Vector search across KYC/AML, SOW, Product Catalog' },
            { icon: <ShieldCheck size={18} />, label: 'HITL Compliance Workbench', desc: 'Human escalation with immutable audit trail' },
          ].map((f, i) => (
            <div key={i} className="glass-panel" style={{ padding: '0.85rem 1.1rem', display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
              <div style={{ color: 'var(--primary-accent)' }}>{f.icon}</div>
              <div>
                <div style={{ fontSize: '0.85rem', fontWeight: 600 }}>{f.label}</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{f.desc}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Right Panel — Login Form */}
      <div style={{
        width: '480px',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        padding: '4rem 3rem',
      }}>
        <div style={{ marginBottom: '2.5rem' }}>
          <h3 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '0.5rem' }}>Sign in to your account</h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
            Enter your credentials to access the banking workbench.
          </p>
        </div>

        {/* Quick-fill Demo Buttons */}
        <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '1.5rem' }}>
          <button
            type="button"
            onClick={() => fillCredentials('admin')}
            className="btn-secondary"
            style={{ flex: 1, justifyContent: 'center', fontSize: '0.8rem' }}
          >
            Use Admin Demo
          </button>
          <button
            type="button"
            onClick={() => fillCredentials('customer')}
            className="btn-secondary"
            style={{ flex: 1, justifyContent: 'center', fontSize: '0.8rem' }}
          >
            Use Customer Demo
          </button>
        </div>

        {/* Divider */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.5rem' }}>
          <div style={{ flex: 1, height: '1px', background: 'var(--border-color)' }} />
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>or enter manually</span>
          <div style={{ flex: 1, height: '1px', background: 'var(--border-color)' }} />
        </div>

        {/* Error Alert */}
        {error && (
          <div style={{
            background: 'rgba(239,68,68,0.12)', border: '1px solid rgba(239,68,68,0.35)',
            color: '#f87171', padding: '0.75rem 1rem', borderRadius: '8px',
            fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1.25rem',
          }}>
            <AlertCircle size={16} /> {error}
          </div>
        )}

        {/* Login Form */}
        <form onSubmit={handleLogin} style={{ display: 'flex', flexDirection: 'column', gap: '1.1rem' }}>
          <div>
            <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block', marginBottom: '0.4rem', fontWeight: 500 }}>
              Email Address
            </label>
            <div style={{ position: 'relative' }}>
              <Mail size={16} color="var(--text-dark)" style={{ position: 'absolute', left: '0.85rem', top: '50%', transform: 'translateY(-50%)' }} />
              <input
                id="login-email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@abcbank.com"
                required
                style={{
                  width: '100%', padding: '0.75rem 0.85rem 0.75rem 2.5rem',
                  background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border-color)',
                  borderRadius: '8px', color: '#fff', fontSize: '0.9rem',
                  transition: 'border-color 0.2s',
                }}
                onFocus={e => e.target.style.borderColor = 'var(--primary-accent)'}
                onBlur={e => e.target.style.borderColor = 'var(--border-color)'}
              />
            </div>
          </div>

          <div>
            <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block', marginBottom: '0.4rem', fontWeight: 500 }}>
              Password
            </label>
            <div style={{ position: 'relative' }}>
              <KeyRound size={16} color="var(--text-dark)" style={{ position: 'absolute', left: '0.85rem', top: '50%', transform: 'translateY(-50%)' }} />
              <input
                id="login-password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••••••"
                required
                style={{
                  width: '100%', padding: '0.75rem 0.85rem 0.75rem 2.5rem',
                  background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border-color)',
                  borderRadius: '8px', color: '#fff', fontSize: '0.9rem',
                  transition: 'border-color 0.2s',
                }}
                onFocus={e => e.target.style.borderColor = 'var(--primary-accent)'}
                onBlur={e => e.target.style.borderColor = 'var(--border-color)'}
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="btn-primary"
            style={{ justifyContent: 'center', padding: '0.85rem', fontSize: '0.95rem', marginTop: '0.5rem' }}
          >
            <Lock size={16} />
            {loading ? 'Authenticating...' : 'Sign In'}
          </button>
        </form>

        {/* Credential Reference */}
        <div className="glass-panel" style={{ padding: '1rem', marginTop: '1.75rem', fontSize: '0.78rem' }}>
          <div style={{ color: 'var(--text-muted)', fontWeight: 600, marginBottom: '0.5rem', fontSize: '0.72rem', letterSpacing: '0.5px' }}>
            DEMO CREDENTIALS
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Admin / Analyst</span>
              <span><code style={{ color: '#a5b4fc' }}>admin@abcbank.com</code> · <code style={{ color: '#a5b4fc' }}>AdminPassword123!</code></span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Customer</span>
              <span><code style={{ color: '#67e8f9' }}>customer@abcbank.com</code> · <code style={{ color: '#67e8f9' }}>CustomerPassword123!</code></span>
            </div>
          </div>
        </div>

        <p style={{ fontSize: '0.72rem', color: 'var(--text-dark)', textAlign: 'center', marginTop: '1.5rem' }}>
          ABC Bank Enterprise Agentic AI Platform © 2026
        </p>
      </div>
    </div>
  );
}
