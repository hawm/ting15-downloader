import aiohttp
import asyncio
import aiofiles
import os
import json

async def download_file(sem, session, num, url, progress, progress_file):
    async with sem:
        filepath = f"./fuhan/{num}.mp3"
        local_size = 0
        if os.path.exists(filepath):
            local_size = os.path.getsize(filepath)
        progress[num]['local_size'] = local_size
        with open(progress_file, 'w') as f:
            json.dump(progress, f)
        if progress[num]['status'] == 'completed':
            print(f"{num}.mp3 already completed, skipping")
            return
        url = url_tpl.format(num=num)
        headers = {
            'sec-ch-ua-platform': '"Windows"',
            'Referer': 'https://ting15.com/',
            'sec-ch-ua': '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
            'sec-ch-ua-mobile': '?0',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36',
            'DNT': '1'
        }
        # HEAD request to get total size
        try:
            async with session.head(url, headers=headers) as head_response:
                if head_response.status != 200:
                    print(f"HEAD failed for {num}.mp3: {head_response.status}")
                    progress[num]['status'] = 'failed'
                    with open(progress_file, 'w') as f:
                        json.dump(progress, f)
                    return
                content_length = head_response.headers.get('Content-Length')
                if content_length:
                    total_size = int(content_length)
                    progress[num]['total_size'] = total_size
                    progress[num]['status'] = 'downloading'
                    with open(progress_file, 'w') as f:
                        json.dump(progress, f)
                    if local_size == total_size:
                        print(f"{num}.mp3 already complete, skipping")
                        progress[num]['status'] = 'completed'
                        with open(progress_file, 'w') as f:
                            json.dump(progress, f)
                        return
                    elif local_size > total_size:
                        # Corrupted, redownload
                        mode = 'wb'
                        headers.pop('Range', None)
                    elif local_size > 0:
                        headers['Range'] = f'bytes={local_size}-'
                        mode = 'ab'
                    else:
                        mode = 'wb'
                else:
                    # No Content-Length, if exists, skip
                    if local_size > 0:
                        print(f"{num}.mp3 partially exists but no Content-Length, skipping")
                        return
                    mode = 'wb'
        except Exception as e:
            print(f"HEAD failed for {num}.mp3: {e}")
            progress[num]['status'] = 'failed'
            with open(progress_file, 'w') as f:
                json.dump(progress, f)
            return
        try:
            async with session.get(url, headers=headers) as response:
                response.raise_for_status()
                async with aiofiles.open(filepath, mode) as f:
                    async for chunk in response.content.iter_chunked(8192):
                        await f.write(chunk)
            print(f"Downloaded {num}.mp3")
            progress[num]['status'] = 'completed'
            progress[num]['local_size'] = total_size
            with open(progress_file, 'w') as f:
                json.dump(progress, f)
        except Exception as e:
            print(f"Failed to download {num}.mp3: {e}")
            progress[num]['status'] = 'failed'
            with open(progress_file, 'w') as f:
                json.dump(progress, f)

async def main():
    ###############################################
    # modify below when download other audiobooks #
    ###############################################
    url_tpl = 'https://oss-links.guoguo.org.cn/uploads/t001/14-%E8%A6%86%E6%B1%89/{num}.mp3' # 此链接模板为有声书《覆汉 by 夜风静悄悄》
    num_tpl = '{:02d}' # 01, 02, ..., 12, ..., 78, ..., 345, ...
    num_min = 1 # start of book
    num_max = 836 # end of book
    sem = asyncio.Semaphore(50)  # number of concurrent
    # end of modify #

    os.makedirs('./downloads', exist_ok=True)
    progress_file = 'progress.json'
    if os.path.exists(progress_file):
        with open(progress_file, 'r') as f:
            progress = json.load(f)
    else:
        progress = {}
        for i in range(num_min, num_max):
            num = num_tpl.format()
            progress[num] = {'local_size': 0, 'total_size': None, 'status': 'pending'}
        with open(progress_file, 'w') as f:
            json.dump(progress, f)

    async with aiohttp.ClientSession() as session:
        tasks = [download_file(sem, session, num_tpl.format(i), url_tpl.format(num=num_tpl.format(i)), progress, progress_file) for i in range(num_min, num_max)]
        await asyncio.gather(*tasks)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Download interrupted by user. Partial files can be resumed later.")
