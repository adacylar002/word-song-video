"""Compose a vertical motion comic from timed camera shots, captions and prop layers."""
import bisect
import io
import json
import math
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 720, 1280, 25
INK = '#191525'


def timetable(items, end, label):
    times = [float(item['at']) for item in items]
    if not times or times[0] != 0 or any(b <= a for a, b in zip(times, times[1:])) or times[-1] >= end:
        raise ValueError(f'{label} 的时码须从零开始、递增且在音轨内')
    return times


def mix(a, b, t):
    return [x + (y - x) * t for x, y in zip(a, b)]


@lru_cache(maxsize=1)
def raw_pipe_ok():
    """精简版 ffmpeg（如 Remotion 自带）没有 rawvideo 解复用器，退回 PNG 管道。"""
    try:
        probes = subprocess.run(['ffmpeg', '-hide_banner', '-demuxers'],
                                capture_output=True, text=True, timeout=20)
        return 'rawvideo' in probes.stdout
    except (OSError, subprocess.SubprocessError):
        return False


def ease(t):
    return t * t * (3 - 2 * t)


def camera(src, pose):
    x, y, zoom = pose
    if zoom < 1 or not (0 <= x <= 1 and 0 <= y <= 1):
        raise ValueError('镜头焦点须为 0–1，倍率须至少为 1')
    # Captions cover the foot of this tall panel. Frame the face in its visible area.
    height = 990
    scale = min(src.width / W, src.height / height) / zoom
    cw, ch = W * scale, height * scale
    left = max(0, min(src.width - cw, x * src.width - cw / 2))
    top = max(0, min(src.height - ch, y * src.height - ch / 2))
    return src.resize((W, height), Image.Resampling.BICUBIC,
                      box=(left, top, min(src.width, left+cw), min(src.height, top+ch)))


