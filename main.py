import sys
import time
import subprocess
import ctypes

from selenium import webdriver
from selenium.common import TimeoutException, UnexpectedAlertPresentException
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select


def wait(sec):
    time.sleep(sec)

def set_up(headless=False):
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")

    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(5)

    print ("Browser Launched")

    return driver

def login(driver, email, pwd):
    driver.get('https://my.usf.edu')
    wait(4)

    assert "Sign in" in driver.title
    email_box = driver.find_element(By.NAME, 'loginfmt')
    email_box.send_keys(email)
    wait(0.5)

    driver.find_element(By.ID, 'idSIButton9').send_keys(Keys.RETURN)
    wait(2.5)

    try:
        pwd_box = driver.find_element(By.NAME, 'passwd')
        pwd_box.send_keys(pwd)
    except Exception:
        raise Exception("Email login failed, ensure email is correct.")
    wait(0.5)

    driver.find_element(By.ID, 'idSIButton9').send_keys(Keys.RETURN)
    wait(4)

def input_subprocess():
    if sys.executable.endswith('pythonw.exe'):
        ctypes.windll.kernel32.AllocConsole()
        if hwnd := ctypes.windll.kernel32.GetConsoleWindow():
            ctypes.windll.user32.ShowWindow(hwnd, 0)

    alt_cmd = subprocess.Popen(
        ['python.exe', 'input.py'], text=True, stdout=subprocess.PIPE, creationflags=subprocess.CREATE_NEW_CONSOLE)
    alt_cmd.wait()

    ctypes.windll.kernel32.FreeConsole()

    return alt_cmd.stdout.read().strip()

def two_step(driver):
    if "Verify your identity" not in driver.page_source and "Approve sign in request" not in driver.page_source:
        raise Exception("Password verification failed, ensure password is correct.")

    print("Login stage one complete, proceeding to two-step verification.")

    if "Verify your identity" in driver.page_source:
        print ("Two-step verification mode: text message.")
        driver.find_element(By.XPATH, "//div[contains(@class, 'table')]").send_keys(Keys.RETURN)

        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.NAME, 'otc'))
        )

        two_step_box = driver.find_element(By.NAME, 'otc')

        code = input_subprocess()

        two_step_box.send_keys(code)

        driver.find_element(By.ID, 'idSubmit_SAOTCC_Continue').send_keys(Keys.RETURN)

    elif "Approve sign in request" in driver.page_source:
        # print("Two-step verification mode: authenticator app. This is not currently a supported mode, please change to text message verification and try again.")
        auth_num = driver.find_element(By.XPATH, "//div[contains(@class, 'displaySign')]").text
        print("Authentication number: " + auth_num)
        WebDriverWait(driver, 180).until(
            EC.presence_of_element_located((By.ID, "idBtn_Back"))
        )



    try:
        stay_no = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, "idBtn_Back"))
        )
    except TimeoutException:
        raise Exception("Session timed out, relaunch.")

    stay_no.send_keys(Keys.RETURN)

    try:
        WebDriverWait(driver, 30).until(EC.title_is("Home"))
    except TimeoutException:
        raise Exception("Login failed, ensure you do not select any options beyond inserting the authentication number.")

    print("Login successful, beginning search for seats.")

