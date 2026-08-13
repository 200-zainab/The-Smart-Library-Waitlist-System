## function for reading book catalogue

# Class Queue:
class Queue:
    def __init__(self):
        self.queue = []

    def enqueue(self, element):
        self.queue.append(element)

    def dequeue(self):
        if self.isEmpty():
            return "Queue is empty"
        return self.queue.pop(0)

    def peek(self):
        if self.isEmpty():
            return "Queue is empty"
        return self.queue[0]

    def isEmpty(self):
        return len(self.queue) == 0

    def size(self):
        return len(self.queue)


# Class Stack:
class Stack:
    def __init__(self):
        self.stack = []

    def push(self, element):
        self.stack.append(element)

    def pop(self):
        if self.isEmpty():
            return "Stack is empty"
        return self.stack.pop()

    def peek(self):
        if self.isEmpty():
            return "Stack is empty"
        return self.stack[-1]

    def isEmpty(self):
        return len(self.stack) == 0

    def size(self):
        return len(self.stack)


# ============================================
# BOOKS
# ============================================

Books = {
    "B001": {
        # Core immutable metadata stored as a Tuple:
        # (Title, Author, Year, Genre)
        "metadata": ("The Great Gatsby", "F. Scott Fitzgerald", 1925, "Fiction"),
        "status": "Available",
        "waitlist": Queue(),
        "borrower": None
    },

    "B002": {
        "metadata": ("1984", "George Orwell", 1949, "Dystopian"),
        "status": "Checked Out",
        "waitlist": Queue(),
        "borrower": "MyName"
    }
}


unique_author = {
    "F. Scott Fitzgerald",
    "George Orwell"
}

genre_unique = {
    "Fiction"
}

undo_stack = Stack()


# ============================================
# READ BOOK
# ============================================

def READ_BOOK(id):

    if id in Books.keys():
        print(Books[id])
    else:
        print("Error: Book ID does not exist.")

    print(unique_author)
    print(genre_unique)


# ============================================
# CREATE BOOK
# ============================================

def CREATE_BOOK():

    id = input("Enter the new ID ")

    if id in Books:
        print("Error: Book ID already exists.")
        return

    print("Please Enter the following in order: (Title, Author, Year, Genre) ")

    Title = input("Title: ")
    Author = input("Author: ")
    Year = int(input("Year: "))
    Genre = input("Genre: ")

    data_tuple = (Title, Author, Year, Genre)

    Books[id] = {
        "metadata": data_tuple,
        "status": "Available",
        "waitlist": Queue(),
        "borrower": None
    }

    unique_author.add(Author)
    genre_unique.add(Genre)

    # UNDO
    undo_stack.push(("ADD_BOOK", id, data_tuple))


# ============================================
# CHECK BOOK
# ============================================

def CHECK_BOOK(book_id, user_name):

    if book_id in Books:

        if Books[book_id]["status"] == "Available":

            Books[book_id]["status"] = "Checked Out"
            Books[book_id]["borrower"] = user_name

            # UNDO
            undo_stack.push(
                ("CHECKOUT", book_id, user_name)
            )

        elif Books[book_id]["status"] == "Checked Out":

            Books[book_id]["waitlist"].enqueue(user_name)

            # UNDO
            undo_stack.push(
                ("ENQUEUE_WAITLIST", book_id, user_name)
            )

            return

    else:
        print("Error: Book ID does not exist.")
        return


# ============================================
# RETURN BOOK
# ============================================

def RETURN_BOOK(book_id):

    if book_id not in Books:
        print("Error: Book ID does not exist.")
        return

    if Books[book_id]["status"] == "Available":

        print("Book is already Available")
        return

    elif Books[book_id]["status"] == "Checked Out":

        # Save previous state for UNDO
        previous_status = Books[book_id]["status"]
        previous_borrower = Books[book_id]["borrower"]

        previous_waitlist = \
            Books[book_id]["waitlist"].queue.copy()

        if Books[book_id]["waitlist"].isEmpty():

            Books[book_id]["status"] = "Available"
            Books[book_id]["borrower"] = None

        else:

            Books[book_id]["borrower"] = \
                Books[book_id]["waitlist"].dequeue()

        # UNDO
        undo_stack.push(
            (
                "RETURN",
                book_id,
                previous_status,
                previous_borrower,
                previous_waitlist
            )
        )


# ============================================
# UNDO ACTION
# ============================================