@lru_cache(maxsize=64)
def headline_font(size):
    for name in ('Impact.ttf', 'Arial Black.ttf', 'DejaVuSans-Bold.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def lettering(english, chinese, accent, zh_font):
    block = Image.new('RGBA', (W, H-904))
    pen = ImageDraw.Draw(block)
    pen.polygon([(0,54),(W,0),(W,376),(0,376)],fill=INK)
    pen.polygon([(0,54),(W,0),(W,10),(0,64)],fill=accent)
    fsize = 100
    lines = []
    # Explicit line breaks set the performance rhythm. Fit each line inside phone-safe margins.
    for line in english.splitlines():
        while fsize > 28 and headline_font(fsize).getlength(line) > W-96:
            fsize -= 1
        lines.append(line)
    if len(lines)>2 or any(headline_font(fsize).getlength(line)>W-96 for line in lines):
        raise ValueError('英文字幕过长，请按唱词分拍')
    y = 106 if len(lines)==1 else 81
    for line in lines:
        pen.text((40,y),line,font=headline_font(fsize),fill=accent,anchor='lt')
        y += fsize + 1
    if chinese:
        font=zh_font.font_variant(size=36)
        if font.getlength(chinese)>W-96:
            raise ValueError('中文字幕过长，请分拍')
        pen.text((42, max(216,y+11)),chinese,font=font,fill='#fff5dc',anchor='lt',stroke_width=1)
    return block


def render_comic(job, audio, duration, zh_font, output, bilingual=False):
    spec=json.loads((job/'storyboard.json').read_text(encoding='utf8'))
    shots, captions = spec['shots'],spec['captions']
    starts=timetable(shots,duration,'镜头')
    words=timetable(captions,duration,'字幕')
    if bilingual and any(not c.get('zh','').strip() or not c['en'].strip() for c in captions):
        raise ValueError('漫画分镜的每段字幕需要英中双语')
    if zh_font is None:
        zh_font=headline_font(36)
    @lru_cache(maxsize=32)
    def asset(name,mode):
        path=(job/name).resolve()
        if not path.is_relative_to(job):
            raise ValueError('分镜素材必须在作品目录内')
        with Image.open(path) as source:
            return source.convert(mode)
    blocks=[lettering(c['en'],c.get('zh',''),c['color'],zh_font) for c in captions]
    layers=spec.get('layers',[])
    for layer in layers:
        keys=layer['keys']
        if len(keys)<2 or any(len(k)!=7 or k[3]<=0 or k[5]<=0 or not 0<=k[6]<=1 for k in keys):
            raise ValueError('道具关键帧格式错误')
        if any(b[0]<=a[0] for a,b in zip(keys,keys[1:])):
            raise ValueError('道具关键帧时码必须递增')
    with tempfile.TemporaryDirectory(dir=job) as tmp:
        dest=Path(tmp)/'comic.mp4'
        raw=raw_pipe_ok()
        feed=(['-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS)] if raw
              else ['-f','image2pipe','-c:v','png','-framerate',str(FPS)])
        cmd=['ffmpeg','-nostdin','-v','error',*feed,'-i','pipe:0','-i',str(audio),
             '-map','0:v','-map','1:a:0','-c:v','libx264','-preset','veryfast',
             '-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',
             '-movflags','+faststart',str(dest)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
            try:
                for frame in range(math.ceil(duration*FPS)):
                    t=frame/FPS
                    i=bisect.bisect_right(starts,t)-1
                    shot=shots[i]
                    stop=starts[i+1] if i+1<len(starts) else duration
                    progress=ease((t-starts[i])/(stop-starts[i]))
                    pose=mix(shot['from'],shot['to'],progress)
                    img=Image.new('RGB',(W,H),INK)
                    panel=camera(asset(shot['image'],'RGB'),pose)
                    shade=shot.get('dim',[0,0])
                    dark=shade[0]+(shade[1]-shade[0])*progress
                    if dark:
                        panel=Image.blend(panel,Image.new('RGB',panel.size,'#10132e'),dark)
                    img.paste(panel,(0,0))
                    if 'wide_panel' in shot:
                        wide=asset(shot['wide_panel'],'RGB')
                        ph=round(W*wide.height/wide.width)
                        if ph>H//2:
                            raise ValueError('横分格素材需为宽幅')
                        img.paste(wide.resize((W,ph),Image.Resampling.LANCZOS),(0,0))
                        ImageDraw.Draw(img).rectangle((0,ph,W,ph+9),fill=INK)
                    for layer in layers:
                        keys=layer['keys']
                        if not keys[0][0]<=t<keys[-1][0]:
                            continue
                        k=next(j for j in range(1,len(keys)) if t<keys[j][0])
                        a,b=keys[k-1:k+1]
                        x,y,width,angle,squash,opacity=mix(a[1:],b[1:],ease((t-a[0])/(b[0]-a[0])))
                        art=asset(layer['image'],'RGBA')
                        sprite=art.resize((max(1,round(width*squash)),max(1,round(width*art.height/art.width))),Image.Resampling.LANCZOS)
                        if angle:
                            sprite=sprite.rotate(angle,Image.Resampling.BICUBIC,expand=True)
                        if opacity<1:
                            sprite.putalpha(sprite.getchannel('A').point(lambda v:round(v*opacity)))
                        img.paste(sprite,(round(x-sprite.width/2),round(y-sprite.height/2)),sprite)
                    block=blocks[bisect.bisect_right(words,t)-1]
                    img.paste(block,(0,904),block)
                    if raw:
                        enc.stdin.write(img.tobytes())
                    else:
                        buffer=io.BytesIO()
                        img.save(buffer,'PNG',compress_level=1)
                        enc.stdin.write(buffer.getvalue())
                enc.stdin.close()
                if enc.wait(timeout=45):
                    raise RuntimeError('漫画视频编码失败')
            except BaseException:
                enc.kill()
                raise
        dest.rename(output)
