# Please install OpenAI SDK first: `pip3 install openai`
import os
from openai import OpenAI

os.environ.get('LLM_API_KEY', 'your_api_key_here')  # Set
os.environ.get('LLM_MODEL', 'gpt-4.1-mini')  # Set
os.environ.get('LLM_BASE_URL', 'https://api.openai.com/v1')  # Set

print("LLM_API_KEY:", os.environ.get('LLM_API_KEY'))
print("LLM_MODEL:", os.environ.get('LLM_MODEL'))
print("LLM_BASE_URL:", os.environ.get('LLM_BASE_URL'))

client = OpenAI(
    api_key=os.environ.get('LLM_API_KEY'),
    base_url=os.environ.get('LLM_BASE_URL'))

response = client.chat.completions.create(
    model=os.environ.get('LLM_MODEL'),
    messages=[
        {"role": "system", "content": "You are a helpful assistant"},
        {"role": "user", "content": "Hello"},
    ],
    stream=False,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}}
)

print(response.choices[0].message.content)