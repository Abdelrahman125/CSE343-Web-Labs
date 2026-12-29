require("dotenv").config();

const mongoose = require("mongoose");
const app = require("./app");

// both values come from environment variables (.env, Docker Compose or Railway)
const PORT = process.env.PORT || 5000;
const MONGO_URI = process.env.MONGO_URI || "mongodb://127.0.0.1:27017/lab10";

// 0.0.0.0 = accept requests from outside the container
app.listen(PORT, "0.0.0.0", () => {
    console.log(`Server listening on port ${PORT}`);
});

mongoose.connect(MONGO_URI)
    .then(() => console.log("Connected to MongoDB"))
    .catch((err) => {
        console.error("Could not connect to MongoDB:", err.message);
        process.exit(1);
    });
