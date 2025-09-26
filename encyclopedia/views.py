from django.shortcuts import redirect,render
import random

from . import util
import markdown2

def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

def entry_page(request, title):
    # Display the content of a specific encyclopedia entry
    content = util.get_entry(title)
    print("Requested title:", title)
    print("Content returned by util.get_entry:", content)
    if content is None:
        return render(request, "encyclopedia/not_found.html", {"title":title})

    html_content = markdown2.markdown(content)
    print("HTML content:", html_content)

    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": html_content    
    })

def search(request):
    query = request.GET.get("q", "").strip()

    entries = util.list_entries()
    for entry in entries:
        if entry.lower() == query.lower():
            return redirect("entry_page",entry)
        
    all_entries = util.list_entries()
    results = []
    for entry in all_entries:
        if query.lower() in entry.lower():
            results.append(entry)
    
    return render(request, "encyclopedia/search_results.html", {
        "query": query,
        "entries": results
    })

    
def create_page(request):
    if request.method == "POST":
        title = request.POST.get("title").strip()
        content = request.POST.get("content").strip()

        all_entries = util.list_entries()


        if any(title.lower() == entry.lower() for entry in all_entries):
            return render(request, "encyclopedia/create_page.html", {
                "error": "An entry with this title already exists.",
                "title": title,
                "content": content    
            })
       
        full_content = f"# {title}\n\n{content}"
        util.save_entry(title,full_content)

        # Redirect to the new entry page
        return redirect("entry_page", title=title)

    return render(request, "encyclopedia/create_page.html")

def edit(request, title):
    if request.method == "POST":
        content = request.POST.get("content")
        # Save the updated content
        content = content.strip()
        if not content:
            return render(request, "encyclopedia/error.html", {
                "message": "Content cannot be empty."
            })

        util.save_entry(title, content)
        return redirect("entry_page", title=title)
    
    if request.method == "GET":
        content = util.get_entry(title)
        if content is None:
            return render(request, "encyclopedia/error.html", {
                "message": "Page not found."
            })

    return render(request, "encyclopedia/edit.html", {
        "title": title,
        "content": content
    })

def random_page(request):
    entries = util.list_entries()
    if not entries:
        return render(request, "encyclopedia/error.html", {
            "message": "No entries available."
        })

    random_page = random.choice(entries)
    return redirect("entry_page", title=random_page)