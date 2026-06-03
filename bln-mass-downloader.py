#!/usr/bin/env python
# coding: utf-8

import concurrent.futures
import os

from bln import Client
from tqdm import tqdm

overwrite_files = False  # Should every file be refetched on each run? If set to false, will check to see if a file exists and if not, not download it

# docs at https://bln-python-client.readthedocs.io/en/latest/

projects_wanted = [
    "UHJvamVjdDo2ZDg5OTBiYy0xNjBkLTRjMzEtOTVkZC05M2JkMzFiNzIzN2E="  # GSA leases
]

# API key, environment setup through https://bln-python-client.readthedocs.io/en/latest/gettingstarted.html


def fetch_a_file(file_to_fetch, project_id, target_dir):
    client.download_file(project_id, file_to_fetch, output_dir=target_dir)
    return f"Done: {file_to_fetch}"


# https://stackoverflow.com/questions/51601756/use-tqdm-with-concurrent-futures


def fetch_many_files(files_to_fetch, project_id, target_dir):
    with tqdm(total=len(files_to_fetch)) as pbar:
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = {
                executor.submit(
                    fetch_a_file, file_to_fetch, project_id, target_dir
                ): file_to_fetch
                for file_to_fetch in files_to_fetch
            }
            results = {}
            for future in concurrent.futures.as_completed(futures):
                file_to_fetch = futures[future]
                results[file_to_fetch] = future.result()
                pbar.update(1)


client = Client()
for project_id in projects_wanted:
    project = client.search_projects(lambda project: project["id"] == project_id)[0]
    name = project["name"]
    target_dir = f"downloads/{name}"
    print(f"Saving to {target_dir}")
    os.makedirs(target_dir, exist_ok=True)
    files_to_fetch = []
    for filestub in project["files"]:
        basefilename = filestub["name"]
        fullfilename = f"{target_dir}/{basefilename}"
        if not overwrite_files:
            if not os.path.exists(fullfilename):
                files_to_fetch.append(basefilename)
        else:  # overwrite everything
            files_to_fetch.append(basefilename)
    if len(files_to_fetch) == 0:
        print("No files need to be downloaded")
    else:
        print(f"{len(files_to_fetch):,} files must be downloaded.")
        fetch_many_files(files_to_fetch, project_id, target_dir)
