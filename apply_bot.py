import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

class JobApplier:
    def __init__(self):
        print("🚀 Initializing Application Bot (Selenium)...")
        self.driver = None
        try:
            options = uc.ChromeOptions()
            # options.add_argument('--headless') 
            # Force version 142 to match installed browser (Fix for SessionNotCreatedException)
            self.driver = uc.Chrome(options=options, version_main=142)
            self.wait = WebDriverWait(self.driver, 20)
        except OSError:
            # Common UC error on Windows cleanup
            print("⚠️ Minor driver init error (WinError 6), retrying...")
            try:
                options = uc.ChromeOptions()
                self.driver = uc.Chrome(options=options, version_main=142)
                self.wait = WebDriverWait(self.driver, 20)
            except Exception as e:
                print(f"❌ Critical Driver Error: {e}")
        except Exception as e:
            print(f"❌ Driver Init Error: {e}")

    def login_linkedin(self, username, password):
        print("🔑 Logging into LinkedIn (Bot)...")
        try:
            self.driver.get("https://www.linkedin.com/login")
            time.sleep(2)
            
            if "feed" in self.driver.current_url:
                print("✅ Already logged in.")
                return

            self.driver.find_element(By.ID, "username").send_keys(username)
            self.driver.find_element(By.ID, "password").send_keys(password)
            self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
            
            print("⏳ Waiting for login (2FA/Captcha logic)...")
            time.sleep(5) 
            
            # Simple check
            if "checkpoint" not in self.driver.current_url:
                 print("✅ Login successful (likely).")
            else:
                 print("⚠️ Manual intervention likely needed for Captcha.")
                 time.sleep(15) 

        except Exception as e:
            print(f"❌ Login Error: {e}")

    def apply(self, job_url, resume_path):
        print(f"👉 Navigating to {job_url}")
        
        # Guard clause for dead driver
        if not self.driver:
            print("⚠️ Driver is missing. Reinitializing...")
            self.__init__()
            # Re-login might be needed here if not persistent, but for now we try to proceed or fail gracefully
        
        try:
            self.driver.get(job_url)
            time.sleep(3)

            # Attempt to find "Easy Apply"
            apply_btn = None
            try:
                apply_btn = self.driver.find_element(By.XPATH, "//button[contains(@class, 'jobs-apply-button')]")
            except:
                pass
            
            # If not found, look for generic text
            if not apply_btn:
                try:
                    apply_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Easy Apply')]")
                except:
                    pass

            if apply_btn:
                print("✅ 'Easy Apply' button found. Clicking...")
                apply_btn.click()
                time.sleep(2)
                
                # File Upload Check
                try:
                    file_input = self.driver.find_element(By.XPATH, "//input[@type='file']")
                    if file_input and os.path.exists(resume_path):
                        print(f"📂 Uploading resume: {os.path.basename(resume_path)}")
                        file_input.send_keys(resume_path)
                except Exception as e:
                    print("⚠️ Could not find file upload input directly.")

                print("🛑 Pausing for user review/submission to avoid bot detection on submit.")
                return "ready"
            
            else:
                print("ℹ️ Standard 'Apply' or 'Easy Apply' not detected cleanly. Opened for manual view.")
                return "opened"

        except Exception as e:
            if "invalid session id" in str(e).lower() or "disconnected" in str(e).lower():
                 print(f"❌ Critical Session Error: {e}")
                 self.driver = None # Force re-init next time
            else:
                 print(f"❌ Application Error: {e}")
            return "error"

    def close(self):
        # Aggressively suppress Windows WinError 6
        try:
            if self.driver:
                self.driver.quit()
        except OSError:
            pass # Expected on Windows UC
        except Exception:
            pass
        finally:
            self.driver = None
