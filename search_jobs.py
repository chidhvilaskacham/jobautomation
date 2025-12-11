import pandas as pd
from jobspy import scrape_jobs
import os

def search_jobs():
    """
    Searches for multiple DevOps-related roles.
    """
    search_terms = ["DevOps Engineer", "Cloud Engineer", "SRE"]
    all_jobs = []

    print("🔍 Starting Job Search...")

    for term in search_terms:
        print(f"👉 Searching for '{term}'...")
        try:
            jobs = scrape_jobs(
                site_name=["linkedin", "indeed", "glassdoor"],
                search_term=term,
                results_wanted=10, 
                hours_old=24,
                country_watchlist=["USA"],
            )
            if not jobs.empty:
                print(f"   ✅ Found {len(jobs)} jobs for '{term}'.")
                all_jobs.append(jobs)
            else:
                 print(f"   ❌ No jobs found for '{term}'.")
        except Exception as e:
            print(f"   ❌ Error searching for '{term}': {e}")

    if not all_jobs:
        print("❌ No jobs found across all specific queries.")
        return pd.DataFrame()

    combined_jobs = pd.concat(all_jobs, ignore_index=True)
    # Remove duplicates based on job_url or id if possible
    if 'job_url' in combined_jobs.columns:
        combined_jobs = combined_jobs.drop_duplicates(subset=['job_url'])
    
    print(f"✅ Total Unique Jobs Found: {len(combined_jobs)}")

    # 1. Reorder columns for the main file (Bot use)
    # Put important columns first, description last
    cols_priority = ['title', 'company', 'job_url', 'location', 'date_posted', 'site']
    existing_cols = [c for c in cols_priority if c in combined_jobs.columns]
    # remaining columns (including description)
    other_cols = [c for c in combined_jobs.columns if c not in cols_priority]
    
    combined_jobs = combined_jobs[existing_cols + other_cols]
    
    # Save full data for the bot
    combined_jobs.to_csv("jobs_found.csv", index=False, quoting=1, quotechar='"', escapechar='\\')
    print("💾 Saved full data to jobs_found.csv (used by the bot).")
    
    # 2. Save a reduced 'view' file for the user
    # formatting job_url as a hyperlink formula for Excel is flaky, so we just keep it as text
    if existing_cols:
        combined_jobs[existing_cols].to_csv("jobs_summary.csv", index=False)
        print("💾 Saved clean job list to jobs_summary.csv (for your review).")
    
    return combined_jobs

if __name__ == "__main__":
    search_jobs()
