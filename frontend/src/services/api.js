import axios from "axios";

const api = axios.create({ baseURL: "/api", timeout: 30000 });

// Rubrics
export const getRubrics   = ()       => api.get("/rubrics/");
export const getRubric    = (id)     => api.get(`/rubrics/${id}`);
export const createRubric = (data)   => api.post("/rubrics/", data);
export const deleteRubric = (id)     => api.delete(`/rubrics/${id}`);

// Grading
export const gradeAnswer     = (data) => api.post("/grade/answer", data);
export const gradeSubmission = (data) => api.post("/grade/submission", data);

// Submissions
export const getSubmissions = (rubric_id) =>
  api.get("/submissions/", { params: rubric_id ? { rubric_id } : {} });
export const getSubmission  = (id)        => api.get(`/submissions/${id}`);
export const exportCsv      = (rubric_id) =>
  `/api/submissions/export${rubric_id ? `?rubric_id=${rubric_id}` : ""}`;
