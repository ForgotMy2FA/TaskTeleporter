# TaskTeleporter 🚀

> Because manually copying 600 tasks is a pain in the butt.

A small, slightly stubborn Python script that beams your tasks from **Microsoft To Do** into **Apple Reminders**.  

No cloud in the middle, no subscription, no drama — just a one-time rescue mission for your to-dos.  

If you're affected by the upcoming sundown of Microsoft To Do in 2027 — maybe Apple Reminders is your new harbor.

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

- Python 3.9 or newer
- A Microsoft account (personal accounts like Outlook.com, Hotmail, Live work fine)
- An Apple ID with iCloud Reminders turned on
- ❗ **The lists you want to import into must already exist in Apple Reminders (exact name match, case-sensitive)**

---

## 🛠 Installation (for beginners)

### Windows

1. Download and install Python from [python.org](https://www.python.org/downloads/).  

   **Important:** During installation, check the box **“Add python.exe to PATH”**.

2. Open **PowerShell** or **Command Prompt**.

3. Navigate to the folder where you saved the script (example):

   ```powershell
   cd C:\Users\YourName\Downloads\TaskTeleporter
Install the required packages: PowerShell pip install -r requirements.txt

### Linux (Ubuntu/Debian)
1. Open a terminal.
2. Make sure Python and pip are installed:
3.   ```
     Bash sudo apt update
4. ```
   sudo apt install python3 python3-pip
5. Navigate to the folder with the script:
6. ```
   Bash cd ~/Downloads/TaskTeleporter
7. Install the required packages:
8. ```
   Bash pip3 install -r requirements.txt

🚀 How to use the script (step by step)

Step 1: Open the file TaskTeleporter.py in any text editor (Notepad, VS Code, etc.). 
Find this line near the top: APPLE_ID = "your.apple.id@icloud.com"
Replace your.apple.id@icloud.com with your real Apple ID and save the file.

Step 2: Create the lists in Apple Reminders❗ This is important! Go to Apple Reminders (on iPhone, Mac, or iCloud.com) and create the lists you want to import into.The names must match exactly (including capital letters and spaces). Example: If you have a list called Grill in Microsoft To Do, you need a list called Grill in Reminders. 

Step 3: Run the scriptWindows (PowerShell or Command Prompt):PowerShell python TaskTeleporter.py Linux: Bash python3 TaskTeleporter.py

Step 4: Follow the menuYou will see a menu like this: 
1. Backup from Microsoft To Do only 
2. Import from backup only
3. Backup and import
4. Exit

Choose 1 if you only want to save a backup first.
Choose 3 if you want to do everything in one go (recommended for the first run).

Step 5: Microsoft login - The script will show you a code and a link.
Open the link in your browser.
Enter the code.
Sign in with your Microsoft account and approve the access.

Step 6: Apple login
The script will ask for your Apple ID password.
If you have two-factor authentication, it will ask for the 6-digit code.

Step 7: Decide what to import
You will be asked if completed tasks should be included.
You will be asked if existing items in the Reminders lists should be deleted first.

⚠️ Important notes
Your passwords stay on your computer. The script only sends them to Microsoft and Apple.
The backup JSON files contain your tasks — do not share them publicly.
Some special characters are removed so Apple Reminders accepts the text.
If a list name does not match exactly, the tasks are placed in the first available list and marked with a note.
Always make a backup before deleting existing items.

📜 Disclaimer This tool is provided as-is. I’m not responsible if it eats your tasks, rearranges your lists, or develops a personality. Always keep a backup. You have been warned (politely).

📄 License MIT — do whatever you want with it, just don’t blame me.
