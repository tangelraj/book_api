from flask import Flask, request, jsonify
from flask_restful import Resource, Api
import uuid

app = Flask(__name__)
api = Api(app)

# In-memory data store: {id: {id,title,author,year}}
books = {}

def json_or_400():
    data = request.get_json(silent=True)
    if data is None:
        return None, ({"error": "Body must be JSON. Set Content-Type: application/json"}, 400)
    return data, None

def validate_book_payload(payload, creating=True):
    """Validate required fields and types. For update, only validate provided fields."""
    required = ["title", "author", "year"]
    if creating:
        missing = [f for f in required if f not in payload]
        if missing:
            return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    # If fields exist, validate them
    if "title" in payload and (not isinstance(payload["title"], str) or not payload["title"].strip()):
        return {"error": "Field 'title' must be a non-empty string"}, 400
    if "author" in payload and (not isinstance(payload["author"], str) or not payload["author"].strip()):
        return {"error": "Field 'author' must be a non-empty string"}, 400
    if "year" in payload:
        try:
            year = int(payload["year"])
            if year <= 0:
                return {"error": "Field 'year' must be a positive integer"}, 400
            payload["year"] = year  # coerce to int
        except (TypeError, ValueError):
            return {"error": "Field 'year' must be an integer"}, 400
    return None, 200


class BookListResource(Resource):
    def get(self):
        """GET /books — list all books or filter by author (?author=xyz)"""
        author = request.args.get("author")
        all_books = list(books.values())
        if author:
            author_l = author.lower()
            filtered = [b for b in all_books if author_l in b["author"].lower()]
            return {"books": filtered}, 200
        return {"books": all_books}, 200

    def post(self):
        """POST /books — create a book: {title, author, year}"""
        payload, err = json_or_400()
        if err: return err
        err_resp, _ = validate_book_payload(payload, creating=True)
        if err_resp: return err_resp

        book_id = str(uuid.uuid4())
        book = {
            "id": book_id,
            "title": payload["title"].strip(),
            "author": payload["author"].strip(),
            "year": int(payload["year"])
        }
        books[book_id] = book
        return book, 201


class BookResource(Resource):
    def get(self, book_id):
        """GET /books/<id> — fetch one"""
        book = books.get(book_id)
        if not book:
            return {"error": "Book not found"}, 404
        return book, 200

    def put(self, book_id):
        """PUT /books/<id> — update (partial allowed)"""
        book = books.get(book_id)
        if not book:
            return {"error": "Book not found"}, 404

        payload, err = json_or_400()
        if err: return err
        if not payload:
            return {"error": "No fields to update"}, 400

        err_resp, _ = validate_book_payload(payload, creating=False)
        if err_resp: return err_resp

        # Apply updates
        if "title" in payload:   book["title"] = payload["title"].strip()
        if "author" in payload:  book["author"] = payload["author"].strip()
        if "year" in payload:    book["year"] = int(payload["year"])
        books[book_id] = book
        return book, 200

    def delete(self, book_id):
        """DELETE /books/<id> — remove"""
        if book_id not in books:
            return {"error": "Book not found"}, 404
        del books[book_id]
        return {"message": f"Book {book_id} deleted"}, 200


# Register routes
api.add_resource(BookListResource, "/books")
api.add_resource(BookResource, "/books/<string:book_id>")

if __name__ == "__main__":
    app.run(debug=True)
