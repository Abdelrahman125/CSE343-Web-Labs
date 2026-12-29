const express = require("express");
const mongoose = require("mongoose");
const cors = require("cors");

const app = express();

app.use(express.json());

// allow the React frontend (CLIENT_URL) to call this API
app.use(cors({ origin: process.env.CLIENT_URL }));

// serve the front-end page (public/posts.html)
app.use(express.static("public"));


// ===== MODELS =====

const commentSchema = new mongoose.Schema({
    text: { type: String, required: true }
});

const postSchema = new mongoose.Schema({
    title: { type: String, required: true },
    content: { type: String, required: true },
    comments: [commentSchema]
}, { timestamps: true });

const Post = mongoose.model("Post", postSchema);


// helper: find a post by id, or send 404
async function findPostOr404(req, res) {
    const id = req.params.id;

    if (!mongoose.Types.ObjectId.isValid(id)) {
        res.status(404).send("Post not found");
        return null;
    }

    const post = await Post.findById(id);

    if (!post) {
        res.status(404).send("Post not found");
        return null;
    }

    return post;
}


// Home page
app.get("/", (req, res) => {
    res.send("Mini Twitter API is working!");
});


// HEALTH CHECK (used by the CI test and by Railway)
app.get("/api/health", (req, res) => {
    res.json({ status: "ok" });
});


// CREATE A POST
app.post("/posts", async (req, res) => {
    try {
        const post = await Post.create({
            title: req.body.title,
            content: req.body.content
        });

        res.status(201).json(post);
    } catch (err) {
        res.status(400).json({ error: err.message });
    }
});


// GET ALL POSTS
app.get("/posts", async (req, res) => {
    const posts = await Post.find();
    res.json(posts);
});


// GET ONE POST
app.get("/posts/:id", async (req, res) => {
    const post = await findPostOr404(req, res);
    if (!post) return;

    res.json(post);
});


// EDIT A POST
app.put("/posts/:id", async (req, res) => {
    const post = await findPostOr404(req, res);
    if (!post) return;

    try {
        post.title = req.body.title;
        post.content = req.body.content;
        await post.save();

        res.json(post);
    } catch (err) {
        res.status(400).json({ error: err.message });
    }
});


// DELETE A POST
app.delete("/posts/:id", async (req, res) => {
    const post = await findPostOr404(req, res);
    if (!post) return;

    await post.deleteOne();

    res.send("Post deleted");
});


// ADD A COMMENT
app.post("/posts/:id/comments", async (req, res) => {
    const post = await findPostOr404(req, res);
    if (!post) return;

    try {
        post.comments.push({ text: req.body.text });
        await post.save();

        const comment = post.comments[post.comments.length - 1];
        res.status(201).json(comment);
    } catch (err) {
        res.status(400).json({ error: err.message });
    }
});


// GET COMMENTS OF A POST
app.get("/posts/:id/comments", async (req, res) => {
    const post = await findPostOr404(req, res);
    if (!post) return;

    res.json(post.comments);
});


// server.js starts the app, app.test.js tests it
module.exports = app;