def search_class(driver, courseid):
    subject = courseid.split(' ')[0]
    cNum = courseid.split(' ')[1]

    driver.get("https://studentssb9.it.usf.edu/StudentSelfService/") # this step is needed to ensure microsoft login works correctly
    WebDriverWait(driver, 30).until(EC.title_is("Student Services Dashboard"))

    driver.get("https://bannersso.usf.edu/ssomanager/c/SSB?pkg=https://usfonline.admin.usf.edu/pls/prod/twbkwbis.P_GenMenu?name=bmenu.P_RegMnu") # this step is required to ensure that further links are valid
    WebDriverWait(driver, 30).until(EC.title_is("Registration"))

    driver.get("https://usfonline.admin.usf.edu/pls/prod/bwskfcls.p_sel_crse_search") # search page

    dropdown = Select(WebDriverWait(driver, 60).until(
        EC.presence_of_element_located((By.NAME, "p_term"))
    ))
    dropdown.select_by_index(4) # This corresponds to the semester to register for, may have to be changed each semester. If it's not working, try selecting the correct semester; the list is 0-indexed.
    wait(0.5)

    driver.find_element(By.XPATH, "//input[@type='submit']").send_keys(Keys.RETURN)

    subject_box = WebDriverWait(driver, 60).until(
        EC.presence_of_element_located((By.NAME, "sel_subj"))
    )
    chosen_subject = subject_box.find_element(By.XPATH, "//option[contains(text(),'" + subject + "')]")
    chosen_subject.click()

    cNum_box = driver.find_element(By.NAME, 'sel_crse')
    cNum_box.send_keys(cNum)

    open_only = driver.find_element(By.NAME, 'open_only')
    open_only.click() # this is needed to ensure that classes with no seats are shown too
    wait(0.5)

    driver.find_element(By.NAME, "SUB_BTN").send_keys(Keys.RETURN)
    wait(2)

def find_seats(driver, CRN):
    assert "Look Up Classes" in driver.title
    if "No classes were found that meet your search criteria" in driver.page_source:
        raise Exception("No classes were found for that subject and course number")
    crn_row = driver.find_element(By.XPATH, "//tr[td/a[contains(text(),'" + CRN + "')]]/child::td[14]") # this grabs the course id box
    seats = crn_row.text
    return int(seats)

def sign_up(driver, CRN):
    driver.get(
        "https://studentssb9.it.usf.edu/StudentSelfService/")  # this step is needed to ensure microsoft login works correctly. don't ask me why, i'm not william gates
    WebDriverWait(driver, 30).until(EC.title_is("Student Services Dashboard"))

    driver.get(
        "https://bannersso.usf.edu/ssomanager/c/SSB?pkg=https://usfonline.admin.usf.edu/pls/prod/twbkwbis.P_GenMenu?name=bmenu.P_RegMnu")  # this step is required to ensure that further links are valid
    WebDriverWait(driver, 30).until(EC.title_is("Registration"))

    driver.get("https://usfonline.admin.usf.edu/pls/prod/bwskfreg.P_AltPin")  # signup page

    dropdown = Select(WebDriverWait(driver, 60).until(
        EC.presence_of_element_located((By.NAME, "term_in"))
    ))
    dropdown.select_by_index(0) # Selects an option from a dropdown that practically never changes. If it does, open an issue.
    wait(0.5)

    driver.find_element(By.XPATH, "//input[@type='submit']").send_keys(Keys.RETURN)
    wait(1)

    assert "Add or Drop Classes" in driver.title

    crn_box = driver.find_element(By.ID, "crn_id1")
    crn_box.send_keys(CRN)
    wait(0.5)

    driver.find_element(By.XPATH, "//input[@type='submit' and @value='Submit Changes']").send_keys(Keys.RETURN)
    wait(10)
    return True

def execute():
    with open("params.txt", "r") as info:
        email = info.readline().strip()
        pwd = info.readline().strip()
        info.readline()
        classes = []
        while True:
            classes.append([info.readline().strip(), info.readline().strip()])
            if not info.readline():
                break

    try:
        web_driver = None
        web_driver = set_up(True)
        login(web_driver, email, pwd)
        two_step(web_driver)
        while True:
            for cid, crn in classes:
                try:
                    search_class(web_driver, cid)
                    if find_seats(web_driver, crn) > 0:
                        for _ in range(10):
                            print("CLASS " + crn + " OPEN")
                        sign_up(web_driver, crn)
                        web_driver.quit()
                        sys.exit(0)
                    else:
                        print("No seats open for " + crn + ", checking next class.")
                except UnexpectedAlertPresentException:
                    continue
            wait(180)
    except Exception as e:
        print("Error: ", str(e))
        if web_driver != None:
            web_driver.quit()
        sys.exit(1)

if __name__ == '__main__':
    execute()