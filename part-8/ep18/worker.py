"""A worker process: claim a job, run each step, save it, repeat.
Steps already saved are skipped, so a new worker resumes a crashed job."""
import os, sys, time
from jobs import claim, finished_steps, save_step, finish
from pages import all_pages
from model import summarise


def log(line):
    with open("worker.log", "a") as f:
        f.write(f"[pid {os.getpid()}] {line}\n")


def work(job):
    pages = all_pages()
    done = finished_steps(job)
    if done:
        log(f"{job}: resume, {len(done)} steps already saved")
    for i, page in enumerate(pages, 1):
        if i in done:
            continue
        save_step(job, i, summarise(page))
        log(f"{job}: step {i}/{len(pages)} saved")
    finish(job)
    log(f"{job}: done")


if __name__ == "__main__":
    log("worker started")
    while True:
        job = claim()
        if job:
            work(job)
        else:
            time.sleep(0.5)
