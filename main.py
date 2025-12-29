import asyncio

from front import start as start_front
from back import start as start_back

async def main():
    tasks = []
    tasks.append(asyncio.create_task(start_front()))
    tasks.append(asyncio.create_task(start_back()))

    if tasks:
        await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())