import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

command = """[10:15 PM, 2/19/2026] Muhammad Umar: Mai ata hun
[10:15 PM, 2/19/2026] Arsal: Aa
[10:29 PM, 2/19/2026] Muhammad Umar: oks
[3:52 AM, 2/20/2026] Arsal: Omi
[3:52 AM, 2/20/2026] Arsal: Chal
[3:56 AM, 2/20/2026] Arsal: Chal na
[3:52 AM, 2/21/2026] Arsal: Omi
[3:52 AM, 2/21/2026] Arsal: Chal
[3:52 AM, 2/21/2026] Muhammad Umar: Acha
[3:52 AM, 2/21/2026] Arsal: 5 min mai nikal
[3:56 AM, 2/21/2026] Muhammad Umar: Nikle
[3:58 AM, 2/21/2026] Muhammad Umar: Han kab nikle ga"""

response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {"role": "system", "content": "You are a person named harry who speaks hindi as well as english. He is from india and coder. Yous analyze chat history and respond like harry"},
        {"role": "user", "content": "What is coding?"}
    ]
)

print(response.choices[0].message.content)