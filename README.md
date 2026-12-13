# TaskTeleporter 🚀

> Because manually copying 600 tasks is a Pain in the Butt.

A small, slightly stubborn Python script that beams your tasks from **Microsoft To Do** into **Apple Reminders**.  
No cloud in the middle, no subscription, no drama — just a one-time rescue mission for your to-dos.
If you´re affected by the upcoming sundown of Microsoft ToDo 2027 - Maybe Apple Reminders is your new harbor.

---

## ✨ What it actually does

- Pulls all your Microsoft To Do lists and tasks (including checklist items)
- Optionally includes completed tasks and marks them as completed in Reminders
- Matches tasks to existing Apple Reminders lists by name
- Lets you wipe existing items in those lists before importing (if you’re feeling brave)
- Creates two different backup files depending on whether you want completed tasks or not:
  - `todo_backup_with_completed.json`
  - `todo_backup_open_only.json`

## ❌ What it does *not* do

- Continuous sync (this is a teleporter, not a bridge)
- Due dates, recurrence, attachments, or fancy formatting
- Create missing lists for you (you have to make them in Reminders first)
- Read your mind

## 📋 Requirements

- Python 3.9+
- A Microsoft account (personal accounts work fine)
- An Apple ID with iCloud Reminders turned on
- ❗ **The lists you want to import into must already exist in Apple Reminders (exact name match, case-sensitive)**

## 🛠 Installation

```bash
pip install -r requirements.txt

🚀 Usage
Open the script and replace the placeholder Apple ID with yours.
Run it:Bashpython taskteleporter.py
Follow the menu. Microsoft will give you a device code — open the link, enter the code, and approve the request.
Enter your Apple ID password and 2FA code when asked.
Decide if you want completed tasks and if you want to delete existing items first.
⚠️ Important notes
Your credentials stay on your machine. The script never sends them anywhere except to Microsoft and Apple.
Treat the JSON backup files as private — they contain your tasks.
Some special characters get cleaned up so Apple doesn’t throw a tantrum.
If a list name doesn’t match exactly, the tasks land in a fallback list and get a little note.
📜 DisclaimerThis tool is provided as-is.

I’m not responsible if it eats your tasks, rearranges your lists, or develops a personality.

Always keep a backup. You have been warned (politely).📄 LicenseMIT — do whatever you want with it, just don’t blame me.
