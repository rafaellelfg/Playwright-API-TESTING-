import asyncio
import json
import uuid
import datetime
import os
from playwright.async_api import async_playwright

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE_PATH = os.path.join(SCRIPT_DIR, "logs.txt")
PDF_PATH = os.path.join(SCRIPT_DIR, "funny_role.pdf")

def log_message(message):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted_msg = f"[{now}] {message}\n"
    print(formatted_msg, end="")
    with open(LOG_FILE_PATH,"a", encoding="utf-8") as f:
        f.write(formatted_msg)


    
    

async def send_graphql_multipart():
    async with async_playwright() as p:
        
        
        
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()
        
        
        api_context = context.request

        api_url = "https://vilgain.cz/api/graphql/query" 
        web_url = "https://vilgain.cz/job-post-cz-2"
        try:    
            await page.goto(web_url, wait_until="domcontentloaded")
            
            
            selector = "h1.job__title:has-text('Job post CZ')" 
                
            element_exists = False
            try:
                await page.wait_for_selector(selector, timeout=5000)
                element_exists = True
            except:
                element_exists = False
            
            if element_exists :
            
                with open(PDF_PATH, "rb") as f:
                    file_bytes = f.read()
                
                    
                file_key = str(uuid.uuid4())
                
                headers = {
                    "Origin": "https://vilgain.cz",
                    "Referer": "https://vilgain.cz/",
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36",
                    "X-Vilgain-Waf-Bypass": "eshop-pwa"
                }
                
                variables_dict = {
                    "attachments": [None],
                    "confirm": True,
                    "firstName": "s",
                    "email": "wtf@gmail.com",
                    "id": str(uuid.uuid4()),
                    "jobId": 1359,
                    "lastName": "x",
                    "note": "67\n Online profile: \n Country: af \n Relevant links: ",
                    "phone": "+420 721 676 767",
                    "referrer": "OTHER",
                    "referrerDescription": ""
                }

                graphql_query = """mutation SubmitJobAnswer($attachments: [Upload!]!, $confirm: Boolean!, $email: Email!, $firstName: String!, $id: Uuid!, $jobId: Int, $lastName: String!, $note: String!, $phone: String!, $referrer: JobAnswerReferrer!, $referrerDescription: String!) {
                submitJobAnswer(
                    attachments: $attachments
                    confirm: $confirm
                    email: $email
                    firstName: $firstName
                    id: $id
                    jobId: $jobId
                    lastName: $lastName
                    note: $note
                    phone: $phone
                    referrer: $referrer
                    referrerDescription: $referrerDescription
                )
                }"""

                multipart_data = {
                    "query": graphql_query,
                    "variables": json.dumps(variables_dict),
                    "map": json.dumps({file_key: ["variables.attachments.0"]}),
                    file_key: {
                        "name": "resume.pdf",
                        "mimeType": "application/pdf",
                        "buffer": file_bytes
                    }
                }

                try:
                    response = await api_context.post(
                        api_url,
                        headers=headers,
                        multipart=multipart_data
                    )
                    
                    response_text = await response.text()
                    log_message(f"Status: {response.status} | Response: {response_text}")

                except Exception as e:
                    log_message(f"Error: {e}")
            else:
                log_message(f"IT fixed ")
        finally:
            await browser.close()
            

if __name__ == "__main__":
    asyncio.run(send_graphql_multipart())