from telethon import TelegramClient
import asyncio
import json

# Your credentials
api_id = '26189846'  # Your actual api_id
api_hash = '2cf85c7aebcce34e5911fce73fb581a9'  # Your actual api_hash

client = TelegramClient('session', api_id, api_hash)

async def get_all_groups():
    await client.start()
    
    groups_data = []
    
    print("=== Scanning all your groups/channels ===\n")
    
    async for dialog in client.iter_dialogs():
        if dialog.is_group or dialog.is_channel:
            group_info = {
                'name': dialog.name,
                'id': dialog.id,
                'type': 'Channel' if dialog.is_channel else 'Group',
                'username': getattr(dialog.entity, 'username', None),
                'participants_count': getattr(dialog.entity, 'participants_count', 'Unknown')
            }
            
            groups_data.append(group_info)
            
            print(f"Name: '{dialog.name}'")
            print(f"ID: {dialog.id}")
            print(f"Type: {'Channel' if dialog.is_channel else 'Group'}")
            if hasattr(dialog.entity, 'username') and dialog.entity.username:
                print(f"Username: @{dialog.entity.username}")
            print("---")
    
    # Save to JSON file
    with open('groups_list.json', 'w') as f:
        json.dump(groups_data, f, indent=2)
    
    print(f"\nFound {len(groups_data)} groups/channels")
    print("Data saved to groups_list.json")
    
    await client.disconnect()

if __name__ == '__main__':
    asyncio.run(get_all_groups())