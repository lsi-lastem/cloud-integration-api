#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from argparse import ArgumentParser
from getpass import getpass
from json import dump, load
from os import listdir, remove
from urllib.parse import urlsplit
import os


PATH_CREDENTIALS = 'credentials'


if not os.path.exists(PATH_CREDENTIALS):
    os.makedirs(PATH_CREDENTIALS)


def print_table_row(*columns, width=25, widths=None, separator=" | "):
    row = ""
    column_index = 0
    for col in columns:
        if len(row) > 0:
            row += separator
        if widths and column_index in widths:
            col_width = widths[column_index]
        else:
            col_width = width
        row += str(col).ljust(col_width)
        column_index += 1
    print(row)


# credentials are file json with these keys:
# - url
# - app-id
# - app-secret
# - tenant-id


if __name__ == "__main__":
    parser = ArgumentParser(description="Credential Manager")
    parser.add_argument('action', choices=['list', 'add', 'show', 'delete', 'apply'], help="Action to perform")
    parser.add_argument('--name', help="Name of the credentials")
    args = parser.parse_args()

    if args.action == 'list':
        print_table_row("Filename", "Name", "URL", "Tenant-ID", "App-ID")
        print_table_row("-" * 25, "-" * 25, "-" * 25, "-" * 25, "-" * 25)
        # Code to list all credentials (file json in PATH_CREDENTIALS)
        for filename in listdir(PATH_CREDENTIALS):
            if filename.endswith('.json'):
                with open(f"{PATH_CREDENTIALS}/{filename}", 'r') as f:
                    cred = load(f)
                env_label = "PROD" if 'lsi-lastem.cloud' in cred['url'] else "DEV"
                print_table_row(filename, cred['name'], env_label, cred['tenant-id'], cred['app-id'])
        print("Done.")
    elif args.action == 'add':
        # read from input
        print("Adding new credentials...")
        name = args.name or input("Enter the name of the credentials: ").strip()
        url = input("Enter the url: ").strip()

        if url.lower() in ['test', 'demo', 'staging', 'dev']:
            url = "https://lsicp.it"
        elif url.lower() in ['prod', 'production', 'live']:
            url = "https://lsi-lastem.cloud"
        else:
            try:
                base = urlsplit(url)
            except ValueError:
                parser.error("Enter a valid HTTPS base URL or the dev/prod alias.")
            if base.scheme != "https" or not base.hostname or base.username or base.password or base.query or base.fragment:
                parser.error("Enter a valid HTTPS base URL or the dev/prod alias.")
            url = url.rstrip("/")

        app_id = input("Enter the app id: ").strip()
        app_secret = getpass("Enter the app secret: ").strip()
        tenant_id = input("Enter the tenant id: ").strip()
        # create the file
        cred_obj = {
            "name": name,
            "url": url,
            "app-id": app_id,
            "app-secret": app_secret,
            "tenant-id": tenant_id
        }
        with open(f"{PATH_CREDENTIALS}/{name}.json", 'w') as f:
            dump(cred_obj, f, indent=2)
        print(f"Credentials {name} added.")
        print("Done.")
    elif args.action == 'show':
        # read from input
        print("Showing credentials...")
        name = args.name or input("Enter the name of the credentials: ")
        # read the file
        try:
            with open(f"{PATH_CREDENTIALS}/{name}.json", 'r') as f:
                cred_obj = f.read()
            print(cred_obj)
        except FileNotFoundError:
            print(f"Credentials {name} not found.")
        print("Done.")
    elif args.action == 'delete':
        # read from input
        print("Deleting credentials...")
        name = args.name or input("Enter the name of the credentials: ")
        # delete the file
        try:
            remove(f"{PATH_CREDENTIALS}/{name}.json")
            print(f"Credentials {name} deleted.")
        except FileNotFoundError:
            print(f"Credentials {name} not found.")
        print("Done.")
    elif args.action == 'apply':
        # read from input
        print("Applying credentials...")
        name = args.name or input("Enter the name of the credentials: ")
        # copy the file to the current directory as credentials.json
        with open(f"{PATH_CREDENTIALS}/{name}.json", 'r') as f:
            cred_obj = f.read()
        with open('credentials.json', 'w') as f:
            f.write(cred_obj)
        print(f"Credentials {name} applied.")
    else:
        print("Invalid action. Use 'list', 'add', 'show' or 'delete'.")
        exit(1)

