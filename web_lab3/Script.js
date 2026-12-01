// Greet the user and add their name to the list
function addName() {
  const input = document.getElementById('name');
  const name = input.value.trim();

  if (!name) return; // ignore empty input

  document.getElementById('title').textContent = `Hello, ${name}!`;

  const li = document.createElement('li');
  li.textContent = name;
  document.getElementById('list').appendChild(li);

  input.value = ''; // clear input box
}

// Say goodbye when a name in the list is clicked (event delegation)
function removeName(e) {
  if (e.target.nodeName === 'LI') {
    const name = e.target.textContent;
    document.getElementById('title').textContent = `Goodbye, ${name}!`;
    e.target.remove(); // remove the clicked <li>
  }
}

// Attach event listeners
document.getElementById('greet').addEventListener('click', addName);
document.getElementById('list').addEventListener('click', removeName);

// Bonus: pressing Enter in the input also greets
document.getElementById('name').addEventListener('keydown', (e) => {
  if (e.key === 'Enter') addName();
});