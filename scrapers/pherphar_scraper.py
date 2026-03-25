
"""
MAHARASHTRA IGR PROPERTY REGISTRY SCRAPER WITH AUTOMATIC CAPTCHA SOLVING
Combines web scraping with OCR-based CAPTCHA automation
"""

import requests
from bs4 import BeautifulSoup
import time
import re
import json
from PIL import Image, ImageFilter, ImageEnhance
import pytesseract

# Set Tesseract path (adjust if installed elsewhere)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def preprocess_captcha(image_path):
    """Preprocess CAPTCHA image for better OCR accuracy with multiple techniques"""
    try:
        img = Image.open(image_path)
        
        # Convert to grayscale if not already
        if img.mode != 'L':
            img = img.convert('L')
        
        # Try multiple preprocessing approaches
        preprocessed_images = []
        
        # Original approach
        img1 = img.copy()
        enhancer = ImageEnhance.Contrast(img1)
        img1 = enhancer.enhance(2.0)
        img1 = img1.point(lambda x: 0 if x < 128 else 255)
        img1 = img1.filter(ImageFilter.MedianFilter(size=3))
        preprocessed_images.append(img1)
        
        # High contrast approach
        img2 = img.copy()
        enhancer = ImageEnhance.Contrast(img2)
        img2 = enhancer.enhance(3.0)
        img2 = img2.point(lambda x: 0 if x < 140 else 255)
        img2 = img2.filter(ImageFilter.MedianFilter(size=3))
        preprocessed_images.append(img2)
        
        # Low threshold approach
        img3 = img.copy()
        enhancer = ImageEnhance.Contrast(img3)
        img3 = enhancer.enhance(2.5)
        img3 = img3.point(lambda x: 0 if x < 100 else 255)
        img3 = img3.filter(ImageFilter.MedianFilter(size=3))
        preprocessed_images.append(img3)
        
        # Save the first one for debugging
        preprocessed_images[0].save('captcha_processed.png')
        
        return preprocessed_images
        
    except Exception as e:
        print(f"   Error preprocessing image: {e}")
        return [Image.open(image_path).convert('L')]

def solve_captcha_ocr(image_path, max_retries=5):
    """Solve CAPTCHA using Tesseract OCR with multiple attempts and preprocessing variations"""
    preprocessed_images = preprocess_captcha(image_path)
    
    # Different OCR configurations to try
    configs = [
        '--psm 8 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
        '--psm 10 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
        '--psm 8 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -c tessedit_pageseg_mode=8',
        '--psm 6 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
        '--psm 8 --oem 1 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',
    ]
    
    for attempt in range(max_retries):
        try:
            # Choose preprocessing based on attempt
            img_index = attempt % len(preprocessed_images)
            processed_img = preprocessed_images[img_index]
            
            # Choose config
            config_index = attempt % len(configs)
            config = configs[config_index]
            
            # Try OCR
            text = pytesseract.image_to_string(processed_img, config=config)
            
            # Clean the text
            text = text.strip().upper()
            text = re.sub(r'[^A-Z0-9]', '', text)
            
            print(f"   Attempt {attempt+1}: OCR result: '{text}' (preprocess {img_index+1}, config {config_index+1})")
            
            # Validate result - accept 4-8 characters to be more lenient
            if 4 <= len(text) <= 8 and text.isalnum():
                print(f"   ✓ CAPTCHA solved: {text}")
                return text
                
        except Exception as e:
            print(f"   Attempt {attempt+1} failed: {e}")
    
    return None

def solve_captcha_from_url(captcha_url, headers=None):
    """
    Download CAPTCHA from URL and solve it using OCR
    
    Args:
        captcha_url (str): URL of the CAPTCHA image
        headers (dict): Optional headers for the request
    
    Returns:
        str: Solved CAPTCHA text, or None if failed
    """
    try:
        # Download CAPTCHA image
        if headers:
            resp = requests.get(captcha_url, headers=headers)
        else:
            resp = requests.get(captcha_url)
        
        if resp.status_code != 200:
            print(f"   ✗ Failed to download CAPTCHA: {resp.status_code}")
            return None
        
        # Save to temporary file
        captcha_path = 'temp_captcha.png'
        with open(captcha_path, 'wb') as f:
            f.write(resp.content)
        
        print(f"   ✓ CAPTCHA downloaded to {captcha_path}")
        
        # Solve with OCR
        captcha_text = solve_captcha_ocr(captcha_path)
        
        # Clean up
        import os
        try:
            os.remove(captcha_path)
        except:
            pass
        
        return captcha_text
        
    except Exception as e:
        print(f"   ✗ Error solving CAPTCHA: {e}")
        return None

