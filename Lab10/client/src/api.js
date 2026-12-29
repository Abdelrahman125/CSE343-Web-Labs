// backend address, set when the app is built
const API = import.meta.env.VITE_API_URL || "http://localhost:5000";

async function request(path, options) {
  const res = await fetch(`${API}${path}`, options);
  if (!res.ok) throw new Error(`Request failed (${res.status})`);
  return res;
}

function sendJson(path, body) {
  return request(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export async function getPosts() {
  const res = await request("/posts");
  return res.json();
}

export const createPost = (title, content) => sendJson("/posts", { title, content });
export const addComment = (id, text) => sendJson(`/posts/${id}/comments`, { text });
export const deletePost = (id) => request(`/posts/${id}`, { method: "DELETE" });
