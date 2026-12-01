// ===== Types =====
type Filter = "all" | "active" | "completed";

interface Todo {
  id: number;
  text: string;
  completed: boolean;
}

// ===== Class that owns the data (ES6 class + getters) =====
class TodoStore {
  private todos: Todo[] = [];
  private nextId: number = 1;

  constructor(private storageKey: string) {
    this.load();
  }

  get all(): Todo[] {
    return [...this.todos]; // spread -> return a copy, never the original array
  }

  get activeCount(): number {
    return this.todos.filter((t) => !t.completed).length;
  }

  add(text: string): void {
    this.todos.push({ id: this.nextId++, text, completed: false });
    this.save();
  }

  toggle(id: number): void {
    this.todos = this.todos.map((t) =>
      t.id === id ? { ...t, completed: !t.completed } : t
    );
    this.save();
  }

  edit(id: number, text: string): void {
    this.todos = this.todos.map((t) => (t.id === id ? { ...t, text } : t));
    this.save();
  }

  remove(id: number): void {
    this.todos = this.todos.filter((t) => t.id !== id);
    this.save();
  }

  clearCompleted(): void {
    this.todos = this.todos.filter((t) => !t.completed);
    this.save();
  }

  clearAll(): void {
    this.todos = [];
    this.save();
  }

  filtered(filter: Filter): Todo[] {
    switch (filter) {
      case "active":
        return this.todos.filter((t) => !t.completed);
      case "completed":
        return this.todos.filter((t) => t.completed);
      default:
        return this.all;
    }
  }

  private save(): void {
    localStorage.setItem(this.storageKey, JSON.stringify(this.todos));
  }

  private load(): void {
    const raw = localStorage.getItem(this.storageKey);
    if (!raw) return;
    try {
      const parsed: Todo[] = JSON.parse(raw);
      this.todos = parsed;
      // continue ids after the biggest saved id
      this.nextId = Math.max(0, ...parsed.map((t) => t.id)) + 1;
    } catch {
      this.todos = [];
    }
  }
}

// ===== DOM elements =====
const form = document.getElementById("todo-form") as HTMLFormElement;
const input = document.getElementById("todo-input") as HTMLInputElement;
const list = document.getElementById("todo-list") as HTMLUListElement;
const counter = document.getElementById("counter") as HTMLSpanElement;
const filterButtons = document.querySelectorAll<HTMLButtonElement>(".filter-btn");
const clearCompletedBtn = document.getElementById("clear-completed") as HTMLButtonElement;
const clearAllBtn = document.getElementById("clear-all") as HTMLButtonElement;

const store = new TodoStore("lab4-todos");
let currentFilter: Filter = "all";

// ===== Rendering =====
function createTodoItem(todo: Todo): HTMLLIElement {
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

function startEditing(li: HTMLLIElement, label: HTMLSpanElement, todo: Todo): void {
  const editInput = document.createElement("input");
  editInput.type = "text";
  editInput.className = "edit-input";
  editInput.value = todo.text;
  li.replaceChild(editInput, label);
  editInput.focus();
  editInput.select();

  let finished = false;
  const finish = (save: boolean): void => {
    if (finished) return;
    finished = true;
    const newText = editInput.value.trim();
    if (save && newText) {
      store.edit(todo.id, newText);
    } else if (save && !newText) {
      store.remove(todo.id); // emptying a todo deletes it
    }
    render();
  };

  editInput.addEventListener("keydown", (e: KeyboardEvent) => {
    if (e.key === "Enter") finish(true);
    if (e.key === "Escape") finish(false);
  });
  editInput.addEventListener("blur", () => finish(true));
}

function render(): void {
  list.innerHTML = "";
  const todos = store.filtered(currentFilter);

  if (todos.length === 0) {
    const empty = document.createElement("li");
    empty.className = "empty";
    empty.textContent = "Nothing here yet.";
    list.appendChild(empty);
  } else {
    todos.forEach((todo) => list.appendChild(createTodoItem(todo)));
  }

  const left = store.activeCount;
  counter.textContent = `${left} item${left === 1 ? "" : "s"} left`; // template literal

  filterButtons.forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.filter === currentFilter);
  });
}

// ===== Events =====
form.addEventListener("submit", (e: SubmitEvent) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  store.add(text);
  input.value = "";
  render();
});

filterButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    currentFilter = btn.dataset.filter as Filter;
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
