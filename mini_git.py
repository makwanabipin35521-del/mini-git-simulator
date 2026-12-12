
import os
import json
import sys
import hashlib
import shutil
from datetime import datetime

# Project folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Git data folder
GIT_DIR = os.path.join(BASE_DIR, ".minigit")

# Commit storage file
COMMITS_FILE = os.path.join(GIT_DIR, "commits.json")


# Load commits
def load_commits():
    if not os.path.exists(COMMITS_FILE):
        return {"commits": [], "staged": {}}

    with open(COMMITS_FILE, "r") as file:
        return json.load(file)


# Save commits
def save_commits(data):
    os.makedirs(GIT_DIR, exist_ok=True)

    with open(COMMITS_FILE, "w") as file:
        json.dump(data, file, indent=4)


# Add file
def add_file(filename):
    file_path = os.path.join(BASE_DIR, filename)

    if not os.path.exists(file_path):
        print("File not found!")
        return

    with open(file_path, "r") as file:
        content = file.read()

    data = load_commits()

    staged = data.get("staged", {})
    staged[filename] = content
    data["staged"] = staged

    save_commits(data)

    print(filename, "added successfully!")


# Commit changes
def commit_changes(message):
    data = load_commits()
    staged_files = data.get("staged", {})

    if not staged_files:
        print("Nothing to commit!")
        return

    commit_date = datetime.now().isoformat()

    commit_content = {
        "date": commit_date,
        "message": message,
        "files": staged_files
    }

    content_string = json.dumps(commit_content, sort_keys=True)

    commit_id = hashlib.sha1(
        content_string.encode()
    ).hexdigest()[:7]

    commit = {
        "id": commit_id,
        "date": commit_date,
        "message": message,
        "files": staged_files
    }

    data["commits"].append(commit)
    data["staged"] = {}

    save_commits(data)

    print("Commit created:", commit_id)


# Show commit history
def show_log():
    data = load_commits()
    commits = data.get("commits", [])

    if not commits:
        print("No commits found!")
        return

    for commit in reversed(commits):
        print("-------------------------")
        print("Commit ID:", commit["id"])
        print("Date:", commit["date"])
        print("Message:", commit["message"])
        print("-------------------------")


# Push commits to remote folder
def push(remote_folder):
    data = load_commits()

    remote_path = os.path.abspath(
        os.path.join(BASE_DIR, remote_folder)
    )

    remote_git_dir = os.path.join(remote_path, ".minigit")
    remote_commits_file = os.path.join(
        remote_git_dir, "commits.json"
    )

    os.makedirs(remote_git_dir, exist_ok=True)

    with open(remote_commits_file, "w") as file:
        json.dump(data, file, indent=4)

    print("Push successful!")


# Pull commits from remote folder
def pull(remote_folder):
    remote_path = os.path.abspath(
        os.path.join(BASE_DIR, remote_folder)
    )

    remote_commits_file = os.path.join(
        remote_path, ".minigit", "commits.json"
    )

    if not os.path.exists(remote_commits_file):
        print("Remote commits not found!")
        return

    with open(remote_commits_file, "r") as file:
        remote_data = json.load(file)

    save_commits(remote_data)

    print("Pull successful!")


# Main command handler
if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Please provide a command!")

    else:
        command = sys.argv[1]

        if command == "add":

            if len(sys.argv) < 3:
                print("Please provide a filename!")
            else:
                add_file(sys.argv[2])

        elif command == "commit":

            if len(sys.argv) < 3:
                print("Please provide a commit message!")
            else:
                message = " ".join(sys.argv[2:])
                commit_changes(message)

        elif command == "log":
            show_log()

        elif command == "push":

            if len(sys.argv) < 3:
                print("Please provide remote folder!")
            else:
                push(sys.argv[2])

        elif command == "pull":

            if len(sys.argv) < 3:
                print("Please provide remote folder!")
            else:
                pull(sys.argv[2])

        else:
            print("Invalid command!")



