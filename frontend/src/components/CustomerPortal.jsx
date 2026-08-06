import React, { useState } from 'react';
import { UserCheck, ShieldAlert, Cpu, ArrowRight, CheckCircle2, AlertTriangle, FileText, Database, CreditCard, RefreshCw } from 'lucide-react';
import { api } from '../services/api';

export default function CustomerPortal() {
  const [activeSubTab, setActiveSubTab] = useState('onboarding');

  // Onboarding Form State
  const [onboardForm, setOnboardForm] = useState({
    customer_name: 'John Enterprise Doe',
    document_type: 'passport',
    document_number: 'P123456789',
    ssn_tax_id: '999-00-1111',
    dob: '1990-05-15',
  });

  const [onboardLoading, setOnboardLoading] = useState(false);
  const [onboardResult, setOnboardResult] = useState(null);
  const [onboardError, setOnboardError] = useState(null);

  // Fraud Form State
  const [fraudForm, setFraudForm] = useState({
    customer_id: 'CUST-1001',
    amount: 150.00,
    currency: 'USD',
    merchant_name: 'Starbucks Store #102',
    location: 'Springfield, USA',
    ip_address: '192.168.1.1',
    device_fingerprint: 'DEV-APPLE-IPHONE15',
  });

  const [fraudLoading, setFraudLoading] = useState(false);
  const [fraudResult, setFraudResult] = useState(null);
  const [fraudError, setFraudError] = useState(null);

  // Presets
  const applyOnboardPreset = (type) => {
    if (type === 'clean') {
      setOnboardForm({
        customer_name: 'John Enterprise Doe',
        document_type: 'passport',
        document_number: 'P123456789',
        ssn_tax_id: '999-00-1111',
        dob: '1990-05-15',
      });
    } else {
      setOnboardForm({
        customer_name: 'Alice Low-OCR',
        document_type: 'passport',
        document_number: 'P99988811100', // Ends with 00 to trigger low OCR HITL
        ssn_tax_id: '888-77-6666',
        dob: '1995-08-20',
      });
    }
  };

  const applyFraudPreset = (type) => {
    if (type === 'clean') {
      setFraudForm({
        customer_id: 'CUST-1001',
        amount: 150.00,
        currency: 'USD',
        merchant_name: 'Starbucks Store #102',
        location: 'Springfield, USA',
        ip_address: '192.168.1.1',
        device_fingerprint: 'DEV-APPLE-IPHONE15',
      });
    } else {
      setFraudForm({
        customer_id: 'CUST-1001',
        amount: 9500.00,
        currency: 'USD',
        merchant_name: 'Crypto Exchange',
        location: 'London, UK',
        ip_address: '41.203.77.12',
        device_fingerprint: 'DEV-UNKNOWN-LINUX',
      });
    }
  };

  const handleOnboardSubmit = async (e) => {
    e.preventDefault();
    setOnboardLoading(true);
    setOnboardError(null);
    setOnboardResult(null);

    try {
      const res = await api.submitOnboarding(onboardForm);
      setOnboardResult(res);
    } catch (err) {
      setOnboardError(err.message);
    } finally {
      setOnboardLoading(false);
    }
  };

  const handleFraudSubmit = async (e) => {
    e.preventDefault();
    setFraudLoading(true);
    setFraudError(null);
    setFraudResult(null);

    try {
      const res = await api.submitFraudCheck(fraudForm);
      setFraudResult(res);
    } catch (err) {
      setFraudError(err.message);
    } finally {
      setFraudLoading(false);
    }
  };

  return (
    <div style={{ padding: '2rem', maxWidth: '1400px', margin: '0 auto' }}>
      
      {/* Sub Tabs */}
      <div style={{ display: 'flex', gap: '1rem', marginBottom: '1.5rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.75rem' }}>
        <button
          onClick={() => setActiveSubTab('onboarding')}
          style={{
            background: 'none',
            border: 'none',
            color: activeSubTab === 'onboarding' ? 'var(--primary-accent)' : 'var(--text-muted)',
            fontWeight: 600,
            fontSize: '1rem',
            cursor: 'pointer',
            borderBottom: activeSubTab === 'onboarding' ? '2px solid var(--primary-accent)' : '2px solid transparent',
            paddingBottom: '0.5rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
          }}
        >
          <UserCheck size={18} />
          AI Customer Onboarding
        </button>

        <button
          onClick={() => setActiveSubTab('fraud')}
          style={{
            background: 'none',
            border: 'none',
            color: activeSubTab === 'fraud' ? 'var(--primary-accent)' : 'var(--text-muted)',
            fontWeight: 600,
            fontSize: '1rem',
            cursor: 'pointer',
            borderBottom: activeSubTab === 'fraud' ? '2px solid var(--primary-accent)' : '2px solid transparent',
            paddingBottom: '0.5rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
          }}
        >
          <ShieldAlert size={18} />
          Real-Time Fraud Intelligence
        </button>
      </div>

      {/* SUB-TAB 1: ONBOARDING */}
      {activeSubTab === 'onboarding' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
          
          {/* Left Form Panel */}
          <div className="glass-panel" style={{ padding: '1.5rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
              <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Customer Onboarding Application</h2>
              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <button onClick={() => applyOnboardPreset('clean')} className="btn-secondary" style={{ fontSize: '0.75rem', padding: '0.3rem 0.6rem' }}>
                  Auto-Approve Preset
                </button>
                <button onClick={() => applyOnboardPreset('hitl')} className="btn-secondary" style={{ fontSize: '0.75rem', padding: '0.3rem 0.6rem' }}>
                  HITL Trigger Preset
                </button>
              </div>
            </div>

            <form onSubmit={handleOnboardSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div>
                <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block', marginBottom: '0.35rem' }}>Full Legal Name</label>
                <input
                  type="text"
                  value={onboardForm.customer_name}
                  onChange={(e) => setOnboardForm({ ...onboardForm, customer_name: e.target.value })}
                  style={{ width: '100%', padding: '0.65rem', background: 'rgba(0,0,0,0.4)', border: '1px solid var(--border-color)', borderRadius: '6px', color: '#fff' }}
                  required
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div>
                  <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block', marginBottom: '0.35rem' }}>Document Type</label>
                  <select
                    value={onboardForm.document_type}
                    onChange={(e) => setOnboardForm({ ...onboardForm, document_type: e.target.value })}
                    style={{ width: '100%', padding: '0.65rem', background: 'rgba(0,0,0,0.4)', border: '1px solid var(--border-color)', borderRadius: '6px', color: '#fff' }}
                  >
                    <option value="passport">Passport</option>
                    <option value="driver_license">Driver's License</option>
                    <option value="national_id">National ID</option>
                  </select>
                </div>

                <div>
                  <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block', marginBottom: '0.35rem' }}>Document Number</label>
                  <input
                    type="text"
                    value={onboardForm.document_number}
                    onChange={(e) => setOnboardForm({ ...onboardForm, document_number: e.target.value })}
                    style={{ width: '100%', padding: '0.65rem', background: 'rgba(0,0,0,0.4)', border: '1px solid var(--border-color)', borderRadius: '6px', color: '#fff' }}
                    required
                  />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div>
                  <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block', marginBottom: '0.35rem' }}>SSN / Tax ID</label>
                  <input
                    type="text"
                    value={onboardForm.ssn_tax_id}
                    onChange={(e) => setOnboardForm({ ...onboardForm, ssn_tax_id: e.target.value })}
                    style={{ width: '100%', padding: '0.65rem', background: 'rgba(0,0,0,0.4)', border: '1px solid var(--border-color)', borderRadius: '6px', color: '#fff' }}
                    required
                  />
                </div>

                <div>
                  <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block', marginBottom: '0.35rem' }}>Date of Birth</label>
                  <input
                    type="date"
                    value={onboardForm.dob}
                    onChange={(e) => setOnboardForm({ ...onboardForm, dob: e.target.value })}
                    style={{ width: '100%', padding: '0.65rem', background: 'rgba(0,0,0,0.4)', border: '1px solid var(--border-color)', borderRadius: '6px', color: '#fff' }}
                    required
                  />
                </div>
              </div>

              <button type="submit" disabled={onboardLoading} className="btn-primary" style={{ marginTop: '0.5rem', justifyContent: 'center' }}>
                {onboardLoading ? <RefreshCw className="spin" size={16} /> : <Cpu size={16} />}
                {onboardLoading ? 'Executing Multi-Agent Workflow...' : 'Submit Application via LangGraph Agent'}
              </button>
            </form>
          </div>

          {/* Right Results Panel */}
          <div>
            {onboardError && (
              <div className="glass-panel" style={{ padding: '1.25rem', borderColor: 'var(--danger)', color: '#f87171' }}>
                <AlertTriangle size={20} />
                <p style={{ marginTop: '0.5rem' }}>{onboardError}</p>
              </div>
            )}

            {onboardResult && (
              <div className="glass-panel-glow" style={{ padding: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                  <h3 style={{ fontSize: '1rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <CheckCircle2 color="#10b981" size={20} />
                    Agent Execution Result
                  </h3>
                  <span className={`badge ${onboardResult.final_state?.reflection_passed ? 'badge-success' : 'badge-warning'}`}>
                    {onboardResult.final_state?.reflection_passed ? 'Auto-Approved' : 'HITL Escalated'}
                  </span>
                </div>

                <div style={{ fontSize: '0.85rem', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                  <div style={{ background: 'rgba(0,0,0,0.3)', padding: '0.75rem', borderRadius: '6px' }}>
                    <div style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>APPLICATION ID</div>
                    <div style={{ fontFamily: 'var(--font-mono)', fontWeight: 600 }}>{onboardResult.application_id}</div>
                  </div>

                  {/* Core Account Provisioned Banner */}
                  {onboardResult.final_state?.account_details && (
                    <div style={{ background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(0, 212, 255, 0.15) 100%)', border: '1px solid rgba(16, 185, 129, 0.4)', borderRadius: '8px', padding: '1rem' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#34d399', fontWeight: 700, marginBottom: '0.5rem' }}>
                        <CreditCard size={18} /> Core Banking Account Provisioned
                      </div>
                      <div style={{ fontSize: '0.8rem', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                        <div>Account Number: <strong style={{ fontFamily: 'var(--font-mono)' }}>{onboardResult.final_state.account_details.account_number}</strong></div>
                        <div>Routing Number: <strong style={{ fontFamily: 'var(--font-mono)' }}>{onboardResult.final_state.account_details.routing_number}</strong></div>
                        <div>Initial Balance: <strong style={{ color: '#34d399' }}>${onboardResult.final_state.account_details.balance}</strong></div>
                        <div>Product: <strong>{onboardResult.final_state.recommended_product}</strong></div>
                      </div>
                    </div>
                  )}

                  {/* Agent Step Execution Path */}
                  <div>
                    <div style={{ color: 'var(--text-muted)', fontSize: '0.75rem', marginBottom: '0.35rem' }}>GRAPH STEP EXECUTION TRAIL</div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', flexWrap: 'wrap', fontSize: '0.75rem', fontFamily: 'var(--font-mono)' }}>
                      <span className="badge badge-info">ROUTER</span>
                      <ArrowRight size={12} />
                      <span className="badge badge-info">ONBOARDING_WORKER</span>
                      <ArrowRight size={12} />
                      <span className="badge badge-info">REFLECTION_SUPERVISOR</span>
                      <ArrowRight size={12} />
                      {onboardResult.final_state?.reflection_passed ? (
                        <span className="badge badge-success">ACCOUNT_PROVISIONING</span>
                      ) : (
                        <span className="badge badge-warning">HITL_ESCALATION</span>
                      )}
                    </div>
                  </div>

                  {/* Multi-Agent Reasoning Trace */}
                  <div>
                    <div style={{ color: 'var(--text-muted)', fontSize: '0.75rem', marginBottom: '0.35rem' }}>MULTI-AGENT REASONING TRACE</div>
                    <pre style={{ background: 'rgba(0,0,0,0.5)', padding: '0.75rem', borderRadius: '6px', fontSize: '0.75rem', color: '#cbd5e1', overflowX: 'auto', whiteSpace: 'pre-wrap', maxHeight: '180px' }}>
                      {onboardResult.final_state?.messages?.map(m => `[${m.sender?.toUpperCase()}]: ${m.content}`).join('\n')}
                    </pre>
                  </div>

                </div>
              </div>
            )}

            {!onboardResult && !onboardError && (
              <div className="glass-panel" style={{ padding: '3rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                <Cpu size={36} color="var(--primary-accent)" style={{ marginBottom: '1rem' }} />
                <h3 style={{ fontSize: '1rem', fontWeight: 600, color: '#fff' }}>Autonomous Agent Ready</h3>
                <p style={{ fontSize: '0.85rem', marginTop: '0.5rem' }}>Fill out the application form or select a preset to trigger the LangGraph multi-agent flow.</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* SUB-TAB 2: FRAUD DETECTION */}
      {activeSubTab === 'fraud' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
          
          <div className="glass-panel" style={{ padding: '1.5rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
              <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Real-Time Transaction Fraud Check</h2>
              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <button onClick={() => applyFraudPreset('clean')} className="btn-secondary" style={{ fontSize: '0.75rem', padding: '0.3rem 0.6rem' }}>
                  Clean Purchase
                </button>
                <button onClick={() => applyFraudPreset('fraud')} className="btn-secondary" style={{ fontSize: '0.75rem', padding: '0.3rem 0.6rem' }}>
                  High-Risk Anomaly
                </button>
              </div>
            </div>

            <form onSubmit={handleFraudSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div>
                  <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block', marginBottom: '0.35rem' }}>Transaction Amount ($)</label>
                  <input
                    type="number"
                    step="0.01"
                    value={fraudForm.amount}
                    onChange={(e) => setFraudForm({ ...fraudForm, amount: parseFloat(e.target.value) })}
                    style={{ width: '100%', padding: '0.65rem', background: 'rgba(0,0,0,0.4)', border: '1px solid var(--border-color)', borderRadius: '6px', color: '#fff' }}
                    required
                  />
                </div>

                <div>
                  <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block', marginBottom: '0.35rem' }}>Merchant Name</label>
                  <input
                    type="text"
                    value={fraudForm.merchant_name}
                    onChange={(e) => setFraudForm({ ...fraudForm, merchant_name: e.target.value })}
                    style={{ width: '100%', padding: '0.65rem', background: 'rgba(0,0,0,0.4)', border: '1px solid var(--border-color)', borderRadius: '6px', color: '#fff' }}
                    required
                  />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div>
                  <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block', marginBottom: '0.35rem' }}>Location / Geo-IP</label>
                  <input
                    type="text"
                    value={fraudForm.location}
                    onChange={(e) => setFraudForm({ ...fraudForm, location: e.target.value })}
                    style={{ width: '100%', padding: '0.65rem', background: 'rgba(0,0,0,0.4)', border: '1px solid var(--border-color)', borderRadius: '6px', color: '#fff' }}
                    required
                  />
                </div>

                <div>
                  <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block', marginBottom: '0.35rem' }}>IP Address</label>
                  <input
                    type="text"
                    value={fraudForm.ip_address}
                    onChange={(e) => setFraudForm({ ...fraudForm, ip_address: e.target.value })}
                    style={{ width: '100%', padding: '0.65rem', background: 'rgba(0,0,0,0.4)', border: '1px solid var(--border-color)', borderRadius: '6px', color: '#fff' }}
                    required
                  />
                </div>
              </div>

              <button type="submit" disabled={fraudLoading} className="btn-primary" style={{ marginTop: '0.5rem', justifyContent: 'center' }}>
                {fraudLoading ? <RefreshCw className="spin" size={16} /> : <ShieldAlert size={16} />}
                {fraudLoading ? 'Analyzing Signals...' : 'Analyze Transaction via Fraud Agent'}
              </button>
            </form>
          </div>

          <div>
            {fraudError && (
              <div className="glass-panel" style={{ padding: '1.25rem', borderColor: 'var(--danger)', color: '#f87171' }}>
                <AlertTriangle size={20} />
                <p style={{ marginTop: '0.5rem' }}>{fraudError}</p>
              </div>
            )}

            {fraudResult && (
              <div className="glass-panel-glow" style={{ padding: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                  <h3 style={{ fontSize: '1rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <ShieldAlert color={fraudResult.final_state?.risk_score >= 50 ? '#ef4444' : '#10b981'} size={20} />
                    Fraud Intelligence Verdict
                  </h3>
                  <span className={`badge ${fraudResult.final_state?.risk_score >= 50 ? 'badge-danger' : 'badge-success'}`}>
                    {fraudResult.final_state?.fraud_verdict || 'CLEAN'}
                  </span>
                </div>

                <div style={{ fontSize: '0.85rem', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                    <div style={{ background: 'rgba(0,0,0,0.3)', padding: '0.75rem', borderRadius: '6px' }}>
                      <div style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>RISK SCORE</div>
                      <div style={{ fontSize: '1.25rem', fontWeight: 800, color: fraudResult.final_state?.risk_score >= 50 ? '#ef4444' : '#10b981' }}>
                        {fraudResult.final_state?.risk_score?.toFixed(1)} / 100
                      </div>
                    </div>

                    <div style={{ background: 'rgba(0,0,0,0.3)', padding: '0.75rem', borderRadius: '6px' }}>
                      <div style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>STATUS</div>
                      <div style={{ fontSize: '1rem', fontWeight: 700, color: '#fff' }}>
                        {fraudResult.status?.toUpperCase()}
                      </div>
                    </div>
                  </div>

                  <div>
                    <div style={{ color: 'var(--text-muted)', fontSize: '0.75rem', marginBottom: '0.35rem' }}>FRAUD WORKER REASONING</div>
                    <pre style={{ background: 'rgba(0,0,0,0.5)', padding: '0.75rem', borderRadius: '6px', fontSize: '0.75rem', color: '#cbd5e1', overflowX: 'auto', whiteSpace: 'pre-wrap' }}>
                      {fraudResult.final_state?.messages?.map(m => `[${m.sender?.toUpperCase()}]: ${m.content}`).join('\n')}
                    </pre>
                  </div>
                </div>
              </div>
            )}

            {!fraudResult && !fraudError && (
              <div className="glass-panel" style={{ padding: '3rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                <ShieldAlert size={36} color="var(--primary-accent)" style={{ marginBottom: '1rem' }} />
                <h3 style={{ fontSize: '1rem', fontWeight: 600, color: '#fff' }}>Fraud Intelligence Agent Ready</h3>
                <p style={{ fontSize: '0.85rem', marginTop: '0.5rem' }}>Simulate transactions to evaluate Geo-IP velocity, VPN proxies, and device trust scores.</p>
              </div>
            )}
          </div>

        </div>
      )}

    </div>
  );
}
