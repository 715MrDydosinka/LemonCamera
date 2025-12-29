import aiohttp
import asyncio

class TelegramBot:
    bot_token: str

    def __init__(self, bot_token: str):
        self.bot_token = bot_token

    async def send_file(self, file_path, chat_id):
        url = f"https://api.telegram.org/bot{self.bot_token}/sendDocument"

        form_data = aiohttp.FormData()
        form_data.add_field('chat_id', chat_id)
        form_data.add_field('document', open(file_path, 'rb'), filename=file_path)

        async with aiohttp.ClientSession() as session:
            async with session.post(url, data=form_data) as response:
                if response.status == 200:
                   print("File sent successfully!")
                else:
                    print(f"Error: {response.status}, {await response.text()}")


    async def send_text(self, chat_id, text):
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
    
        params = {
            'chat_id': chat_id,
            'text': text
        }
    
        async with aiohttp.ClientSession() as session:
            async with session.post(url, params=params) as response:
                if response.status == 200:
                    print("Text message sent successfully!")
                else:
                    print(f"Error sending text: {response.status}, {await response.text()}")