def solve_captcha_from_file(image_path):
    """
    Solve CAPTCHA from local image file
    
    Args:
        image_path (str): Path to the CAPTCHA image file
    
    Returns:
        str: Solved CAPTCHA text, or None if failed
    """
    try:
        captcha_text = solve_captcha_ocr(image_path)
        return captcha_text
    except Exception as e:
        print(f"   ✗ Error solving CAPTCHA: {e}")
        return None

def parse_ajax_response(text):
    """Parse ASP.NET AJAX pipe-delimited response"""
    result = {'panels': {}, 'fields': {}}
    
    parts = text.split('|')
    i = 0
    while i < len(parts):
        if parts[i] == 'updatePanel' and i + 2 < len(parts):
            panel_id = parts[i+1]
            # Content is everything until next keyword or end
            content_start = i + 2
            content = '|'.join(parts[content_start:])
            # Find next keyword
            next_i = content_start
            while next_i < len(parts) and parts[next_i] not in ['updatePanel', 'hiddenField']:
                next_i += 1
            if next_i > content_start:
                content = '|'.join(parts[content_start:next_i])
            result['panels'][panel_id] = content
            i = next_i
        elif parts[i] == 'hiddenField' and i + 2 < len(parts):
            field_name = parts[i+1]
            field_value = parts[i+2]
            result['fields'][field_name] = field_value
            i += 3
        else:
            i += 1
    
    return result

def extract_table_data(html):
    """Extract data from results table"""
    soup = BeautifulSoup(html, 'html.parser')
    table = soup.find('table', {'id': 'RegistrationGrid'})
    
    if not table:
        return []
    
    results = []
    rows = table.find_all('tr')[1:]  # Skip header
    
    for row in rows:
        cells = row.find_all('td')
        if len(cells) >= 9:
            results.append({
                'DocNo': cells[0].text.strip(),
                'DName': cells[1].text.strip(),
                'RDate': cells[2].text.strip(),
                'SROName': cells[3].text.strip(),
                'SellerName': cells[4].text.strip(),
                'PurchaserName': cells[5].text.strip(),
                'PropertyDescription': cells[6].text.strip(),
                'SROCode': cells[7].text.strip(),
                'Status': cells[8].text.strip()
            })
    
    return results

def extract_no_records_message(html):
    """FIXED: Extract 'no records found' message from response"""
    soup = BeautifulSoup(html, 'html.parser')
    msg_span = soup.find('span', {'id': 'lblMsgCTS1'})
    if msg_span:
        msg_text = msg_span.get_text(strip=True)
        # Check for Marathi/Hindi indicators of "not found"
        if 'नाही' in msg_text or 'आढळून आलेली नाही' in msg_text:
            return "NO_RECORDS"
        if 'not found' in msg_text.lower() or 'no records' in msg_text.lower():
            return "NO_RECORDS"
    return None

