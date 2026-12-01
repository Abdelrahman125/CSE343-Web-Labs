"use strict";
// ===== Class that owns the data (ES6 class + getters) =====
class TodoStore {
    constructor(storageKey) {
        this.storageKey = storageKey;
        this.todos = [];
        this.nextId = 1;
        this.load();
    }
    get all() {
        return [...this.todos]; // spread -> return a copy, never the original array
    }
    get activeCount() {
        return this.todos.filter((t) => !t.completed).length;
    }
    add(text) {
        this.todos.push({ id: this.nextId++, text, completed: false });
        this.save();
    }
    toggle(id) {
        this.todos = this.todos.map((t) => t.id === id ? { ...t, completed: !t.completed } : t);
        this.save();
    }
    edit(id, text) {
        this.todos = this.todos.map((t) => (t.id === id ? { ...t, text } : t));
        this.save();
    }
    remove(id) {
        this.todos = this.todos.filter((t) => t.id !== id);
        this.save();
    }
    clearCompleted() {
        this.todos = this.todos.filter((t) => !t.completed);
        this.save();
    }
    clearAll() {
        this.todos = [];
        this.save();
    }
    filtered(filter) {
        switch (filter) {
            case "active":
                return this.todos.filter((t) => !t.completed);
            case "completed":
                return this.todos.filter((t) => t.completed);
            default:
                return this.all;
        }
    }
    save() {
        localStorage.setItem(this.storageKey, JSON.stringify(this.todos));
    }
    load() {
        const raw = localStorage.getItem(this.storageKey);
        if (!raw)
            return;
        try {
            const parsed = JSON.parse(raw);
            this.todos = parsed;
            // continue ids after the biggest saved id
            this.nextId = Math.max(0, ...parsed.map((t) => t.id)) + 1;
        }
        catch {
            this.todos = [];
        }
    }
}
// ===== DOM elements =====
const form = document.getElementById("todo-form");
const input = document.getElementById("todo-input");
const list = document.getElementById("todo-list");
const counter = document.getElementById("counter");
const filterButtons = document.querySelectorAll(".filter-btn");
const clearCompletedBtn = document.getElementById("clear-completed");
const clearAllBtn = document.getElementById("clear-all");
const store = new TodoStore("lab4-todos");
let currentFilter = "all";
// ===== Rendering =====
function createTodoItem(todo) {
    const li = document.createElement("li");
    li.className = `todo-item${todo.completed ? " completed" : ""}`;
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = todo.completed;
    checkbox.addEventListener("change", () => {
        store.toggle(todo.id);
        render();
    });
    const label = document.createElement("span");
    label.className = "todo-text";
    label.textContent = todo.text;
    label.addEventListener("dblclick", () => startEditing(li, label, todo));
    const deleteBtn = document.createElement("button");
    deleteBtn.className = "delete-btn";
    deleteBtn.title = "Delete";
    deleteBtn.textContent = "🗑";
    deleteBtn.addEventListener("click", () => {
        store.remove(todo.id);
        render();
    });
    li.append(checkbox, label, deleteBtn);
    return li;
}
function startEditing(li, label, todo) {
    const editInput = document.createElement("input");
    editInput.type = "text";
    editInput.className = "edit-input";
    editInput.value = todo.text;
    li.replaceChild(editInput, label);
    editInput.focus();
    editInput.select();
    let finished = false;
    const finish = (save) => {
        if (finished)
            return;
        finished = true;
        const newText = editInput.value.trim();
        if (save && newText) {
            store.edit(todo.id, newText);
        }
        else if (save && !newText) {
            store.remove(todo.id); // emptying a todo deletes it
        }
        render();
    };
    editInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter")
            finish(true);
        if (e.key === "Escape")
            finish(false);
    });
    editInput.addEventListener("blur", () => finish(true));
}
function render() {
    list.innerHTML = "";
    const todos = store.filtered(currentFilter);
    if (todos.length === 0) {
        const empty = document.createElement("li");
        empty.className = "empty";
        empty.textContent = "Nothing here yet.";
        list.appendChild(empty);
    }
    else {
        todos.forEach((todo) => list.appendChild(createTodoItem(todo)));
    }
    const left = store.activeCount;
    counter.textContent = `${left} item${left === 1 ? "" : "s"} left`; // template literal
    filterButtons.forEach((btn) => {
        btn.classList.toggle("active", btn.dataset.filter === currentFilter);
    });
}
// ===== Events =====
form.addEventListener("submit", (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text)
        return;
    store.add(text);
    input.value = "";
    render();
});
filterButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
        currentFilter = btn.dataset.filter;
        render();
    });
});
clearCompletedBtn.addEventListener("click", () => {
    store.clearCompleted();
    render();
});
clearAllBtn.addEventListener("click", () => {
    store.clearAll();
    render();
});
render();
