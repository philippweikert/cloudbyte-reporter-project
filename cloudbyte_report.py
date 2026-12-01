#!/usr/bin/env python3
"""CloudByte Ops Reporter: summarise CloudByte's activity from the command line."""

import csv
import re
LOG_LINE = r"(?P<date>[0-9-]+)T(?P<time>[0-9:]+) (?P<user>[a-z]+) (?P<action>[a-z]+) \"(?P<path>[^\"]*)\" (?P<status>[0-9]+)"

print("Loading the reporter...")

def count_and_rank(log_lines, get_key):
    count_list = {}
    for log_line in log_lines:
        key = get_key(log_line)
        count_list[key] = count_list.get(key, 0) + 1
    pair_list = [(count, key) for key, count in count_list.items()]
    pair_list.sort(key=by_count_then_name)
    return pair_list

def total_and_rank(pairs, group_of):
    total_list = {}
    for count, name in pairs:
        group = group_of[name]
        total_list[group] = total_list.get(group, 0) + count
    ranked = [(total, group) for group, total in total_list.items()]
    ranked.sort(key=by_count_then_name)
    return ranked

def by_count_then_name(pair):
    count, name = pair
    return -count, name

def get_user(log_line):
    return log_line["user"]

def get_time_stamp(log_line):
    return log_line["time"][:2]

def get_action(log_line):
    return log_line["action"]

def get_path(log_line):
    return log_line["path"]

def get_status(log_line):
    return log_line["status"]

def main():
    with open("users.csv") as userscsv:
        dept_of = {row["username"]: row["department"] for row in csv.DictReader(userscsv)}

    with open("cloudbyte_access.log", "r") as log_file:
        log_lines = [re.fullmatch(LOG_LINE, log_line.strip()).groupdict() for log_line in log_file]

    print(log_lines)


    time_total = len(log_lines)
    first = f"{log_lines[0]['date']} {log_lines[0]['time']}"
    last = f"{log_lines[-1]['date']} {log_lines[-1]['time']}"

    print("Cloud Access Report")
    print(f"{time_total} events from {first} to {last}")
    print()

    #Printing Line by Line
    for log_line in log_lines:
        print(f"{log_line['date']} {log_line['time']} {log_line['user']} {log_line['action']}")

    print()

    #Most active Users
    user_pairs = count_and_rank(log_lines, get_user)
    print("Most active users:")
    for rank, (count, username) in enumerate(user_pairs, start=1):
        print(f"{rank}. {username}: {count} events")

    print()

    #Busiest hours
    hour_pairs = count_and_rank(log_lines, get_time_stamp)
    print("Most active hours:")
    for count, hours in hour_pairs:
        print(f"{hours}:00 {count} events")

    print()

    #Activity by type.
    action_pairs = count_and_rank(log_lines, get_action)
    print("Activity by type")
    for rank, (count, action) in enumerate(action_pairs, start=1):
        print(f"{rank}. {action}: {count} events")

    print()

    #Most active logins
    logins = [login for login in log_lines if get_action(login) == "login"]
    login_pairs = count_and_rank(logins, get_user)
    print("Most active logins:")
    for rank, (count, username) in enumerate(login_pairs, start=1):
        print(f"{rank}. {username}: {count} events")

    print()

    #Activity for one user
    person = "alice"
    persons_login = [persons for persons in log_lines if get_user(persons) == person]
    persons_login_pairs = count_and_rank(persons_login, get_action)
    print(f"Activity by {person}:")
    for rank, (count, action) in enumerate(persons_login_pairs, start=1):
        print(f"{rank}. {action}: {count} events")

    print()

    #Activity per department
    dept_pairs = total_and_rank(user_pairs, dept_of)
    print("Activity per department:")
    for rank, (count, department) in enumerate(dept_pairs, start=1):
        print(f"{rank}. {department}: {count} events")

    print()

    #Most requested path
    path_pairs = count_and_rank(log_lines, get_path)
    print("Most requested paths:")
    for rank, (count, path) in enumerate(path_pairs, start=1):
        print(f"{rank}. {path}: {count} requests")

    print()

    #Failed requests per department
    failed_request = [ll for ll in log_lines if get_status(ll) == "404" or get_status(ll) == "500"]
    failed_request_pairs = count_and_rank(failed_request, get_user)
    failed_dept_pairs = total_and_rank(failed_request_pairs, dept_of)
    print("Failed requests per department:")
    for rank, (count, department) in enumerate(failed_dept_pairs, start=1):
        print(f"{rank}. {department}: {count} failed requests")

    print()

    #Failed requests by path
    failed_path_pairs = count_and_rank(failed_request, get_path)
    print("Failed requests by path:")
    for rank, (count, path) in enumerate(failed_path_pairs, start=1):
        print(f"{rank}. {path}: {count} failed requests")

if __name__ == "__main__":
    main()