def scrape_igr(year, district, taluka, village, property_no):
    """Main scraper - performs search for one year"""
    
    session = requests.Session()
    base_url = "https://freesearchigrservice.maharashtra.gov.in/"
    
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': '*/*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Origin': base_url.rstrip('/'),
        'Referer': base_url,
    })
    
    # Step 1: Get initial page
    print("\n" + "="*70)
    print(f"SEARCHING YEAR {year}")
    print("="*70)
    print("\nStep 1: Getting initial page...")
    
    resp = session.get(base_url)
    print(f"  Initial page response: {resp.status_code}")
    soup = BeautifulSoup(resp.text, 'html.parser')
    
    form_data = {}
    for inp in soup.find_all('input', type='hidden'):
        name = inp.get('name')
        value = inp.get('value', '')
        if name:
            form_data[name] = value
    
    print(f"  ✓ Got initial state ({len(form_data)} fields)")
    
    # Step 2: Click "Rest of Maharashtra"
    print("\nStep 2: Clicking 'Rest of Maharashtra'...")
    
    form_data['btnOtherdistrictSearch'] = 'Rest of Maharashtra / उर्वरित महाराष्ट्र'
    form_data['ScriptManager1'] = 'UpdatePanel1|btnOtherdistrictSearch'
    form_data['__ASYNCPOST'] = 'true'
    
    resp = session.post(
        base_url,
        data=form_data,
        headers={
            'X-Requested-With': 'XMLHttpRequest',
            'X-MicrosoftAjax': 'Delta=true',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        }
    )
    
    ajax_data = parse_ajax_response(resp.text)
    form_data.update(ajax_data['fields'])
    
    # Also parse hidden fields from panels
    for panel_id, content in ajax_data['panels'].items():
        soup = BeautifulSoup(content, 'html.parser')
        for inp in soup.find_all('input', type='hidden'):
            name = inp.get('name')
            value = inp.get('value', '')
            if name:
                form_data[name] = value
    
    # Save button response for debugging
    with open(f'button_response_{year}.txt', 'w', encoding='utf-8') as f:
        f.write(resp.text)
    
    print(f"  ✓ Got search form")
    
    time.sleep(1)  # Delay between requests
    
    # Step 3: Select District
    print("\nStep 3: Selecting District...")
    form_data['ddlDistrict1'] = str(district)
    form_data['ScriptManager1'] = 'UpMain|ddlDistrict1'
    form_data['__EVENTTARGET'] = 'ddlDistrict1'
    form_data['__EVENTARGUMENT'] = ''
    
    resp = session.post(
        base_url,
        data=form_data,
        headers={
            'X-Requested-With': 'XMLHttpRequest',
            'X-MicrosoftAjax': 'Delta=true',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        }
    )
    
    ajax_data = parse_ajax_response(resp.text)
    form_data.update(ajax_data['fields'])
    
    # Also parse hidden fields from panels
    for panel_id, content in ajax_data['panels'].items():
        soup = BeautifulSoup(content, 'html.parser')
        for inp in soup.find_all('input', type='hidden'):
            name = inp.get('name')
            value = inp.get('value', '')
            if name:
                form_data[name] = value
    
    print(f"  ✓ District selected")
    
    time.sleep(1)
    
    # Step 4: Select Taluka
    print("\nStep 4: Selecting Taluka...")
    form_data['ddltahsil'] = str(taluka)
    form_data['ScriptManager1'] = 'UpMain|ddltahsil'
    form_data['__EVENTTARGET'] = 'ddltahsil'
    form_data['__EVENTARGUMENT'] = ''
    
    resp = session.post(
        base_url,
        data=form_data,
        headers={
            'X-Requested-With': 'XMLHttpRequest',
            'X-MicrosoftAjax': 'Delta=true',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        }
    )
    
    ajax_data = parse_ajax_response(resp.text)
    form_data.update(ajax_data['fields'])
    
    # Also parse hidden fields from panels
    for panel_id, content in ajax_data['panels'].items():
        soup = BeautifulSoup(content, 'html.parser')
        for inp in soup.find_all('input', type='hidden'):
            name = inp.get('name')
            value = inp.get('value', '')
            if name:
                form_data[name] = value
    
    print(f"  ✓ Taluka selected")
    
    time.sleep(1)
    
    # Get village code from dropdown
    village_code = village if village.isdigit() else None
    if not village_code:
        print("  Looking for village dropdown...")
        for panel_id, content in ajax_data['panels'].items():
            if 'ddlvillage' in content:
                print(f"  Found ddlvillage in panel {panel_id}")
                soup = BeautifulSoup(content, 'html.parser')
                select = soup.find('select', {'id': 'ddlvillage'})
                if select:
                    print(f"  Select found, {len(select.find_all('option'))} options")
                    for option in select.find_all('option'):
                        print(f"    Option: '{option.text.strip()}' -> {option.get('value')}")
                        if option.text.strip() == village:
                            village_code = option.get('value')
                            print(f"  ✓ Found village code: {village_code} for '{village}'")
                            break
                    if village_code:
                        break
                else:
                    print("  Select not found")
            else:
                print(f"  Panel {panel_id} does not contain ddlvillage")
        if not village_code:
            print(f"  ✗ Village '{village}' not found in dropdown")
            return []
    
    # Step 5-6: Download CAPTCHA, solve, and submit search with retry on failure
    max_captcha_retries = 3
    for captcha_attempt in range(max_captcha_retries):
        print(f"\nStep 5-{6+captcha_attempt}: CAPTCHA attempt {captcha_attempt+1}/{max_captcha_retries}")
        
        # For retries after first, refresh the CAPTCHA
        if captcha_attempt > 0:
            print("  Refreshing CAPTCHA...")
            refresh_data = form_data.copy()
            refresh_data.update({
                'ScriptManager1': 'UpMain|imgCaptcha_new',
                '__EVENTTARGET': 'imgCaptcha_new',
                '__EVENTARGUMENT': '',
                '__ASYNCPOST': 'true',
            })
            
            resp = session.post(
                base_url,
                data=refresh_data,
                headers={
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-MicrosoftAjax': 'Delta=true',
                    'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
                }
            )
            
            if resp.status_code == 200:
                ajax_data = parse_ajax_response(resp.text)
                form_data.update(ajax_data['fields'])
                # Update panels if needed
                for panel_id, content in ajax_data['panels'].items():
                    if 'imgCaptcha_new' in content:
                        # Update the panel content for CAPTCHA
                        pass  # We'll search again below
                print("  ✓ CAPTCHA refreshed")
                time.sleep(1)
            else:
                print(f"  ✗ Failed to refresh CAPTCHA: {resp.status_code}")
        
        # Step 5: Download and solve CAPTCHA
        print("  Downloading and solving CAPTCHA...")
        captcha_found = False
        captcha_text = None
        
        for panel_id, content in ajax_data['panels'].items():
            if 'imgCaptcha_new' in content:
                soup = BeautifulSoup(content, 'html.parser')
                captcha_img = soup.find('img', {'id': 'imgCaptcha_new'})
                if captcha_img:
                    captcha_src = captcha_img.get('src', '')
                    if captcha_src:
                        # Fix URL
                        if not captcha_src.startswith('http'):
                            if captcha_src.startswith('/'):
                                captcha_url = 'https://freesearchigrservice.maharashtra.gov.in' + captcha_src
                            else:
                                captcha_url = 'https://freesearchigrservice.maharashtra.gov.in/' + captcha_src.lstrip('/')
                        else:
                            captcha_url = captcha_src
                        
                        print(f"   CAPTCHA URL: {captcha_url}")
                        
                        captcha_resp = session.get(captcha_url)
                        if captcha_resp.status_code == 200:
                            with open('debug_captcha.png', 'wb') as f:
                                f.write(captcha_resp.content)
                            print("   ✓ CAPTCHA downloaded")
                            
                            # Automatically solve CAPTCHA
                            captcha_text = solve_captcha_from_file('debug_captcha.png')
                            if captcha_text:
                                print(f"   ✓ CAPTCHA solved: {captcha_text}")
                                captcha_found = True
                            else:
                                print("   ✗ Failed to solve CAPTCHA")
                                break
                        else:
                            print(f"   ✗ Failed to download CAPTCHA: {captcha_resp.status_code}")
                            break
                else:
                    print("   ✗ CAPTCHA img not found in panel!")
                    break
        if not captcha_found:
            print("   ✗ No CAPTCHA panel found!")
            return []
        
        # Step 6: Submit search
        print("  Submitting search...")
        print(f"  Year: {year}, District: {district}, Taluka: {taluka}")
        print(f"  Village: {village}, Property: {property_no}")
        print(f"  CAPTCHA: {captcha_text}")
        
        # Build search request - CORRECT way based on HTML
        search_data = {
            'ScriptManager1': 'upRegistrationGrid|btnSearch_RestMaha',  # Correct button!
            'ddlFromYear1': str(year),
            'ddlDistrict1': str(district),
            'ddltahsil': str(taluka),
            'ddlvillage': village_code,
            'txtAttributeValue1': str(property_no),
            'txtImg1': captcha_text,
            'FS_PropertyNumber': '',
            'FS_IGR_FLAG': '',
            '__EVENTTARGET': '',  # Empty for button click
            '__EVENTARGUMENT': '',  # Empty for button click
            '__LASTFOCUS': '',
            '__VIEWSTATE': form_data.get('__VIEWSTATE', ''),
            '__VIEWSTATEGENERATOR': form_data.get('__VIEWSTATEGENERATOR', 'BE9F1233'),
            '__EVENTVALIDATION': form_data.get('__EVENTVALIDATION', ''),
            '__ASYNCPOST': 'true',
            'btnSearch_RestMaha': 'शोध / Search',  # The actual button click
            'ctl00$ContentPlaceHolder1$rblSearchType': '2',  # Property search type
        }
        
        print(f"  Debug: __VIEWSTATE length: {len(form_data.get('__VIEWSTATE', ''))}")
        print(f"  Debug: __EVENTVALIDATION length: {len(form_data.get('__EVENTVALIDATION', ''))}")
        
        resp = session.post(
            base_url,
            data=search_data,
            headers={
                'X-Requested-With': 'XMLHttpRequest',
                'X-MicrosoftAjax': 'Delta=true',
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            }
        )
        
        print(f"\n  Response: {resp.status_code}, {len(resp.text)} chars")
        if resp.status_code != 200:
            print(f"  ✗ HTTP Error: {resp.status_code}")
            if captcha_attempt < max_captcha_retries - 1:
                print("  Retrying with new CAPTCHA...")
                time.sleep(1)
                continue
            else:
                return []
        
        # Save response for debugging
        with open(f'response_{year}.txt', 'w', encoding='utf-8') as f:
            f.write(resp.text)
        
        # Parse results
        ajax_result = parse_ajax_response(resp.text)
        
        print(f"  Parsed {len(ajax_result['panels'])} panels, {len(ajax_result['fields'])} fields")
        
        results = []
        no_records_msg = None
        
        for panel_id, content in ajax_result['panels'].items():
            if 'RegistrationGrid' in content:
                print(f"  ✓ Found results panel: {panel_id}")
                results = extract_table_data(content)
                
                with open(f'results_{year}.html', 'w', encoding='utf-8') as f:
                    f.write(content)
                break
            # FIXED: Also check for "no records found" message
            no_records_msg = extract_no_records_message(content)
            if no_records_msg == "NO_RECORDS":
                print(f"  ○ Backend indicates: No records found for this criteria")
                break
        
        if results:
            # We found records - success!
            print(f"\n  ✓ SUCCESS: Found {len(results)} records")
            for i, record in enumerate(results, 1):
                print(f"    {i}. Doc #{record['DocNo']}: {record['DName']} dated {record['RDate']}")
            return results  # Return successfully, don't retry
        
        if no_records_msg == "NO_RECORDS":
            # Backend explicitly says no records - don't retry
            print(f"\n  ○ No records in database for year {year}")
            return []  # Return empty list, NOT an error
        
        # Check for actual errors
        error_found = False
        captcha_error = False
        for panel_id, content in ajax_result['panels'].items():
            content_lower = content.lower()
            if 'error' in content_lower or 'invalid' in content_lower or 'wrong' in content_lower:
                print(f"  ✗ ERROR in panel {panel_id}: {content[:200]}...")
                error_found = True
                if 'captcha' in content_lower:
                    captcha_error = True
                break
        
        if captcha_error and captcha_attempt < max_captcha_retries - 1:
            print("  CAPTCHA error detected, retrying with new CAPTCHA...")
            time.sleep(2)  # Wait before retry
            continue
        elif not results and not error_found and not no_records_msg:
            # Empty results but no error message and not an explicit "no records" - might be issue
            print(f"  ⚠ Unusual: No results grid, no error, no 'no records' message")
            print(f"  Response panels: {list(ajax_result['panels'].keys())}")
            if captcha_attempt < max_captcha_retries - 1:
                print("  Retrying...")
                time.sleep(2)
                continue
            else:
                return None  # Return error state
        else:
            # Persistent error after retries
            print(f"  ✗ Persistent error after {max_captcha_retries} attempts")
            return None  # Error
    
    return results

def run_pherphar_scraper(
    district,
    taluka,
    village,
    survey_no,
    start_year,
    end_year,
    person_name=None
):
    """
    Main function used by Django backend
    Returns JSON transaction history
    """

    all_results = []

    for year in range(start_year, end_year - 1, -1):

        try:
            results = scrape_igr(
                year,
                district,
                taluka,
                village,
                survey_no
            )

            if results:
                for record in results:

                    # Optional owner filtering
                    if person_name:
                        seller = record.get("SellerName", "")
                        buyer = record.get("PurchaserName", "")

                        if person_name.lower() not in seller.lower() and \
                           person_name.lower() not in buyer.lower():
                            continue

                    all_results.append({
                        "year": year,
                        "document_no": record["DocNo"],
                        "document_type": record["DName"],
                        "registration_date": record["RDate"],
                        "sro_name": record["SROName"],
                        "seller": record["SellerName"],
                        "buyer": record["PurchaserName"],
                        "property_description": record["PropertyDescription"],
                        "status": record["Status"]
                    })

        except Exception as e:
            print(f"Error scraping year {year}: {e}")

    return {
        "district": district,
        "taluka": taluka,
        "village": village,
        "survey_no": survey_no,
        "transactions": all_results
    }