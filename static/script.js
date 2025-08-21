const form = document.getElementById("bookForm");
const list = document.getElementById("bookList");

// Fetch all books
function loadBooks() {
  fetch("/books")
    .then(res => res.json())
    .then(data => {
      list.innerHTML = "";
      data.forEach(book => {
        const li = document.createElement("li");
        li.textContent = `${book.title} by ${book.author} (${book.year || "N/A"})`;
        list.appendChild(li);
      });
    });
}

// Add new book
form.addEventListener("submit", e => {
  e.preventDefault();
  const title = document.getElementById("title").value;
  const author = document.getElementById("author").value;
  const year = document.getElementById("year").value;

  fetch("/books", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({title, author, year})
  }).then(() => {
    form.reset();
    loadBooks();
  });
});

loadBooks();
