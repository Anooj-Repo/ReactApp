import React, { useState, useEffect } from 'react';
import { ShieldAlert, CheckCircle2, XCircle, AlertCircle, FileText, Search, Database, RefreshCw, Eye, Award } from 'lucide-react';
import { api } from '../services/api';

export default function AdminDashboard({ currentUser }) {
  const [activeAdminTab, setActiveAdminTab] = useState('hitl');

  // HITL Queue State
  const [hitlTasks, setHitlTasks] = useState([]);
  const [selectedTask, setSelectedTask] = useState(null);
  const [reviewNotes, setReviewNotes] = useState('');
  const [overrideScore, setOverrideScore] = useState('');
  const [hitlLoading, setHitlLoading] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);

  // RAG Search State
  const [ragQuery, setRagQuery] = useState('What is the maximum daily transaction limit for retail accounts?');
  const [ragResult, setRagResult] = useState(null);
  const [ragLoading, setRagLoading] = useState(false);

  // Audit Logs State
  const [auditLogs, setAuditLogs] = useState([]);
  const [auditLoading, setAuditLoading] = useState(false);

  // Fetch HITL Queue Tasks
  const loadHitlTasks = async () => {
    setHitlLoading(true);
    try {
      const data = await api.listHitlTasks('all');
      setHitlTasks(data.tasks || []);
    } catch (err) {
      console.error('Failed to fetch HITL tasks:', err);
    } finally {
      setHitlLoading(false);
    }
  };

  // Fetch Audit Logs
  const loadAuditLogs = async () => {
    setAuditLoading(true);
    try {
      const data = await api.listAuditLogs(50);
      setAuditLogs(data.audit_logs || []);
    } catch (err) {
      console.error('Failed to fetch audit logs:', err);
    } finally {
      setAuditLoading(false);
    }
  };

  useEffect(() => {
    loadHitlTasks();
    loadAuditLogs();
  }, []);

  // Handle RAG Query
  const handleRagSearch = async (e) => {
    e.preventDefault();
    if (!ragQuery.trim()) return;
    setRagLoading(true);
    try {
      const res = await api.queryRag(ragQuery);
      setRagResult(res);
    } catch (err) {
      console.error('RAG query failed:', err);
    } finally {
      setRagLoading(false);
    }
  };

  // Submit Analyst Decision
  const handleDecision = async (decision) => {
    if (!selectedTask) return;
    setActionLoading(true);
    try {
      await api.submitHitlDecision(
        selectedTask.id,
        decision,
        reviewNotes || `Manual ${decision} decision submitted by ${currentUser?.full_name || 'Admin'}`,
        overrideScore ? parseFloat(overrideScore) : null
      );
      setSelectedTask(null);
      setReviewNotes('');
      setOverrideScore('');
      await loadHitlTasks();
      await loadAuditLogs();
    } catch (err) {
      alert(`Decision failed: ${err.message}`);
    } finally {
      setActionLoading(false);
    }
  };

  const pendingCount = hitlTasks.filter(t => t.status === 'pending').length;

  return (
    <div style={{ padding: '2rem', maxWidth: '1400px', margin: '0 auto' }}>
      
      {/* Executive Radar KPI Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1.25rem', marginBottom: '2rem' }}>
        <div className="glass-panel" style={{ padding: '1.25rem' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600 }}>TOTAL APPLICATIONS</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#fff', marginTop: '0.25rem' }}>1,482</div>
          <div style={{ fontSize: '0.75rem', color: '#34d399', marginTop: '0.25rem' }}>+12.4% vs last week</div>
        </div>

        <div className="glass-panel" style={{ padding: '1.25rem' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600 }}>AUTO-APPROVED RATE</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#00d4ff', marginTop: '0.25rem' }}>88.4%</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>Reflection Supervisor Passed</div>
        </div>

        <div className="glass-panel" style={{ padding: '1.25rem', borderColor: pendingCount > 0 ? 'rgba(245, 158, 11, 0.4)' : 'var(--border-color)' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600 }}>HITL PENDING QUEUE</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 800, color: pendingCount > 0 ? '#fbbf24' : '#fff', marginTop: '0.25rem' }}>
            {pendingCount}
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>Requires Analyst Review</div>
        </div>

        <div className="glass-panel" style={{ padding: '1.25rem' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600 }}>SYSTEM RISK AVERAGE</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#a5b4fc', marginTop: '0.25rem' }}>14.2 / 100</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>Low Risk Segment</div>
        </div>
      </div>

      {/* Admin Navigation Tabs */}
      <div style={{ display: 'flex', gap: '1rem', marginBottom: '1.5rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.75rem' }}>
        <button
          onClick={() => setActiveAdminTab('hitl')}
          style={{
            background: 'none',
            border: 'none',
            color: activeAdminTab === 'hitl' ? 'var(--secondary-accent)' : 'var(--text-muted)',
            fontWeight: 600,
            fontSize: '1rem',
            cursor: 'pointer',
            borderBottom: activeAdminTab === 'hitl' ? '2px solid var(--secondary-accent)' : '2px solid transparent',
            paddingBottom: '0.5rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
          }}
        >
          <ShieldAlert size={18} />
          HITL Decision Workbench ({pendingCount})
        </button>

        <button
          onClick={() => setActiveAdminTab('rag')}
          style={{
            background: 'none',
            border: 'none',
            color: activeAdminTab === 'rag' ? 'var(--secondary-accent)' : 'var(--text-muted)',
            fontWeight: 600,
            fontSize: '1rem',
            cursor: 'pointer',
            borderBottom: activeAdminTab === 'rag' ? '2px solid var(--secondary-accent)' : '2px solid transparent',
            paddingBottom: '0.5rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
          }}
        >
          <Database size={18} />
          RAG Policy Manager
        </button>

        <button
          onClick={() => setActiveAdminTab('audit')}
          style={{
            background: 'none',
            border: 'none',
            color: activeAdminTab === 'audit' ? 'var(--secondary-accent)' : 'var(--text-muted)',
            fontWeight: 600,
            fontSize: '1rem',
            cursor: 'pointer',
            borderBottom: activeAdminTab === 'audit' ? '2px solid var(--secondary-accent)' : '2px solid transparent',
            paddingBottom: '0.5rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
          }}
        >
          <FileText size={18} />
          Compliance Audit Logs
        </button>
      </div>

      {/* TAB 1: HITL DECISION WORKBENCH */}
      {activeAdminTab === 'hitl' && (
        <div>
          <div className="glass-panel" style={{ padding: '1.5rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
              <h3 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Human-in-the-Loop Review Queue</h3>
              <button onClick={loadHitlTasks} className="btn-secondary" style={{ fontSize: '0.75rem' }}>
                <RefreshCw size={14} /> Refresh Queue
              </button>
            </div>

            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left', color: 'var(--text-muted)' }}>
                  <th style={{ padding: '0.75rem' }}>TASK ID</th>
                  <th style={{ padding: '0.75rem' }}>TYPE</th>
                  <th style={{ padding: '0.75rem' }}>TRIGGER REASON</th>
                  <th style={{ padding: '0.75rem' }}>CONFIDENCE</th>
                  <th style={{ padding: '0.75rem' }}>RISK SCORE</th>
                  <th style={{ padding: '0.75rem' }}>STATUS</th>
                  <th style={{ padding: '0.75rem' }}>ACTION</th>
                </tr>
              </thead>
              <tbody>
                {hitlTasks.map((t) => (
                  <tr key={t.id} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                    <td style={{ padding: '0.75rem', fontFamily: 'var(--font-mono)' }}>{t.id}</td>
                    <td style={{ padding: '0.75rem' }}>
                      <span className="badge badge-info">{t.task_type}</span>
                    </td>
                    <td style={{ padding: '0.75rem', maxWidth: '300px' }}>{t.trigger_reason}</td>
                    <td style={{ padding: '0.75rem', fontWeight: 600, color: t.confidence_score < 85 ? '#fbbf24' : '#34d399' }}>
                      {t.confidence_score?.toFixed(1)}%
                    </td>
                    <td style={{ padding: '0.75rem', fontWeight: 600, color: t.risk_score >= 25 ? '#f87171' : '#34d399' }}>
                      {t.risk_score?.toFixed(1)}
                    </td>
                    <td style={{ padding: '0.75rem' }}>
                      <span className={`badge ${t.status === 'pending' ? 'badge-warning' : (t.status === 'approved' ? 'badge-success' : 'badge-danger')}`}>
                        {t.status}
                      </span>
                    </td>
                    <td style={{ padding: '0.75rem' }}>
                      <button
                        onClick={() => { setSelectedTask(t); setReviewNotes(t.review_notes || ''); }}
                        className="btn-primary"
                        style={{ fontSize: '0.75rem', padding: '0.35rem 0.75rem' }}
                      >
                        <Eye size={13} /> Inspect & Decision
                      </button>
                    </td>
                  </tr>
                ))}
                {hitlTasks.length === 0 && (
                  <tr>
                    <td colSpan="7" style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)' }}>
                      No tasks found in HITL queue.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* HITL Inspection & Decision Modal */}
          {selectedTask && (
            <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.75)', backdropFilter: 'blur(8px)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000 }}>
              <div className="glass-panel-glow" style={{ width: '650px', maxHeight: '90vh', overflowY: 'auto', padding: '2rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
                  <h3 style={{ fontSize: '1.2rem', fontWeight: 700 }}>Inspect HITL Task: {selectedTask.id}</h3>
                  <button onClick={() => setSelectedTask(null)} className="btn-secondary" style={{ padding: '0.25rem 0.5rem' }}>✕</button>
                </div>

                <div style={{ fontSize: '0.85rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  <div style={{ background: 'rgba(0,0,0,0.4)', padding: '1rem', borderRadius: '8px', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
                    <div><strong>Task Type:</strong> {selectedTask.task_type}</div>
                    <div><strong>Customer ID:</strong> {selectedTask.customer_id}</div>
                    <div><strong>OCR Confidence:</strong> <span style={{ color: '#fbbf24', fontWeight: 700 }}>{selectedTask.confidence_score}%</span></div>
                    <div><strong>Risk Score:</strong> <span style={{ color: '#f87171', fontWeight: 700 }}>{selectedTask.risk_score}</span></div>
                  </div>

                  <div>
                    <strong>Trigger Reason:</strong>
                    <p style={{ background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.3)', color: '#f87171', padding: '0.75rem', borderRadius: '6px', marginTop: '0.35rem' }}>
                      {selectedTask.trigger_reason}
                    </p>
                  </div>

                  <div>
                    <strong>Context Payload:</strong>
                    <pre style={{ background: 'rgba(0,0,0,0.5)', padding: '0.75rem', borderRadius: '6px', fontSize: '0.75rem', color: '#cbd5e1', overflowX: 'auto', marginTop: '0.35rem' }}>
                      {JSON.stringify(selectedTask.context_payload, null, 2)}
                    </pre>
                  </div>

                  {selectedTask.status === 'pending' && (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', borderTop: '1px solid var(--border-color)', paddingTop: '1rem' }}>
                      <div>
                        <label style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Analyst Review Notes (Mandatory)</label>
                        <textarea
                          rows="3"
                          value={reviewNotes}
                          onChange={(e) => setReviewNotes(e.target.value)}
                          placeholder="Provide compliance review reasoning..."
                          style={{ width: '100%', padding: '0.65rem', background: 'rgba(0,0,0,0.4)', border: '1px solid var(--border-color)', borderRadius: '6px', color: '#fff', marginTop: '0.35rem' }}
                        />
                      </div>

                      <div style={{ display: 'flex', gap: '0.75rem', justifyContent: 'flex-end' }}>
                        <button disabled={actionLoading} onClick={() => handleDecision('rejected')} className="btn-danger">
                          <XCircle size={15} /> Reject
                        </button>
                        <button disabled={actionLoading} onClick={() => handleDecision('overridden')} className="btn-warning">
                          <AlertCircle size={15} /> Override Risk
                        </button>
                        <button disabled={actionLoading} onClick={() => handleDecision('approved')} className="btn-success">
                          <CheckCircle2 size={15} /> Approve & Provision
                        </button>
                      </div>
                    </div>
                  )}

                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 2: RAG POLICY MANAGER */}
      {activeAdminTab === 'rag' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
          <div className="glass-panel" style={{ padding: '1.5rem' }}>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '1rem' }}>RAG Policy Vector Search Engine</h3>
            
            <form onSubmit={handleRagSearch} style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
              <input
                type="text"
                value={ragQuery}
                onChange={(e) => setRagQuery(e.target.value)}
                placeholder="Query policies or SOW documents..."
                style={{ flex: 1, padding: '0.65rem', background: 'rgba(0,0,0,0.4)', border: '1px solid var(--border-color)', borderRadius: '6px', color: '#fff' }}
              />
              <button type="submit" disabled={ragLoading} className="btn-primary">
                {ragLoading ? <RefreshCw className="spin" size={16} /> : <Search size={16} />}
                Search Vector Store
              </button>
            </form>

            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              Ingested Knowledge Files: <code>policy_kyc_aml.md</code>, <code>sow_onboarding.md</code>, <code>product_catalog.md</code>
            </div>
          </div>

          <div>
            {ragResult && (
              <div className="glass-panel-glow" style={{ padding: '1.5rem' }}>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--primary-accent)', marginBottom: '0.75rem' }}>Grounded Synthesized Response</h4>
                <p style={{ fontSize: '0.85rem', lineHeight: 1.6, whiteSpace: 'pre-wrap', background: 'rgba(0,0,0,0.4)', padding: '1rem', borderRadius: '8px', marginBottom: '1rem' }}>
                  {ragResult.answer}
                </p>

                <h5 style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '0.5rem' }}>Retrieved Source Chunks ({ragResult.sources?.length})</h5>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                  {ragResult.sources?.map((s, idx) => (
                    <div key={idx} style={{ background: 'rgba(255,255,255,0.05)', padding: '0.65rem', borderRadius: '6px', fontSize: '0.75rem', display: 'flex', justifyContent: 'space-between' }}>
                      <div>📄 <strong>{s.document_name}</strong> - <em>{s.section}</em></div>
                      <span className="badge badge-info">Score: {s.relevance_score?.toFixed(3)}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* TAB 3: AUDIT LOGS */}
      {activeAdminTab === 'audit' && (
        <div className="glass-panel" style={{ padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Immutable Compliance Audit Trail</h3>
            <button onClick={loadAuditLogs} className="btn-secondary" style={{ fontSize: '0.75rem' }}>
              <RefreshCw size={14} /> Refresh Logs
            </button>
          </div>

          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left', color: 'var(--text-muted)' }}>
                <th style={{ padding: '0.75rem' }}>TIMESTAMP</th>
                <th style={{ padding: '0.75rem' }}>EVENT TYPE</th>
                <th style={{ padding: '0.75rem' }}>USER ID</th>
                <th style={{ padding: '0.75rem' }}>ACTION DETAILS</th>
              </tr>
            </thead>
            <tbody>
              {auditLogs.map((l) => (
                <tr key={l.id} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                  <td style={{ padding: '0.75rem', fontFamily: 'var(--font-mono)', fontSize: '0.75rem' }}>{l.timestamp}</td>
                  <td style={{ padding: '0.75rem' }}><span className="badge badge-info">{l.event_type}</span></td>
                  <td style={{ padding: '0.75rem', fontFamily: 'var(--font-mono)' }}>{l.user_id}</td>
                  <td style={{ padding: '0.75rem', fontFamily: 'var(--font-mono)', fontSize: '0.75rem' }}>{l.action_details}</td>
                </tr>
              ))}
              {auditLogs.length === 0 && (
                <tr>
                  <td colSpan="4" style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)' }}>
                    No audit logs recorded yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}

    </div>
  );
}
