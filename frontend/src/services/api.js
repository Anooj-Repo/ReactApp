const BASE_URL = '/api/v1';

let authToken = localStorage.getItem('abc_auth_token') || '';

export const setAuthToken = (token) => {
  authToken = token;
  if (token) {
    localStorage.setItem('abc_auth_token', token);
  } else {
    localStorage.removeItem('abc_auth_token');
  }
};

export const getAuthToken = () => authToken;

const customFetch = async (endpoint, options = {}) => {
  const headers = {
    'Content-Type': 'application/json',
    ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
    ...options.headers,
  };

  const response = await fetch(`${BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(errorData.detail || 'API request failed');
  }

  return response.json();
};

export const api = {
  // Auth APIs
  login: async (email, password) => {
    const res = await customFetch('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    setAuthToken(res.access_token);
    return res;
  },
  getMe: () => customFetch('/auth/me'),

  // Multi-Agent Execution APIs
  submitOnboarding: (data) =>
    customFetch('/agents/onboard', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  submitFraudCheck: (data) =>
    customFetch('/agents/fraud-check', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  // HITL Operations APIs
  listHitlTasks: (status = 'pending', taskType = '') => {
    const query = new URLSearchParams();
    if (status) query.append('status', status);
    if (taskType) query.append('task_type', taskType);
    return customFetch(`/hitl/tasks?${query.toString()}`);
  },

  getHitlTaskDetails: (taskId) => customFetch(`/hitl/tasks/${taskId}`),

  submitHitlDecision: (taskId, decision, reviewNotes, overrideRiskScore = null) =>
    customFetch(`/hitl/tasks/${taskId}/decision`, {
      method: 'POST',
      body: JSON.stringify({
        decision,
        review_notes: reviewNotes,
        override_risk_score: overrideRiskScore,
      }),
    }),

  // Audit Logs API
  listAuditLogs: (limit = 50) => customFetch(`/audit/logs?limit=${limit}`),

  // RAG Query API
  queryRag: (query, docTypeFilter = null) =>
    customFetch('/rag/query', {
      method: 'POST',
      body: JSON.stringify({ query, doc_type_filter: docTypeFilter }),
    }),
};
