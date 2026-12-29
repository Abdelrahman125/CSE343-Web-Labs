import { useEffect, useState } from "react";
import { getPosts, createPost, addComment, deletePost } from "./api.js";
import PostForm from "./PostForm.jsx";
import Post from "./Post.jsx";

export default function App() {
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadPosts() {
    try {
      const data = await getPosts();
      setPosts(data.reverse()); // newest first
      setError("");
    } catch (err) {
      setError(err.message);
    }
    setLoading(false);
  }

  // load the posts once, when the page opens
  useEffect(() => {
    loadPosts();
  }, []);

  // run an API call, then reload the list. Returns true if it worked
  async function run(apiCall) {
    try {
      await apiCall;
      await loadPosts();
      return true;
    } catch (err) {
      setError(err.message);
      return false;
    }
  }

  return (
    <main>
      <h1>Mini Twitter</h1>
      <PostForm onCreate={(title, content) => run(createPost(title, content))} />

      {error && <p className="error">{error}</p>}
      {loading && <p>Loading...</p>}
      {!loading && !error && posts.length === 0 && <p>No posts yet.</p>}

      {posts.map((post) => (
        <Post
          key={post._id}
          post={post}
          onComment={(text) => run(addComment(post._id, text))}
          onDelete={() => run(deletePost(post._id))}
        />
      ))}
    </main>
  );
}
