"""Render a lyric-timed picture song from local assets, entirely offline."""
import argparse
from array import array
import sys
import io
import wave
import math
import json
import re
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 720, 1280


def norm(line):
    return re.findall(r"[a-z0-9]+", line.lower().replace('’', "'"))


def timeline(cards, choice, duration):
    lookup = {tuple(norm(card['line'])): i for i, card in enumerate(cards)}
    if len(lookup) != len(cards):
        raise ValueError('歌词行有重复，无法唯一定位画面。')
    seen = []
    cues = []
    end = 0
    for section in choice['lyrics_sections']:
        for line in section.get('lines', []):
            words = tuple(norm(line['text']))
            if not words:
                continue
            if words not in lookup:
                raise ValueError('回传歌词与定稿不同：' + line['text'])
            i = lookup[words]
            start, stop = line['start']/1000, line['end']/1000
            if not end <= start < stop <= duration + 0.15:
                raise ValueError('歌词时间与音轨时长不符。')
            if i not in seen:
                seen.append(i)
            cues.append((start, min(stop, duration), i))
            end = stop
    if seen != list(range(len(cards))):
        raise ValueError('回传歌词缺行或首唱顺序与定稿不同。')
    return cues


def beat_starts(audio, count, duration):
    # Positive energy changes locate musical attacks; choose one per transition.
    samples = array('h')
    decoded = subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-i', str(audio), '-map', '0:a:0',
        '-ar', '2000', '-ac', '1', '-c:a', 'pcm_s16le', '-f', 'wav', '-'
    ], timeout=180)
    with wave.open(io.BytesIO(decoded)) as track:
        samples.frombytes(track.readframes(len(decoded)//2))
    if sys.byteorder != 'little':
        samples.byteswap()
    levels = [sum(abs(x) for x in samples[i:i+40])/40 for i in range(0, len(samples), 40)]
    peaks = []
    for i in range(4, len(levels)-1):
        rise = levels[i] - sum(levels[i-4:i])/4
        if rise > max(12, levels[i]*0.25) and levels[i] >= levels[i-1]:
            peaks.append((i*0.02, rise))
    spacing = duration/count
    starts = [0.0]
    for i in range(1, count):
        target = i * spacing
        options = [(rise/(1+abs(t-target)/spacing), t) for t, rise in peaks
                   if abs(t-target) < spacing*0.48]
        if not options:
            raise ValueError('此段缺少可辨认重音，请按实际听核提供切点。')
        starts.append(max(options)[1])
    return list(zip(starts, range(count)))


def upload_cues(job, audio, count, duration, beats):
    if count == 1:
        return [(0, 0)]
    if beats:
        return beat_starts(audio, count, duration)
    path = job/'cues.json'
    if not path.is_file():
        raise ValueError('多幅歌词画面需要此录音的 cues.json；纯音乐用 --beats。')
    cuts = []
    for row in json.loads(path.read_text(encoding='utf8')):
        start, card = row['start_ms']/1000, row['card']
        if (type(card) is not int or not 1 <= card <= count or not 0 <= start < duration
                or (cuts and start <= cuts[-1][0])):
            raise ValueError('时码须递增且位于音轨内，卡片编号须有效。')
        cuts.append((start, card-1))
    if {i for _, i in cuts} != set(range(count)):
        raise ValueError('有画面没有对应时码。')
    return cuts


def face(size):
    for f in ['Arial Bold.ttf', 'arialbd.ttf', 'DejaVuSans-Bold.ttf']:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def centered(draw, y, string, size, color):
    font = face(size)
    while draw.textlength(string, font=font) > W-80 and size > 18:
        size -= 2
        font = face(size)
    if draw.textlength(string, font=font) > W-80:
        raise ValueError('字幕太长，请检查换行。')
    draw.text((W/2, y), string, anchor='mm', font=font, fill=color)


def chinese_face(path):
    candidates = [path] if path else [
        'PingFang.ttc', 'Hiragino Sans GB.ttc', 'msyh.ttc', 'simhei.ttf',
        'NotoSansCJK-Regular.ttc', 'SourceHanSansSC-Regular.otf',
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(str(candidate), 34)
        except OSError:
            continue
    raise ValueError('未找到中文字体，请用 --cjk-font 指定一个支持中文的字体。')


def poster(cards, tile, index, zh_font):
    canvas = Image.new('RGB', (W,H), '#fff6e5')
    draw = ImageDraw.Draw(canvas)
    tile = ImageOps.contain(tile, (640, 640))
    canvas.paste(tile, ((W-tile.width)//2, 135+(640-tile.height)//2))
    centered(draw, 880, cards[index]['word'], 88, '#193853')
    line = cards[index]['line']
    lines = ['']
    for word in line.split():
        trial = (lines[-1] + ' ' + word).strip()
        if lines[-1] and draw.textlength(trial, font=face(40)) > W-96:
            lines.append(word)
        else:
            lines[-1] = trial
    if len(lines) > 4:
        raise ValueError('请缩短歌词。')
    chinese = (cards[index].get('zh') or '').strip()
    en_y = 954 if chinese else 1000
    for j, string in enumerate(lines):
        centered(draw, en_y+j*50, string, 40, '#36556a')
    if chinese:
        zh_lines = ['']
        for char in chinese:
            if zh_lines[-1] and draw.textlength(zh_lines[-1]+char, font=zh_font) > W-96:
                zh_lines.append('')
            zh_lines[-1] += char
        top = en_y + len(lines)*50 + 12
        if top + (len(zh_lines)-1)*44 + 24 > H-20:
            raise ValueError('双语字幕超出画面，请缩短译文或拆句。')
        for j, string in enumerate(zh_lines):
            draw.text((W/2, top+j*44), string, anchor='mm', font=zh_font, fill='#294958')
    return canvas


def main():
    p = argparse.ArgumentParser()
    p.add_argument('job', type=Path)
    p.add_argument('--audio', type=Path, help='用户上传的音乐文件')
    p.add_argument('--beats', action='store_true', help='按音乐重音切图')
    p.add_argument('--bilingual', action='store_true', help='要求所有画面包含英中双语字幕')
    p.add_argument('--cjk-font', type=Path, help='支持中文的字体文件')
    args = p.parse_args()
    job = args.job.resolve()
    if job.is_relative_to(Path(__file__).resolve().parents[1]):
        p.error('请在技能安装目录以外选择本次作品目录。')
    cards = json.loads((job/'cards.json').read_text(encoding='utf8'))
    if not cards:
        p.error('请至少提供一个词。')
    translations = [(card.get('zh') or '').strip() for card in cards]
    if args.bilingual and not all(translations):
        p.error('请先为每行英文补齐中文译文 zh。')
    zh_font = chinese_face(args.cjk_font) if any(translations) else None
    audio = args.audio.resolve() if args.audio else job/'song.mp3'
    if not audio.is_file():
        p.error('请通过 --audio 指定实际音乐文件。')
    meta = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type:format=duration','-of','json',str(audio)], timeout=20))
    if not any(s['codec_type']=='audio' for s in meta['streams']):
        p.error('缺少音轨。')
    duration = float(meta['format']['duration'])
    output = job/'word-song.mp4'
    if output.exists():
        p.error('此目录已有成片，请另存或使用新目录。')
    if (job/'storyboard.json').is_file():
        from comic import render_comic
        render_comic(job, audio, duration, zh_font, output, args.bilingual)
        print(output)
        return
    if not args.audio and not args.beats and (job/'response.json').exists() and not (job/'cues.json').exists():
        choice = json.loads((job/'response.json').read_text(encoding='utf8'))['choices'][0]
        cues = [(start, i) for start, _, i in timeline(cards, choice, duration)]
    else:
        cues = upload_cues(job, audio, len(cards), duration, args.beats)
    scenes = job/'scenes'
    sheet = None
    if not scenes.is_dir():  # Read artwork from older jobs.
        with Image.open(job/'sheet.png') as img:
            sheet = img.convert('RGB')
        columns = min(3, len(cards))
        rows = (len(cards)+columns-1)//columns
    with tempfile.TemporaryDirectory(dir=job) as temp:
        temp = Path(temp)
        entries = []
        for pos, (start, i) in enumerate(cues):
            stop = cues[pos+1][0] if pos+1 < len(cues) else duration
            first_frame = round(start * 25) if pos else 0
            stop_frame = round(stop * 25) if pos+1 < len(cues) else math.ceil(duration * 25)
            frames = stop_frame - first_frame
            if frames < 1:
                raise ValueError('歌词时间太接近，无法逐句显示。')
            name = f'card{i}.png'
            if not (temp/name).exists():
                if sheet is None:
                    with Image.open(scenes/f'{i+1:03}.png') as img:
                        tile = img.convert('RGB')
                else:
                    col, row = i % columns, i // columns
                    w, h = sheet.width / columns, sheet.height / rows
                    tile = sheet.crop(tuple(round(v) for v in (col*w, row*h, (col+1)*w, (row+1)*h)))
                poster(cards, tile, i, zh_font).save(temp/name)
            segment = f'segment{pos}.mp4'
            subprocess.run(['ffmpeg','-nostdin','-v','error','-loop','1','-framerate','25','-i',name,
                            '-frames:v',str(frames),'-c:v','libx264','-tune','stillimage','-pix_fmt','yuv420p',
                            segment], cwd=temp,check=True,timeout=300)
            entries.append(f"file '{segment}'")
        (temp/'frames.txt').write_text('\n'.join(entries),encoding='utf8')
        subprocess.run(['ffmpeg','-nostdin','-v','error','-f','concat','-safe','1','-i','frames.txt','-i',str(audio),
                        '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-movflags','+faststart',
                        'video.mp4'], cwd=temp,check=True,timeout=300)
        (temp/'video.mp4').rename(output)
    print(output)


if __name__ == '__main__':
    main()
