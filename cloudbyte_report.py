#!/usr/bin/env python3
"""CloudByte Ops Reporter: summarise CloudByte's activity from the command line."""

import csv
import re
import argparse
import logging
import sys


LOG_LINE = r"(?P<date>[0-9-]+)T(?P<time>[0-9:]+) (?P<user>[a-z]+) (?P<action>[a-z]+) \"(?P<path>[^\"]*)\" (?P<status>[0-9]+)"
log = logging.getLogger("cloudbyte_report")
parser = argparse.ArgumentParser(description="Summarise a day of CloudByte's access log for the operations team.")
parser.add_argument("--userfile", default="users.csv", help="The csv with users per department stored in it")
parser.add_argument("--logs", default="cloudbyte_access.log", help="The logs of the cloudbyte-server")
parser.add_argument("--user", help="Enter a username to find out about the latest events")
parser.add_argument("-v", action="store_true", help="Gives you deeper insides")
args = parser.parse_args()
logging.basicConfig(level=logging.INFO if args.v else logging.WARNING, format='%(levelname)s %(message)s')

print("Loading the reporter...")

print()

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

    with open(args.userfile) as userscsv:
        dept_of = {row["username"]: row["department"] for row in csv.DictReader(userscsv)}

    with open(args.logs) as log_file:
        log_lines = []
        for log_line in log_file:
            matched_line = re.match(LOG_LINE, log_line.strip())
            if matched_line is None:
                log.warning("skipping malformed line %d in %s", log_line, args.logs)
                continue
            log_lines.append(matched_line.groupdict())

    log.info("loaded %d records from %s", len(log_lines), args.logs)

    if not log_lines:
        log.error("no valid records in %s; nothing to report", args.logs)
        sys.exit(1)

    #Giving the first and last access
    time_total = len(log_lines)
    first = f"{log_lines[0]['date']} {log_lines[0]['time']}"
    last = f"{log_lines[-1]['date']} {log_lines[-1]['time']}"

    print("Cloud Access Report")

    print()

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
    person = args.user
    if person is not None:
        persons_login = [persons for persons in log_lines if get_user(persons) == person]
        persons_login_pairs = count_and_rank(persons_login, get_action)
        print(f"Activity by {person}:")
        for rank, (count, action) in enumerate(persons_login_pairs, start=1):
            print(f"{rank}. {action}: {count} events")
    else:
        log.info("INFO: no --user given; skipping the per-user report.")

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
