# 📝 SmartNotes

A polished **Django-based note-taking workspace** built for a Semester 6 **Web Programming Lab**.  
What began as a simple CRUD notes app has been upgraded into a more professional mini-project with **secure authentication**, **tagging**, **safe Markdown rendering**, **search/filtering**, **HTMX-powered inline editing**, and **automated test + CI support**.

---

## ✨ What We Accomplished

### ✅ Core capabilities
- User **sign up, login, and logout**
- Full **CRUD** for personal notes
- Secure **owner-only access** to private notes
- Responsive note board layout with a more modern UI

### ✅ Phase 1 improvements — stability and security
- Fixed broken note routes and template links
- Rendered note forms properly
- Added `LoginRequiredMixin` and ownership checks
- Hardened auth flow for signup/login/logout
- Added regression tests for protected views and CRUD behavior

### ✅ Phase 2 improvements — richer note experience
- **Tagging system** using a `ManyToManyField`
- **Markdown support** for formatted notes
- **Search and filtering** by title, content, and tags
- **HTMX inline editing** and quick-delete interactions
- Micro-polish improvements such as swap animations, loading indicators, tag hover states, and a polished empty state

### ✅ Engineering polish
- Added automated Django tests
- Added lightweight **GitHub Actions CI**
- Added a `requirements.txt` for reproducible setup

---

## 🚀 Feature Highlights

| Feature | Description |
|---|---|
| 🔐 Secure Auth | Users can only access and manage their own notes |
| 🏷️ Tags | Notes can be grouped with reusable tags like `django`, `python`, `linux` |
| 🧾 Markdown | Notes support headings, bold text, inline code, and lists |
| 🔎 Search & Filter | Quickly find notes by keyword or tag |
| ⚡ HTMX Inline Editing | Edit notes directly from the workspace without a full page reload |
| ✅ CI | Tests and Django checks run automatically on GitHub pushes/PRs |

---

## 🛠️ Tech Stack

- **Backend:** Django 5
- **Database:** SQLite
- **Frontend:** Django Templates + Bootstrap + custom CSS
- **Interaction layer:** HTMX
- **Markdown rendering:** Python `markdown`
- **Automation:** GitHub Actions

> Design decision: the project intentionally stays lightweight. Tools like Celery/Redis were avoided because they add unnecessary complexity for this lab scope.

---

## 📁 Project Structure

```text
SmartNotes/
├── SmartNotes/          # Project settings and root URLs
├── home/                # Landing page and authentication views
├── notes/               # Models, forms, views, tests, templates
├── static/              # Shared CSS and base templates
├── templates/           # Home/auth templates
├── .github/workflows/   # GitHub Actions CI
├── requirements.txt
└── manage.py
```

---

## 💻 Setup and Run

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/SmartNotes.git
   cd SmartNotes
   ```

2. **Activate the existing pyenv environment**
   ```bash
   pyenv activate project-venv
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply migrations**
   ```bash
   python manage.py migrate
   ```

5. **Run the development server**
   ```bash
   python manage.py runserver
   ```

Then open:

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/smart/notes/`
- `http://127.0.0.1:8000/admin/`

---

## 🧪 Testing

Run the local verification commands:

```bash
python manage.py test home notes
python manage.py check
```

These tests cover:
- auth flow behavior
- secure access control
- CRUD actions
- tagging
- Markdown rendering
- search/filtering
- HTMX inline edit responses

---

## ⚙️ GitHub Actions CI

The workflow at `/.github/workflows/django-tests.yml` runs automatically on pushes and pull requests to `main` or `master`.

It will:
1. set up Python 3.11
2. install dependencies from `requirements.txt`
3. run `python manage.py test home notes`
4. run `python manage.py check`

This gives the project a clean, professional CI pipeline without overengineering it.

---

## 🎬 Suggested Demo Flow

For a lab presentation, a good demo sequence is:

1. Sign up a new user
2. Create a note with tags and Markdown
3. Show that Markdown renders nicely
4. Filter notes by tag and search term
5. Use **Quick edit** to update a note inline with HTMX
6. Demonstrate that another user cannot access the first user’s note

---

## 🌱 Possible Future Enhancements

- pin/favorite notes
- dark mode toggle
- export notes to PDF or text
- archive/trash view

---

## 🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

