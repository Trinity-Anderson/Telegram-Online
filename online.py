import asyncio
import json
import os
from datetime import datetime
from telethon import TelegramClient, errors
from telethon.tl.functions.account import UpdateStatusRequest

CONFIG_FILE = 'telegram_online_config.json'

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return None

def save_config(api_id, api_hash, phone):
    config = {
        'api_id': api_id,
        'api_hash': api_hash,
        'phone': phone
    }
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=4)

async def main():
    print('===== TELEGRAM AUTO ONLINE =====')
    
    # Загружаем сохранённую конфигурацию, если она есть
    config = load_config()
    if config:
        print('Loaded saved configuration.')
        api_id = config['api_id']
        api_hash = config['api_hash']
        phone = config['phone']
    else:
        # При первом запуске запрашиваем данные и сохраняем
        api_id = input('Enter your API ID: ')
        api_hash = input('Enter your API hash: ')
        phone = input('Enter your phone number (with country code): ')
        save_config(api_id, api_hash, phone)
        print('Configuration saved.')

    # Создаём клиент Telethon (сессия сохранится в файл 'session_name.session')
    client = TelegramClient('session_name', int(api_id), api_hash)

    # Авторизация (при повторном запуске код не запрашивается, если сессия действительна)
    await client.start(phone=phone)
    print('Authorization successful!')

    try:
        while True:
            # Отправляем запрос на установку статуса "онлайн"
            await client(UpdateStatusRequest(offline=False))
            print(f'[{datetime.now().time().strftime("%H:%M:%S")}] You are online!')
            await asyncio.sleep(45)  # Интервал обновления
    except KeyboardInterrupt:
        print('\nExiting..')
    finally:
        await client.disconnect()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except errors.FloodWaitError as e:
        print(f'Flood wait: need to wait {e.seconds} seconds')
    except Exception as e:
        print(f'Error: {e}')