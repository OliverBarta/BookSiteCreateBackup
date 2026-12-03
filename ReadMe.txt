Title
-----
Book Backup
===========

Purpose
-----
Downloads chapters of a book from Supabase and saves them as .txt files.

Setup
-----
Install packages:
pip install supabase python-dotenv

Create a new folder for each book you want to save

Running
-----
It will ask for:
- the folder to save to (must already exist)
- the book id (see bookIDs.png)
- the chapter to start at, and optionally where to end
- whether to overwrite chapters you already saved

Each chapter is saved as chapter-<number>.txt.
Saved chapters are tracked in localBookIndex.json so they can be skipped next time.

Note: use a separate folder for each book, or files will overwrite each other.