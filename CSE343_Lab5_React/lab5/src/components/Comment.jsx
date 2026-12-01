export default function Comment({ comment, onLike }) {
  const { author, text, likes, liked } = comment; // destructuring

  return (
    <li className="comment">
      <div className="avatar">{author[0].toUpperCase()}</div>
      <div className="bubble">
        <strong>{author}</strong>
        <p>{text}</p>
        <button className={liked ? "like-btn liked" : "like-btn"} onClick={onLike}>
          {liked ? "♥" : "♡"} {likes}
        </button>
      </div>
    </li>
  );
}
