import aiohttp
import asyncio
import os
from typing import Optional, Union, BinaryIO
import mimetypes

class AsyncTelegramFileSender:
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
    
    async def _make_request(self, method: str, endpoint: str, data: dict = None, files: dict = None) -> dict:
        """Make async HTTP request to Telegram API"""
        url = f"{self.base_url}/{endpoint}"
        
        async with aiohttp.ClientSession() as session:
            if files:
                form_data = aiohttp.FormData()
                
                for key, value in data.items():
                    form_data.add_field(key, str(value))
                
                for field_name, file_info in files.items():
                    if isinstance(file_info, tuple):
                        filename, fileobj, content_type = file_info
                        form_data.add_field(
                            field_name,
                            fileobj,
                            filename=filename,
                            content_type=content_type
                        )
                    else:
                        form_data.add_field(field_name, file_info)
                
                async with session.post(url, data=form_data) as response:
                    return await response.json()
            else:
                async with session.post(url, json=data) as response:
                    return await response.json()
    
    async def send_message(
        self,
        chat_id: Union[int, str],
        text: str,
        parse_mode: Optional[str] = None,
        disable_web_page_preview: Optional[bool] = None,
        disable_notification: Optional[bool] = None,
        reply_to_message_id: Optional[int] = None
    ) -> dict:
        """
        Send a plain text message to Telegram chat
        
        Args:
            chat_id: Telegram chat ID
            text: Message text to send
            parse_mode: Parse mode ("HTML", "Markdown", "MarkdownV2")
            disable_web_page_preview: Disable link previews
            disable_notification: Send message silently
            reply_to_message_id: Reply to specific message
        """
        url = f"{self.base_url}/sendMessage"
        
        data = {
            "chat_id": chat_id,
            "text": text
        }
        
        # Optional parameters
        if parse_mode:
            data["parse_mode"] = parse_mode
        if disable_web_page_preview is not None:
            data["disable_web_page_preview"] = disable_web_page_preview
        if disable_notification is not None:
            data["disable_notification"] = disable_notification
        if reply_to_message_id:
            data["reply_to_message_id"] = reply_to_message_id
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=data) as response:
                return await response.json()

    async def send_document(
        self,
        chat_id: Union[int, str],
        document_path: Optional[str] = None,
        document_bytes: Optional[bytes] = None,
        filename: Optional[str] = None,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None
    ) -> dict:
        """
        Send a document/file to Telegram chat
        
        Args:
            chat_id: Telegram chat ID
            document_path: Path to local file (optional if document_bytes provided)
            document_bytes: File content as bytes (optional if document_path provided)
            filename: Custom filename (optional)
            caption: File caption
            parse_mode: Parse mode for caption (HTML, Markdown, etc.)
        """
        if not document_path and not document_bytes:
            raise ValueError("Either document_path or document_bytes must be provided")
        
        if document_path and not os.path.exists(document_path):
            raise FileNotFoundError(f"File not found: {document_path}")
        
        data = {
            "chat_id": chat_id,
            "caption": caption,
            "parse_mode": parse_mode
        }
        
        files = {}
        
        if document_path:
            filename = filename or os.path.basename(document_path)
            content_type, _ = mimetypes.guess_type(document_path)
            
            with open(document_path, 'rb') as f:
                file_content = f.read()
            
            files["document"] = (filename, file_content, content_type)
        else:
            filename = filename or "file.bin"
            content_type = "application/octet-stream"
            files["document"] = (filename, document_bytes, content_type)
        
        return await self._make_request("POST", "sendDocument", data=data, files=files)
    
    async def send_photo(
        self,
        chat_id: Union[int, str],
        photo_path: Optional[str] = None,
        photo_bytes: Optional[bytes] = None,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None
    ) -> dict:
        """Send a photo to Telegram chat"""
        if not photo_path and not photo_bytes:
            raise ValueError("Either photo_path or photo_bytes must be provided")
        
        if photo_path and not os.path.exists(photo_path):
            raise FileNotFoundError(f"File not found: {photo_path}")
        
        data = {
            "chat_id": chat_id,
            "caption": caption,
            "parse_mode": parse_mode
        }
        
        files = {}
        
        if photo_path:
            filename = os.path.basename(photo_path)
            with open(photo_path, 'rb') as f:
                file_content = f.read()
            files["photo"] = (filename, file_content, "image/jpeg")
        else:
            files["photo"] = ("photo.jpg", photo_bytes, "image/jpeg")
        
        return await self._make_request("POST", "sendPhoto", data=data, files=files)
    
    async def send_video(
        self,
        chat_id: Union[int, str],
        video_path: Optional[str] = None,
        video_bytes: Optional[bytes] = None,
        caption: Optional[str] = None,
        parse_mode: Optional[str] = None,
        duration: Optional[int] = None,
        width: Optional[int] = None,
        height: Optional[int] = None
    ) -> dict:
        """Send a video to Telegram chat"""
        if not video_path and not video_bytes:
            raise ValueError("Either video_path or video_bytes must be provided")
        
        if video_path and not os.path.exists(video_path):
            raise FileNotFoundError(f"File not found: {video_path}")
        
        data = {
            "chat_id": chat_id,
            "caption": caption,
            "parse_mode": parse_mode,
            "duration": duration,
            "width": width,
            "height": height
        }
        
        files = {}
        
        if video_path:
            filename = os.path.basename(video_path)
            content_type, _ = mimetypes.guess_type(video_path)
            with open(video_path, 'rb') as f:
                file_content = f.read()
            files["video"] = (filename, file_content, content_type or "video/mp4")
        else:
            files["video"] = ("video.mp4", video_bytes, "video/mp4")
        
        return await self._make_request("POST", "sendVideo", data=data, files=files)

async def main():
    bot_token = "YOUR_BOT_TOKEN_HERE"
    telegram = AsyncTelegramFileSender(bot_token)
    
    result1 = await telegram.send_document(
        chat_id="YOUR_CHAT_ID",
        document_path="example.pdf",
        caption="Here's your document!",
        parse_mode="HTML"
    )
    print("Document sent:", result1)
    
    with open("photo.jpg", "rb") as f:
        photo_bytes = f.read()
    
    result2 = await telegram.send_photo(
        chat_id="YOUR_CHAT_ID",
        photo_bytes=photo_bytes,
        caption="Beautiful photo!",
        parse_mode="Markdown"
    )
    print("Photo sent:", result2)
    
    tasks = [
        telegram.send_document(chat_id="YOUR_CHAT_ID", document_path="file1.txt"),
        telegram.send_document(chat_id="YOUR_CHAT_ID", document_path="file2.txt"),
        telegram.send_photo(chat_id="YOUR_CHAT_ID", photo_path="image.jpg")
    ]
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    for i, result in enumerate(results):
        print(f"File {i+1} result:", result)

if __name__ == "__main__":
    # Run the examples
    asyncio.run(main())