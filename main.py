import os
import time
import pandas as pd
from dotenv import load_dotenv

import shutil

# New modules
import search_jobs
import tailor_resume
import apply_bot
import utils

def main():
    print("🤖 DevOps Job Automation Agent Starting...")
    
    # 0. Cleanup previous resumes (Robust)
    resume_dir = "generated_resumes"
    if os.path.exists(resume_dir):
        try:
            # Iterate and remove files individually to allow skipping locked ones
            for filename in os.listdir(resume_dir):
                file_path = os.path.join(resume_dir, filename)
                try:
                    if os.path.isfile(file_path) or os.path.islink(file_path):
                        os.unlink(file_path)
                    elif os.path.isdir(file_path):
                        shutil.rmtree(file_path)
                except Exception:
                    pass # Skip locked files
            print("🗑️ Cleared accessible previous resumes.")
        except Exception as e:
            print(f"⚠️ Could not fully clear resume folder: {e}")
    
    # Re-create ensures it exists for tailor_resume
    os.makedirs(resume_dir, exist_ok=True)
    
    load_dotenv()
    linkedin_user = os.getenv("LINKEDIN_USER")
    linkedin_pass = os.getenv("LINKEDIN_PASS")
    
    if not linkedin_user or not linkedin_pass:
        print("⚠️ Credentials missing in .env.")

    # 1. Search
    if not os.path.exists("jobs_found.csv"):
        jobs_df = search_jobs.search_jobs()
    else:
        print("📂 Loading existing jobs_found.csv...")
        jobs_df = pd.read_csv("jobs_found.csv")

    if jobs_df.empty:
        print("😴 No jobs found.")
        return

    # 2. Init Bot
    bot = apply_bot.JobApplier()
    if linkedin_user and linkedin_pass:
        bot.login_linkedin(linkedin_user, linkedin_pass)

    # 3. Process Loops
    count = 0
    safe_limit = 5

    for index, job in jobs_df.iterrows():
        if count >= safe_limit:
            print("🛑 Safe limit reached.")
            break
            
        try:
            title = str(job.get('title', 'Unknown'))
            company = str(job.get('company', 'Unknown'))
            job_url = str(job.get('job_url', ''))
            job_id = str(job.get('id', index))
            description = str(job.get('description', ''))

            print(f"\n--- Processing: {title} @ {company} ---")
            
            # Tailor
            resume_path = tailor_resume.tailor_resume(description, company, job_id)
            if not resume_path:
                print("⏭️ Resume generation failed. Skipping.")
                continue

            # Apply
            if job_url and "http" in job_url:
                status = bot.apply(job_url, resume_path)
                
                # Notify if we at least opened it / tried to apply
                if status in ["ready", "opened"]:
                    utils.send_notification(title, company, job_url, resume_path)
                    count += 1
            else:
                print("❌ Invalid Job URL.")

            print("⏳ Cooling down (10s)...")
            time.sleep(10)

        except Exception as e:
            print(f"❌ Error in loop: {e}")

    print("\n✅ Run Complete.")
    bot.close()

if __name__ == "__main__":
    main()
