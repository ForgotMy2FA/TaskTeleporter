import json
import getpass
import os

import msal
import requests
from pyicloud import PyiCloudService

# ========== CONFIGURATION ==========
CLIENT_ID = "14d82eec-204b-4c2f-b7e8-296a70dab67e"  # Graph Explorer (works with personal accounts)
SCOPES = ["Tasks.Read", "User.Read"]
AUTHORITY = "https://login.microsoftonline.com/common"

APPLE_ID = "your.apple.id@icloud.com"   # ← replace with your Apple ID
# ===================================

def get_backup_filename(include_completed: bool) -> str:
    if include_completed:
        return "todo_backup_with_completed.json"
    else:
        return "todo_backup_open_only.json"

def get_ms_token():
    app = msal.PublicClientApplication(CLIENT_ID, authority=AUTHORITY)
    accounts = app.get_accounts()
    result = None
    if accounts:
        result = app.acquire_token_silent(SCOPES, account=accounts[0])
    if not result:
        flow = app.initiate_device_flow(scopes=SCOPES)
        print("\n" + flow["message"] + "\n")
        result = app.acquire_token_by_device_flow(flow)
    if "access_token" not in result:
        raise Exception(f"Authentication failed: {result.get('error_description')}")
    return result["access_token"]

def fetch_todo_tasks(token):
    headers = {"Authorization": f"Bearer {token}"}
    base = "https://graph.microsoft.com/v1.0/me/todo"

    lists_resp = requests.get(f"{base}/lists", headers=headers)
    lists_resp.raise_for_status()
    lists = lists_resp.json().get("value", [])

    all_data = []
    for lst in lists:
        list_id = lst["id"]
        list_name = lst["displayName"]
        print(f"Reading list: {list_name}")

        tasks_resp = requests.get(f"{base}/lists/{list_id}/tasks", headers=headers)
        tasks_resp.raise_for_status()
        tasks = tasks_resp.json().get("value", [])

        for task in tasks:
            steps = []
            try:
                steps_resp = requests.get(
                    f"{base}/lists/{list_id}/tasks/{task['id']}/checklistItems",
                    headers=headers
                )
                if steps_resp.ok:
                    steps = [s["displayName"] for s in steps_resp.json().get("value", [])]
            except Exception:
                pass

            all_data.append({
                "list": list_name,
                "title": task.get("title", ""),
                "notes": task.get("body", {}).get("content", ""),
                "due": task.get("dueDateTime", {}).get("dateTime"),
                "importance": task.get("importance"),
                "steps": steps,
                "completed": task.get("status") == "completed"
            })
    return all_data

def import_to_apple(data, include_completed=True):
    password = getpass.getpass(f"Apple ID password for {APPLE_ID}: ")
    api = PyiCloudService(APPLE_ID, password)

    if api.requires_2fa:
        print("Two-factor authentication required.")
        code = input("Enter 2FA code: ")
        if not api.validate_2fa_code(code):
            raise Exception("2FA validation failed")

    reminders = api.reminders

    existing_lists = {}
    for lst in reminders.lists():
        existing_lists[lst.title] = lst
        print(f"Found list: {lst.title}")

    if not existing_lists:
        print("No lists found in Apple Reminders!")
        return

    print("\n" + "="*50)
    delete_choice = input("Delete ALL existing items in the iCloud lists before import? (yes/no): ").strip().lower()
    if delete_choice in ("yes", "y"):
        print("Deleting existing items...")
        deleted = 0
        for list_name, lst in existing_lists.items():
            try:
                for reminder in reminders.reminders(list_id=lst):
                    try:
                        reminders.delete(reminder)
                        deleted += 1
                    except Exception:
                        pass
            except Exception as e:
                print(f"  Error deleting items in '{list_name}': {e}")
        print(f"{deleted} items deleted.")
    else:
        print("Existing items will be kept.")

    fallback_list = next(iter(existing_lists.values()))
    success = 0
    missing_lists = set()

    def clean_text(text, max_len=100):
        if not text:
            return ""
        text = str(text)
        cleaned = []
        for c in text:
            if c.isalnum() or c.isspace() or c in "-_.":
                cleaned.append(c)
            else:
                cleaned.append(" ")
        text = "".join(cleaned)
        text = " ".join(text.split())
        return text[:max_len].strip()

    for item in data:
        if item.get("completed") and not include_completed:
            continue

        list_name = item["list"] or "Imported"
        target_list = existing_lists.get(list_name)

        if target_list is None:
            missing_lists.add(list_name)
            target_list = fallback_list
            notes_prefix = f"[List not found: {list_name}] "
        else:
            notes_prefix = ""

        raw_title = item["title"] or "Untitled"
        title = clean_text(raw_title, 80) or "Untitled"

        notes = ""
        if item["notes"]:
            notes += clean_text(item["notes"], 200)
        if item["steps"]:
            steps = [clean_text(s, 50) for s in item["steps"] if s]
            if steps:
                notes += " Steps: " + " ".join(steps)
        notes = (notes_prefix + notes).strip() or None

        created_reminder = None
        created = False

        try:
            created_reminder = reminders.create(
                list_id=target_list,
                title=title,
                desc=notes,
                priority=0,
            )
            created = True
        except Exception:
            try:
                created_reminder = reminders.create(
                    list_id=target_list,
                    title=title,
                    priority=0,
                )
                created = True
            except Exception:
                short_title = clean_text(raw_title, 30) or "Task"
                try:
                    created_reminder = reminders.create(
                        list_id=target_list,
                        title=short_title,
                        priority=0,
                    )
                    title = short_title
                    created = True
                except Exception as e:
                    print(f"  ✗ Failed permanently: {raw_title[:60]} → {e}")

        if created and created_reminder:
            if item.get("completed"):
                try:
                    created_reminder.completed = True
                    reminders.update(created_reminder)
                    print(f"  ✓ [{list_name}] {title} (completed)")
                except Exception:
                    print(f"  ✓ [{list_name}] {title} (created, but could not set completed status)")
            else:
                print(f"  ✓ [{list_name}] {title}")
            success += 1

    print(f"\nDone: {success} tasks imported.")
    if missing_lists:
        print("\nThe following lists were not found (items placed in fallback list):")
        for name in sorted(missing_lists):
            print(f"  - {name}")

