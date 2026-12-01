import { useState } from "react";
import Comment from "./Comment.jsx";

const initialComments = [
  { id: 1, author: "Sara", text: "Great explanation of components!", likes: 5, liked: false },
  { id: 2, author: "Omar", text: "Props finally make sense to me.", likes: 2, liked: false },
  { id: 3, author: "Ali", text: "Can we do a lab on useState next week?", likes: 7, liked: false },
];

export default function CommentsSection() {
  const [comments, setComments] = useState(initialComments);
  const [text, setText] = useState("");

  function handlePost(e) {
    e.preventDefault();
    if (text.trim() === "") return;
    const newComment = {
      id: Date.now(),
      author: "You",
      text: text.trim(),
      likes: 0,
      liked: false,
    };
    setComments([...comments, newComment]);
    setText("");
  }

  function toggleLike(id) {
    setComments(
      comments.map((c) =>
        c.id === id
          ? { ...c, liked: !c.liked, likes: c.liked ? c.likes - 1 : c.likes + 1 }
          : c
      )
    );
  }

  return (
    <section className="card comments">
      <h2>Comments ({comments.length})</h2>

      <form className="comment-form" onSubmit={handlePost}>
        <input
          type="text"
          placeholder="Write a comment..."
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <button type="submit" className="post-btn">
          Post
        </button>
      </form>

      <ul className="comment-list">
        {comments.map((c) => (
          <Comment key={c.id} comment={c} onLike={() => toggleLike(c.id)} />
        ))}
      </ul>
    </section>
  );
}
