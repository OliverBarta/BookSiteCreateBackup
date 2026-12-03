print("At any point exit using ctrl+c")

import os
from dotenv import load_dotenv
from supabase import create_client
import json

pathToSaveTo = ""
jsonPath = "localBookIndex.json"

while True:
    print("Tip: Just enter the name of the folder")
    answer = input("Enter path to save to: ").strip().strip('"')
    if os.path.isdir(answer):
        pathToSaveTo = answer
        break
    else:
        print("That folder doesn't exist, try again")

load_dotenv()
supabase = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])

with open(jsonPath, "r", encoding="utf-8") as f:
    index = json.load(f)

failed = True
while failed:
    failed = False
    bookID = int(input("Enter book id: "))
    try:
        bookTableResponse = (supabase
                            .table("books")
                            .select("total_chapters")
                            .eq("id", bookID)
                            .maybe_single()
                            .execute())
    except Exception as e:
        print(f"Error fetching book total chapters ({type(e).__name__}): {e}")
        failed = True
        continue

    if bookTableResponse is None or bookTableResponse.data is None:
        print("No book with that id, try again")
        failed = True

startAtChapterNumber = int(input("Enter chapter number to start at: "))
endAtChapterNumber = bookTableResponse.data['total_chapters']

while True:
    goToEnd = input(f"Start from chapter {startAtChapterNumber} and go until chapter {endAtChapterNumber}? (y/n): ")
    if goToEnd.lower() == "y":
        break
    elif goToEnd.lower() == "n":
        while True:
            answer = int(input("Enter chapter number to end at: "))
            if answer <= endAtChapterNumber:
                endAtChapterNumber = answer
                break
            else:
                print("Number too big try again")
        break
    else:
        print("Only enter 'y' (yes) or 'n' (no)")

overWriteExistingChapters = False

while True:
    answer = input("If a chapter is already saved should it be replaced? (y/n): ")
    if answer.lower() == "y":
        overWriteExistingChapters = True
        break
    elif answer.lower() == "n":
        overWriteExistingChapters = False
        break
    else:
        print("Only enter 'y' (yes) or 'n' (no)")

print(f"Starting from chapter {startAtChapterNumber} and going until chapter {endAtChapterNumber}")

successCount = 0
alreadyExistingCount = 0
alreadyExistingChapters = []# already existing chapters ACCORDING TO INDEX
failureCount = 0
failureChapters = []

for chapterNumber in range(startAtChapterNumber, endAtChapterNumber + 1):
    if not overWriteExistingChapters:
        if str(bookID) in index and str(chapterNumber) in index[str(bookID)]:
            print(f"⚠️ Chapter: {chapterNumber} already saved (according to index). Skipping.")
            alreadyExistingCount += 1
            alreadyExistingChapters.append(chapterNumber)
            continue
    try:
        chapterResponse = (supabase
            .table("chapters")
            .select("title, content")
            .eq("book_id", bookID)
            .eq("chapter_number", chapterNumber)
            .maybe_single()
            .execute())

        if chapterResponse is None or chapterResponse.data is None:
            print(f"❌ Chapter: {chapterNumber} not found")
            failureCount += 1
            failureChapters.append(chapterNumber)
            continue
            
        chapterTitle = chapterResponse.data['title']
        content = chapterResponse.data['content']
    
        filePath = os.path.join(pathToSaveTo, f"chapter-{chapterNumber}.txt")
        with open(filePath, "w", encoding="utf-8") as f:
            f.write(chapterTitle or "")
            for paragraph in content:
                f.write("\n")
                f.write(paragraph)

        if str(bookID) in index and str(chapterNumber) in index[str(bookID)]:
            print(f"⚠️ Chapter: {chapterNumber} already saved. Overwriting.")
            alreadyExistingCount += 1
            alreadyExistingChapters.append(chapterNumber)
        else:
            print(f"✅ Chapter: {chapterNumber} saved.")
            successCount += 1

        # save to index
        index.setdefault(str(bookID), {})[str(chapterNumber)] = filePath
        with open(jsonPath, "w", encoding="utf-8") as f:
            json.dump(index, f, indent=2, ensure_ascii=False)
        
    except Exception as e:
        print(f"Error fetching book information ({type(e).__name__}): {e}")
        print(f"❌ Chapter: {chapterNumber} failed to load")
        failureCount += 1
        failureChapters.append(chapterNumber)

print("Done")
print(f"Success count: {successCount}")
print(f"Already existing count (according to index): {alreadyExistingCount}")
print(f"Already existing chapters: {alreadyExistingChapters}")
print(f"Failure count: {failureCount}")
print(f"Failure chapters: {failureChapters}")