def UNDO_ACTION():

    if undo_stack.isEmpty():
        print("Nothing to undo!")
        return

    action = undo_stack.pop()
    action_type = action[0]

    # ========================================
    # UNDO ADD BOOK
    # ========================================

    if action_type == "ADD_BOOK":

        _, book_id, metadata = action

        if book_id in Books:

            del Books[book_id]

            author = metadata[1]
            genre = metadata[3]

            # Remove author only if no other book uses it
            author_exists = False

            for book in Books.values():

                if book["metadata"][1] == author:
                    author_exists = True
                    break

            if not author_exists:
                unique_author.discard(author)

            # Remove genre only if no other book uses it
            genre_exists = False

            for book in Books.values():

                if book["metadata"][3] == genre:
                    genre_exists = True
                    break

            if not genre_exists:
                genre_unique.discard(genre)

            print(
                f"Undo Successful: Removed newly added book "
                f"'{metadata[0]}' (ID: {book_id})."
            )


    # ========================================
    # UNDO CHECKOUT
    # ========================================

    elif action_type == "CHECKOUT":

        _, book_id, borrower = action

        if book_id in Books:

            Books[book_id]["status"] = "Available"
            Books[book_id]["borrower"] = None

            print(
                f"Undo Successful: Cancelled checkout "
                f"of ID {book_id} for {borrower}."
            )


    # ========================================
    # UNDO RETURN
    # ========================================

    elif action_type == "RETURN":

        (
            _,
            book_id,
            previous_status,
            previous_borrower,
            previous_waitlist
        ) = action

        if book_id in Books:

            Books[book_id]["status"] = previous_status
            Books[book_id]["borrower"] = previous_borrower

            Books[book_id]["waitlist"].queue = \
                previous_waitlist.copy()

            print(
                f"Undo Successful: Restored previous state "
                f"of book {book_id}."
            )


    # ========================================
    # UNDO WAITLIST ENQUEUE
    # ========================================

    elif action_type == "ENQUEUE_WAITLIST":

        _, book_id, borrower = action

        if book_id in Books:

            items = Books[book_id]["waitlist"].queue

            # The user that was just added should be
            # the last element of the queue.
            if len(items) > 0 and items[-1] == borrower:

                items.pop()

                print(
                    f"Undo Successful: Removed {borrower} "
                    f"from waitlist of ID {book_id}."
                )


# ============================================================
# MERGE SORT
# ============================================================

def MERGE_SORT(books):

    # Base case
    if len(books) <= 1:
        return books

    middle = len(books) // 2

    left = MERGE_SORT(books[:middle])
    right = MERGE_SORT(books[middle:])

    return MERGE(left, right)


def MERGE(left, right):

    result = []

    i = 0
    j = 0

    while i < len(left) and j < len(right):

        # metadata[0] = title
        left_title = left[i][1]["metadata"][0]
        right_title = right[j][1]["metadata"][0]

        if left_title.lower() <= right_title.lower():

            result.append(left[i])
            i += 1

        else:

            result.append(right[j])
            j += 1

    # Add remaining elements from left
    while i < len(left):

        result.append(left[i])
        i += 1

    # Add remaining elements from right
    while j < len(right):

        result.append(right[j])
        j += 1

    return result


# ============================================================
# DISPLAY SORTED CATALOG
# ============================================================

def DISPLAY_SORTED_CATALOG():

    # Convert dictionary into a list of
    # (book_id, book_data)
    books_list = []

    for book_id in Books:

        books_list.append(
            (book_id, Books[book_id])
        )

    # Custom Merge Sort
    sorted_books = MERGE_SORT(books_list)

    print("\n===================================")
    print("       SORTED BOOK CATALOG")
    print("===================================")

    for book_id, book in sorted_books:

        print(
            f"ID: {book_id} | "
            f"Title: {book['metadata'][0]} | "
            f"Author: {book['metadata'][1]} | "
            f"Year: {book['metadata'][2]} | "
            f"Genre: {book['metadata'][3]} | "
            f"Status: {book['status']}"
        )


# ============================================================
# BINARY SEARCH
# ============================================================
def NORMALIZE_TEXT(text):
    return text.strip().lower()

def BINARY_SEARCH(sorted_books, target):

    left = 0
    right = len(sorted_books) - 1

    target = target.lower()

    while left <= right:

        middle = (left + right) // 2

        book_id = sorted_books[middle][0]
        book = sorted_books[middle][1]

        title = book["metadata"][0].lower()

        if NORMALIZE_TEXT(title) == NORMALIZE_TEXT(target):

            return book_id

        elif title < target:

            left = middle + 1

        else:

            right = middle - 1

    return None


# ============================================================
# SEARCH BOOK BY TITLE
# ============================================================

def SEARCH_BOOK_BY_TITLE():

    title = input("Enter book title: ")

    # Create list from dictionary
    books_list = []

    for book_id in Books:

        books_list.append(
            (book_id, Books[book_id])
        )

    # IMPORTANT:
    # Binary Search only works because the list
    # is sorted first.
    sorted_books = MERGE_SORT(books_list)

    result = BINARY_SEARCH(sorted_books, title)

    if result is not None:

        print("\nBook Found!")
        print("-------------------------")

        READ_BOOK(result)

    else:

        print("Book not found.")


# ============================================================
# MAIN LOOP
# ============================================================

while(1):

    print("\n==============================")
    print("1: Add Book")
    print("2: View Catalog")
    print("3: Checkout Book")
    print("4: Return Book")
    print("5: Undo Last Action")
    print("6: Exit")
    print("7: Display Sorted Catalog")
    print("8: Search Book By Title")
    print("==============================")

    Process = input()

    try:

        if int(Process) == 6:

            break

        elif int(Process) == 2:

            id = input("Please enter Book Id: ")

            READ_BOOK(id)

        elif int(Process) == 1:

            CREATE_BOOK()

        elif int(Process) == 3:

            book_id = input("Please enter Book Id: ")
            user_name = input("Please enter User Name: ")

            CHECK_BOOK(book_id, user_name)

        elif int(Process) == 4:

            book_id = input("Please enter Book Id: ")

            RETURN_BOOK(book_id)

        elif int(Process) == 5:

            UNDO_ACTION()

        elif int(Process) == 7:

            DISPLAY_SORTED_CATALOG()

        elif int(Process) == 8:

            SEARCH_BOOK_BY_TITLE()

        else:

            print("Please Enter Valid Value")

    except ValueError:

        print("Please Enter Valid Integer Value")