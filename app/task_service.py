import json
import os
import uuid

DATA_FILE = "data/tasks.json"


def load_tasks():
    with open(DATA_FILE, "r") as file:
        return json.load(file)


def save_tasks(tasks):
    with open(DATA_FILE, "w") as file:
        json.dump(tasks, file, indent=4)


def add_task(title):
    tasks = load_tasks()

    task = {
        "id": str(uuid.uuid4()),
        "title": title,
        "completed": False
    }

    tasks.append(task)
    save_tasks(tasks)

    return task


def list_tasks():
    return load_tasks()


def complete_task(task_id):
    tasks = load_tasks()

    for task in tasks:
        if task["id"] == task_id:
            task["completed"] = True
            save_tasks(tasks)
            return task

    return None