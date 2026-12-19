""" Workout Tracker.

A terminal program for logging gym workouts (strength and cardio), viewing
the workout history, personal records and statistics. Data is saved in
workouts.json.
"""

import json
import math
from datetime import datetime
from pathlib import Path

DATA_FILE = Path(__file__).parent / "workouts.json"


def show_menu():
    print("1 - Log workout\n2 - View history\n3 - View personal records\n4 - View statistics\n5 - Delete workout\n6 - Quit")


class Workout:

    def __init__(self, date, name):
        self.date = date
        self.name = name
        self.exercises = []

    def __str__(self):
        return f"{self.date} - {self.name}"

    def to_dict(self):
        return {"name": self.name, "date": self.date, "exercises": [e.to_dict() for e in self.exercises]}


class Exercise:

    def __init__(self, name, sets, reps, weight):
        self.name = name
        self.sets = sets
        self.reps = reps
        self.weight = weight

    def __str__(self):
        return f"{self.name}: {self.sets}x{self.reps}, {self.weight} kg"

    def volume(self):
        return round(self.sets * self.reps * self.weight, 2)

    def to_dict(self):
        return {"type": "Strength", "name": self.name, "sets": self.sets, "reps": self.reps, "weight": self.weight}


class Cardio(Exercise):

    def __init__(self, name, sets, minutes):
        super().__init__(name, sets, 0, 0)
        self.minutes = minutes

    def __str__(self):
        return f"{self.name}: {self.sets}x{self.minutes} min"

    def volume(self):
        return 0

    def to_dict(self):
        return {"type": "Cardio", "name": self.name, "sets": self.sets, "minutes": self.minutes}


def choose_option(maximum=6):
    while True:
        choice = input("Choose an option: ")
        if not choice.isdigit():
            print("Invalid value")
            continue
        choice = int(choice)
        if choice < 1 or choice > maximum:
            print("Invalid value")
            continue
        return choice


def ask_number(message, cast=int):
    while True:
        try:
            value = cast(input(message).replace(",", "."))
            if not math.isfinite(value):
                print("Invalid value")
            elif value <= 0:
                print("The value must be greater than 0!")
            else:
                return value
        except ValueError:
            print("Invalid value")


def ask_date():
    while True:
        date = input("Enter the workout date (DD/MM/YY): ")
        try:
            datetime.strptime(date, "%d/%m/%y")
            return date
        except ValueError:
            print("Invalid date")


def log_workout(workouts):
    name = input("Enter the workout name: ").strip()
    date = ask_date()
    workout = Workout(date, name)
    while True:
        exercise_name = input("Exercise name? (leave empty to finish) ").strip()
        if exercise_name == "":
            break
        while True:
            kind = input("Strength or cardio? (s/c): ").lower()
            if kind in ("s", "c"):
                break
            print("Invalid value")
        sets = ask_number("How many sets? ")
        if kind == "c":
            minutes = ask_number("How many minutes per set? ", float)
            exercise = Cardio(exercise_name, sets, minutes)
        else:
            reps = ask_number("How many reps per set? ")
            weight = ask_number("How much weight (kg)? ", float)
            exercise = Exercise(exercise_name, sets, reps, weight)
        workout.exercises.append(exercise)

    if workout.exercises:
        workouts.append(workout)
        save_workouts(workouts)
        print("Workout logged successfully")
    else:
        print("Workout has no exercises, not saved")


def show_history(workouts):
    if not workouts:
        print("No workouts yet")
        return
    for workout in workouts:
        print(workout)
        for exercise in workout.exercises:
            print(f"    {exercise}")


def show_records(workouts):
    records = {}
    if not workouts:
        print("No workouts yet")
        return
    for workout in workouts:
        for exercise in workout.exercises:
            if isinstance(exercise, Cardio):
                continue
            name = exercise.name.lower()
            volume = exercise.volume()
            if name not in records or volume > records[name].volume():
                records[name] = exercise
    if not records:
        print("No records")
    else:
        print("Personal records:")
        for name, best in records.items():
            print(f"    {name}: {best.volume()} | {best.sets}x{best.reps} with {best.weight} kg")


def show_stats(workouts):
    counts = {}
    if not workouts:
        print("No workouts yet")
        return
    total = 0
    for workout in workouts:
        for exercise in workout.exercises:
            name = exercise.name.lower()
            total += exercise.volume()
            if name in counts:
                counts[name] += 1
            else:
                counts[name] = 1
    if not counts:
        print("The workouts have no exercises")
        return
    most_done = max(counts, key=counts.get)
    print(f"Statistics:\n     Workouts: {len(workouts)}\n     Total volume: {round(total, 2)} kg\n     Most frequent exercise: {most_done} ({counts[most_done]} times)")


def delete_workout(workouts):
    if not workouts:
        print("No workouts yet")
        return
    for i, workout in enumerate(workouts, start=1):
        print(f"{i} - {workout}")
    index = choose_option(len(workouts)) - 1
    confirm = input("Are you sure? (y/n) ")
    if confirm.lower() == "y":
        workouts.pop(index)
        save_workouts(workouts)
        print("Workout deleted")
    else:
        print("Cancelled")


def save_workouts(workouts):
    data = [workout.to_dict() for workout in workouts]
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except OSError:
        print("Could not save the workouts")


def load_workouts():
    if not DATA_FILE.exists():
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        workouts = []
        for d in data:
            workout = Workout(d["date"], d["name"])
            for e in d["exercises"]:
                if e["type"] == "Cardio":
                    exercise = Cardio(e["name"], e["sets"], e["minutes"])
                else:
                    exercise = Exercise(e["name"], e["sets"], e["reps"], e["weight"])
                workout.exercises.append(exercise)
            workouts.append(workout)
        return workouts
    except (json.JSONDecodeError, KeyError, TypeError):
        # Invalid data file: keep a copy so no data is lost
        backup = DATA_FILE.with_name("workouts_corrupted.json")
        DATA_FILE.replace(backup)
        print(f"The data file was invalid. A copy was saved as {backup.name}.")
        return []


def main():
    workouts = load_workouts()
    while True:
        show_menu()
        choice = choose_option()
        if choice == 1:
            log_workout(workouts)
        elif choice == 2:
            show_history(workouts)
        elif choice == 3:
            show_records(workouts)
        elif choice == 4:
            show_stats(workouts)
        elif choice == 5:
            delete_workout(workouts)
        elif choice == 6:
            print("PROGRAM CLOSED")
            break


if __name__ == "__main__":
    main()
