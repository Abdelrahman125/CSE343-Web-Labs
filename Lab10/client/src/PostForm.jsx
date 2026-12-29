import { useState } from "react";

export default function PostForm({ onCreate }) {
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    const saved = await onCreate(title, content);
    if (saved) {
      setTitle("");
      setContent("");
    }
  }

  return (
    <form className="card" onSubmit={handleSubmit}>
      <label htmlFor="title">Title</label>
      <input id="title" value={title} onChange={(e) => setTitle(e.target.value)} required />
      <label htmlFor="content">Content</label>
      <textarea id="content" rows="3" value={content} onChange={(e) => setContent(e.target.value)} required />
      <button>Post</button>
    </form>
  );
}
