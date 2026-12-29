import { useState } from "react";

export default function Post({ post, onComment, onDelete }) {
  const [text, setText] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    const saved = await onComment(text);
    if (saved) setText("");
  }

  return (
    <article className="card">
      <h2>{post.title}</h2>
      <p>{post.content}</p>

      {post.comments.map((comment) => (
        <p className="comment" key={comment._id}>{comment.text}</p>
      ))}

      <form className="row" onSubmit={handleSubmit}>
        <input
          aria-label="Comment"
          placeholder="Write a comment..."
          value={text}
          onChange={(e) => setText(e.target.value)}
          required
        />
        <button>Comment</button>
        <button type="button" className="delete" onClick={onDelete}>Delete</button>
      </form>
    </article>
  );
}