def ask_include_completed():
    choice = input("Include completed tasks? (yes/no): ").strip().lower()
    return choice in ("yes", "y")

def main():
    print("TaskTeleporter – Microsoft To Do → Apple Reminders")
    while True:
        print("\n" + "="*50)
        print("TaskTeleporter")
        print("="*50)
        print("1. Backup from Microsoft To Do only")
        print("2. Import from backup only")
        print("3. Backup and import")
        print("4. Exit")
        print("="*50)

        choice = input("Choose an option (1-4): ").strip()

        if choice == "1":
            print("\n--- Backup only ---")
            include_completed = ask_include_completed()
            backup_file = get_backup_filename(include_completed)
            try:
                token = get_ms_token()
                tasks = fetch_todo_tasks(token)
                if not include_completed:
                    tasks = [t for t in tasks if not t.get("completed")]
                print(f"Found {len(tasks)} tasks.")
                with open(backup_file, "w", encoding="utf-8") as f:
                    json.dump(tasks, f, ensure_ascii=False, indent=2)
                print(f"Backup saved as {backup_file}")
            except Exception as e:
                print(f"Backup failed: {e}")

        elif choice == "2":
            print("\n--- Import only ---")
            include_completed = ask_include_completed()
            backup_file = get_backup_filename(include_completed)
            if not os.path.exists(backup_file):
                print(f"File {backup_file} not found!")
            else:
                try:
                    with open(backup_file, "r", encoding="utf-8") as f:
                        tasks = json.load(f)
                    print(f"Loaded {len(tasks)} tasks from {backup_file}.")
                    import_to_apple(tasks, include_completed=include_completed)
                except Exception as e:
                    print(f"Import failed: {e}")

        elif choice == "3":
            print("\n--- Backup and import ---")
            include_completed = ask_include_completed()
            backup_file = get_backup_filename(include_completed)
            try:
                token = get_ms_token()
                tasks = fetch_todo_tasks(token)
                if not include_completed:
                    tasks = [t for t in tasks if not t.get("completed")]
                print(f"Found {len(tasks)} tasks.")
                with open(backup_file, "w", encoding="utf-8") as f:
                    json.dump(tasks, f, ensure_ascii=False, indent=2)
                print(f"Backup saved as {backup_file}")
                print("\nStarting import...")
                import_to_apple(tasks, include_completed=include_completed)
            except Exception as e:
                print(f"Error: {e}")

        elif choice == "4":
            print("Goodbye.")
            break

        else:
            print("Invalid choice. Please enter 1–4.")

        input("\nPress Enter to return to the menu...")

if __name__ == "__main__":
    main()