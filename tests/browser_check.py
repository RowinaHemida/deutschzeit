"""Optional end-to-end smoke test. Requires Playwright + Chromium."""
import os,sys,tempfile,time,subprocess,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
env={**os.environ,'DEUTSCHZEIT_DB':str(Path(tempfile.mkdtemp())/'browser.sqlite3'),'PORT':'8765'}
server=subprocess.Popen([sys.executable,'run.py'],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 for i in range(100):
  try:urllib.request.urlopen('http://127.0.0.1:8765/');break
  except OSError:time.sleep(.1)
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
  p=browser.new_page(viewport={'width':1440,'height':960});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto('http://127.0.0.1:8765/');p.get_by_role('button',name='New here? Create an account').click();p.locator('#name').fill('Rona');p.locator('#email').fill('browser@example.org');p.locator('#password').fill('browser-password-123');p.get_by_role('button',name='Create account',exact=True).click()
  for choice in ['A2.1','C1.2','Studied A1','Grammar','I forget previous material','Arabic + English + German','15 min','Visual and practical','C1']:
   p.get_by_role('button',name=choice,exact=True).click();p.get_by_role('button',name='Continue',exact=True).click()
  p.get_by_role('button',name='Continue',exact=True).click();p.get_by_role('button',name='All skills',exact=True).click();p.get_by_role('button',name='Continue',exact=True).click();p.locator('#oninput').fill('Robotics, engineering, UI/UX');p.get_by_role('button',name='Continue',exact=True).click();p.locator('#oninput').fill('Ausbildung');p.get_by_role('button',name='Create my roadmap').click();p.get_by_role('heading',name='Guten Tag, Rona!').wait_for()
  if os.environ.get('SCREENSHOT_DIR'):p.screenshot(path=str(Path(os.environ['SCREENSHOT_DIR'])/'deutschzeit-desktop.png'),full_page=True)
  p.get_by_role('button',name='Continue learning').click();p.get_by_role('heading',name='Visual introduction').wait_for();p.get_by_role('button',name='Next →').click();p.get_by_role('heading',name='Learning objective').wait_for();p.reload();p.get_by_role('button',name='Continue learning').click();p.get_by_role('heading',name='Learning objective').wait_for()
  p.get_by_role('button',name='← Library').click();p.get_by_role('button',name='Vocabulary',exact=True).click();p.get_by_role('button',name='Open card').first.click();p.get_by_role('button',name='Show answer').click();p.get_by_role('button',name='Again',exact=True).click();p.get_by_role('heading',name='Session complete!').wait_for()
  p.get_by_role('button',name='Practice',exact=True).first.click();p.get_by_role('button',name='Mixed practice',exact=False).click();p.get_by_role('button',name='eine',exact=True).click();p.get_by_role('button',name='Check answer').click();p.get_by_text('Correct answer:',exact=False).wait_for();p.get_by_role('button',name='Try again').click();p.get_by_role('button',name='ein',exact=True).click();p.get_by_role('button',name='Check answer').click();p.get_by_role('heading',name='Richtig! Good work.').wait_for()
  p.get_by_role('button',name='Home',exact=True).first.click();p.set_viewport_size({'width':428,'height':926});p.get_by_role('heading',name='Guten Tag, Rona!').wait_for();assert p.evaluate('document.documentElement.scrollWidth <= window.innerWidth');
  if os.environ.get('SCREENSHOT_DIR'):p.screenshot(path=str(Path(os.environ['SCREENSHOT_DIR'])/'deutschzeit-mobile.png'),full_page=True)
  p.get_by_role('button',name='Profile',exact=True).last.click();p.get_by_role('button',name='Sign out').click();p.get_by_role('heading',name='Willkommen zurück!').wait_for();p.locator('#email').fill('browser@example.org');p.locator('#password').fill('browser-password-123');p.get_by_role('button',name='Sign in',exact=True).click();p.get_by_role('heading',name='Guten Tag, Rona!').wait_for();assert not errors,errors
  print('Browser checks passed: signup, onboarding, dashboard, lesson resume, flashcards, feedback, mobile overflow, logout/login.');browser.close()
finally:server.terminate();server.wait(timeout=10)
