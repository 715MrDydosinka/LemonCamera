from asyncio import sleep, run
import asyncio
#from gpio import LED, Button
from keyboard import is_pressed
from datetime import datetime
from telegram_new import TelegramBot
import os

#led = LED(21, 1)
#button = Button(32, 0)


work_dir = "/home/hlupa/Templates/"


polling_delay = 0.05
in_file = "/dev/video0"
led_amplitude=1
destination_path="/footage"
photo_dir="/photos" 
video_dir="/videos"
logs_dir="/logs"

#ffmpreg_path="/home/radxa/dev/ffmpeg/"
ffmpreg_path=""


_TOKEN = "8301158584:AAEy05LlVHeK48ehGRrBirirayRBrfqsghI"
_CHAT_ID = "-4878372720"


tgb = TelegramBot(_TOKEN)
video_process = None

recording: bool = False

async def start():

    if not os.path.exists(f"{destination_path}{photo_dir}"):
        os.makedirs(f"{destination_path}{photo_dir}")
        os.makedirs(f"{destination_path}{video_dir}")
        os.makedirs(f"{destination_path}{logs_dir}")

    led_count  = 0
    hold_count = 0

    while True:

        await sleep(polling_delay)

#        if recording:
#            if polling_delay*led_count>=led_amplitude/2:
#                led_count = 0
#                led.set_state(not led.get_state)
#        led_count+=1
    
        #if button.is_pressed():
        if is_pressed("w"):
            hold_count += 1
            print(hold_count)
            continue

        pressed_time = hold_count*polling_delay
        #if not button.is_pressed() and hold_count > 1:
        if not is_pressed("w") and hold_count > 1:
            await action(pressed_time)
            hold_count = 0

async def action(held_time):
    print(f"Key was pressed for {held_time} secs")
    if held_time <= 1:
        await photo()
        pass
    elif held_time < 10:
        await video()
    elif held_time >= 10:
        await ip()





async def photo():
    current_time = datetime.now()
    formatted_time = current_time.strftime('%d-%Y_%H-%M-%S')
    out_file = f"{destination_path}{photo_dir}/frame-{formatted_time}.tiff"   

    print(out_file)

    #led.on()

    cmd = [
        f"{ffmpreg_path}ffmpeg",
        "-y",
        "-f", "v4l2",
        "-input_format", "yuyv422",
        "-video_size", "720x576",
        "-t", "1",
        "-i", in_file,
        "-vf", 'select=eq(n\\,24)',
        out_file
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdin=asyncio.subprocess.PIPE,
        #stderr=asyncio.subprocess.PIPE
    )

        
    try:
        await asyncio.wait_for(proc.wait(), timeout=10.0)
        print("FFmpeg terminated gracefully.")
    except asyncio.TimeoutError:
        print("Graceful termination timed out. Forcefully killing the process.")
        proc.kill()
        await proc.wait()

    stdout, stderr = await proc.communicate()
    if stderr:
        print(f"FFmpeg stderr: {stderr.decode()}")
    
    #led.()

    try:
        pass
        #await tgb.send_file(out_file, _CHAT_ID)
    except Exception as e: 
        print(e)

async def video():
    global video_process
    global recording

    if not recording:
        current_time = datetime.now()
        formatted_time = current_time.strftime('%d-%Y_%H-%M-%S')
        out_file = f"{destination_path}{video_dir}/video-{formatted_time}.mkv"
        cmd = [
            f"{ffmpreg_path}ffmpeg", '-y', '-f', 'v4l2', '-i', '/dev/video0',
            f"{out_file}"
        ]

        print(f"Start recording: {cmd}")

        try:
            video_process = await asyncio.create_subprocess_exec(
                *cmd,
                stdin=asyncio.subprocess.PIPE,  # Keep stdin if you plan to send 'q' later, but we'll use signals.
                # stdout=asyncio.subprocess.DEVNULL,  # Consider redirecting to avoid blocking
                # stderr=asyncio.subprocess.PIPE
            )
        except Exception as e:
            print(f"Failed to start FFmpeg: {e}")
            return

        if video_process.returncode is not None:
            print(f"FFmpeg failed to start. Return code: {video_process.returncode}")
            return

        recording = True
        print("Recording started successfully.")

    else:
        print("Stopping recording...")
        
        video_process.terminate()
        
        try:
            await asyncio.wait_for(video_process.wait(), timeout=10.0)
            print("FFmpeg terminated gracefully.")
        except asyncio.TimeoutError:
            print("Graceful termination timed out. Forcefully killing the process.")
            video_process.kill()
            await video_process.wait()

        stdout, stderr = await video_process.communicate()
        if stderr:
            print(f"FFmpeg stderr: {stderr.decode()}")

        recording = False
        video_process = None
        print("Recording stopped and resources released.")

async def get_free_space_gb(mount_point='/'):
    """
    Get free space in GB as a float
    """
    process = await asyncio.create_subprocess_exec(
        'df', '-BG', mount_point,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    
    stdout, stderr = await process.communicate()
    
    if process.returncode == 0:
        lines = stdout.decode().strip().split('\n')
        if len(lines) > 1:
            data = lines[1].split()
            if len(data) >= 4:
                available_gb = float(data[3].replace('G', ''))
                return available_gb
    
    return None

async def ip():

    proc = await asyncio.create_subprocess_exec(
        'ip', '-4', '-o', 'addr', 'show',
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    
    stdout, stderr = await proc.communicate()
    
    if proc.returncode != 0:
        print(f"Command failed: {stderr.decode()}")
        return

    output = stdout.decode()

    ifaces = "Camera IP's:"

    for line in output.strip().split('\n'):
        if line:
            parts = line.split()
            interface = parts[1]
            ip_with_mask = parts[3]
            
            if interface != 'lo':
                ip = ip_with_mask.split('/')[0]
                ifaces+=f"\n   {ip}"
    
    root_space = get_free_space_gb("/")
    try:
        print(ifaces)
        await tgb.send_text(_CHAT_ID, f"Camera IP: {ip}\nDisk space: {root_space}")
    except Exception as e: 
        print(e)

if __name__ == "__main__":
    run(start())
