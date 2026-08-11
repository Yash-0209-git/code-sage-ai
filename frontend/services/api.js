const API_BASE_URL = "http://localhost:8000/api/v1";

class ApiService {
  static getAuthHeader() {
    const token = localStorage.getItem("token");
    return token ? { Authorization: `Bearer ${token}` } : {};
  }

  static async request(endpoint, options = {}) {
    const headers = {
      "Content-Type": "application/json",
      ...this.getAuthHeader(),
      ...options.headers,
    };

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers,
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || `HTTP Error ${response.status}`);
    }

    return response.json();
  }

  // Upload Project ZIP
  static async uploadZipProject(file) {
    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(`${API_BASE_URL}/projects/upload-zip`, {
      method: "POST",
      headers: {
        ...this.getAuthHeader(),
      },
      body: formData,
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || `Upload Error ${response.status}`);
    }

    return response.json();
  }

  // Debug Question
  static debugProject(projectId, question) {
    return this.request(`/projects/${projectId}/debug`, {
      method: "POST",
      body: JSON.stringify({ question }),
    });
  }

  // Auth APIs
  static register(data) { return this.request("/auth/register", { method: "POST", body: JSON.stringify(data) }); }
  static login(data) {
    const formData = new URLSearchParams();
    formData.append("username", data.username);
    formData.append("password", data.password);
    return fetch(`${API_BASE_URL}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: formData,
    }).then(res => res.json());
  }
  static getMe() { return this.request("/auth/me"); }

  // Projects & Repositories
  static getProjects() { return this.request("/projects"); }
  static createProject(data) { return this.request("/projects", { method: "POST", body: JSON.stringify(data) }); }
  static addRepository(data) { return this.request("/projects/repositories", { method: "POST", body: JSON.stringify(data) }); }
  static indexRepository(repoId) { return this.request(`/projects/repositories/${repoId}/index`, { method: "POST" }); }
  static scanRepository(repoId) { return this.request(`/projects/repositories/${repoId}/scan`, { method: "POST" }); }

  // Reviews & AI Agents
  static scanSnippet(data) { return this.request("/reviews/scan-snippet", { method: "POST", body: JSON.stringify(data) }); }
  static runAiReview(data) { return this.request("/reviews/ai-review", { method: "POST", body: JSON.stringify(data) }); }

  // Chat, Docs, Reports & Analytics
  static queryChat(data) { return this.request("/chat/query", { method: "POST", body: JSON.stringify(data) }); }
  static generateDocs(data) { return this.request("/documentation/generate", { method: "POST", body: JSON.stringify(data) }); }
  static exportReport(data) { return this.request("/reports/export", { method: "POST", body: JSON.stringify(data) }); }
  static getAnalytics(projectId) { return this.request(`/analytics/projects/${projectId}`); }
}

window.ApiService = ApiService;
