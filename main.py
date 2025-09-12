from telethon import TelegramClient
import asyncio
import os
import json
import base64
import requests

# Your credentials
api_id = '26189846'  # Your actual api_id
api_hash = '2cf85c7aebcce34e5911fce73fb581a9'  # Your actual api_hash

# Two separate n8n webhooks
TEXT_WEBHOOK_URL = "https://n8n.srv839955.hstgr.cloud/webhook/4fafae27-c2c5-476c-abb4-3901e41e7ec9"
IMAGE_WEBHOOK_URL = "https://n8n.srv839955.hstgr.cloud/webhook/8df134d1-7501-48b7-8a4a-cc874a319722"

client = TelegramClient('session', api_id, api_hash)

def send_text_to_n8n(data):
    """Send text message data to text webhook"""
    try:
        response = requests.post(TEXT_WEBHOOK_URL, json=data, timeout=30)
        print(f"📤 Text sent to n8n: {response.status_code}")
        return True
    except Exception as e:
        print(f"❌ Text webhook failed: {e}")
        return False

def send_image_to_n8n(data):
    """Send image data to image webhook"""
    try:
        response = requests.post(IMAGE_WEBHOOK_URL, json=data, timeout=30)
        print(f"🖼️ Image sent to n8n: {response.status_code}")
        return True
    except Exception as e:
        print(f"❌ Image webhook failed: {e}")
        return False

async def scrape_dual_webhooks():
    await client.start()
    
    try:
        entity = await client.get_entity(-1002849979027)
        messages = await client.get_messages(entity, limit=15)
        
        for msg in messages:
            # Always send text data (even if no text, for correlation)
            text_data = {
                'message_id': msg.id,
                'date': str(msg.date),
                'text': msg.message or '',
                'sender_id': msg.sender_id,
                'has_media': bool(msg.media)
            }
            
            print(f"\n📧 Message {msg.id}: {msg.message[:50] if msg.message else '[No text]'}...")
            send_text_to_n8n(text_data)
            
            # Send image separately if exists
            if msg.photo or (msg.document and msg.document.mime_type and msg.document.mime_type.startswith('image/')):
                print(f"📷 Processing image...")
                
                image_bytes = await client.download_media(msg.photo or msg.document, bytes)
                
                image_data = {
                    'message_id': msg.id,  # Same ID for correlation!
                    'date': str(msg.date),
                    'image_base64': base64.b64encode(image_bytes).decode('utf-8'),
                    'filename': msg.file.name if msg.file else f'image_{msg.id}.jpg',
                    'size_bytes': len(image_bytes)
                }
                
                send_image_to_n8n(image_data)
                await asyncio.sleep(30)  # Delay after image
            
            await asyncio.sleep(5)  # Small delay between messages
        
    except Exception as e:
        print(f"Error: {e}")
    
    await client.disconnect()

asyncio.run(scrape_dual_webhooks())