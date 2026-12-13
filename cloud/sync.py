"""Personal Garmin international account. Run login interactively on the sync host."""
import argparse
import fcntl
import getpass
import json
import logging
import os
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import polyline
from defusedxml import ElementTree
from garminconnect import Garmin, GarminConnectTooManyRequestsError, GarminConnectAuthenticationError

ROOT = Path(__file__).resolve().parent
HOME = Path(os.getenv("WORKOUT_HOME", Path.home() / ".workouts-garmin")).resolve()
DATA = HOME / "activities.json"
PAUSE = HOME / "resume_at"
SEED = ROOT / "history.json"
if not SEED.exists():
    SEED = ROOT.parent / "src/static/activities.local.json"
stage = "初始化"


def atomic(path, rows):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as out:
        json.dump(rows, out, ensure_ascii=False, allow_nan=False)
        out.flush()
        os.fsync(out.fileno())
    os.replace(out.name, path)


def utc(value):
    dt = datetime.fromisoformat(value)
    return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def sport(key):
    for word, kind in [('virtual_ride','VirtualRide'), ('virtual_cycling','VirtualRide'),
                       ('cycling','Ride'), ('biking','Ride'), ('running','Run'),
                       ('snowboard','Snowboard'), ('hiking','Hike'), ('swimming','Swim'),
                       ('strength_training','WeightTraining'), ('walking','Walk')]:
        if word in key:
            return kind
    return key or 'Workout'


def convert(item):
    start = utc(item['startTimeGMT'])
    seconds = round(item.get('movingDuration') or item.get('duration') or 0)
    distance = float(item.get('distance') or 0)
    kind = sport(item['activityType']['typeKey'])
    return dict(run_id=-int(item['activityId']), source='garmin', type=kind,
                name=item.get('activityName') or kind, distance=distance,
                moving_time=str(timedelta(seconds=seconds)),
                start_date=start.isoformat(' ', timespec='seconds'),
                start_date_local=datetime.fromisoformat(item['startTimeLocal']).strftime('%Y-%m-%d %H:%M:%S'),
                location_country=item.get('locationName'), summary_polyline=None,
                average_heartrate=item.get('averageHR'), elevation_gain=item.get('elevationGain'),
                average_speed=item.get('averageSpeed') or distance / max(1, seconds), streak=0)


def duplicate(row, old):
    if old['source'] == 'garmin':
        return row['run_id'] == old['run_id']
    a, b = row['type'], old['type']
    if a != b and {a,b} != {'Ride','VirtualRide'}:
        return False
    return (abs((utc(row['start_date']) - utc(old['start_date'])).total_seconds()) <= 120
            and abs(row['distance'] - old['distance']) <= max(100, old['distance'] * .05))


def route(blob):
    root = ElementTree.fromstring(blob)
    points = [(float(p.attrib['lat']), float(p.attrib['lon'])) for p in root.findall('./{*}trk/{*}trkseg/{*}trkpt')]
    return polyline.encode(points[::max(1,len(points)//2500)]) if points else None


def sync(client, rows, output, delay=time.sleep):
    global stage
    cutoff = max(utc(r['start_date']) for r in rows) - timedelta(days=7)
    pending = {}
    for offset in range(0, 5000, 50):
        stage = '活动列表'
        batch = client.get_activities(offset, 50)
        if not isinstance(batch, list):
            raise ValueError('unexpected list')
        for item in batch:
            row = convert(item)
            if utc(row['start_date']) >= cutoff and not any(duplicate(row,r) for r in rows):
                pending[row['run_id']] = (row, item)
        if len(batch) < 50 or utc(batch[-1]['startTimeGMT']) < cutoff:
            break
        delay(2)
    else:
        raise ValueError('pagination')
    print(f'待补活动 {len(pending)} 条', flush=True)
    # Save oldest first. On interruption the watermark never passes an unfinished activity.
    for row, item in sorted(pending.values(), key=lambda pair: pair[0]['start_date']):
        if item.get('startLatitude') is not None and item.get('startLongitude') is not None:
            stage = '活动轨迹'
            delay(3)
            blob = client.download_activity(str(item['activityId']), Garmin.ActivityDownloadFormat.GPX)
            row['summary_polyline'] = route(blob)
        stage = '写入数据'
        rows.append(row)
        rows.sort(key=lambda r: utc(r['start_date']))
        atomic(output, rows)
    print(f'同步完成，共 {len(rows)} 条活动')


def run(mode):
    global stage
    if not DATA.exists():
        initial = json.loads(SEED.read_text())
        if not initial or not all(r.get('source') == 'strava' for r in initial):
            raise ValueError('invalid history')
        atomic(DATA, initial)
    rows = json.loads(DATA.read_text())
    print(f'已载入 {len(rows)} 条，最近活动 {rows[-1]["start_date_local"]}', flush=True)
    if mode == 'status':
        return
    if PAUSE.exists() and time.time() < float(PAUSE.read_text()):
        print('Garmin 限流冷却中，恢复时间', datetime.fromtimestamp(float(PAUSE.read_text())).astimezone())
        return 1
    stage = '登录'
    options = dict(is_cn=False, retry_attempts=0)
    if mode == 'actions':
        options.update(email=os.environ.pop('GARMIN_EMAIL'), password=os.environ.pop('GARMIN_PASSWORD'),
                       return_on_mfa=True)
    if mode == 'login':
        if not sys.stdin.isatty():
            raise RuntimeError('interactive terminal required')
        options.update(email=input('Garmin 国际区邮箱：').strip(), password=getpass.getpass('密码：'),
                       prompt_mfa=lambda: getpass.getpass('Garmin 验证码：').strip())
    (HOME / 'account').mkdir(mode=0o700, exist_ok=True)
    client = Garmin(**options)
    status, _ = client.login(str(HOME / 'account'))
    if status == 'needs_mfa':
        print('Garmin 要求交互验证，本次同步停止。')
        return 1
    print('登录成功', flush=True)
    sync(client, rows, DATA)


def main(mode):
    global stage
    stage = '初始化'
    os.umask(0o077)
    HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (HOME / 'sync.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print('已有同步在运行')
            return 1
        try:
            return run(mode) or 0
        except Exception as exc:
            response = getattr(exc, 'response', None)
            if isinstance(exc, GarminConnectTooManyRequestsError) or getattr(response,'status_code',0)==429:
                wait = getattr(response,'headers',{}).get('Retry-After','')
                seconds = max(43200, int(wait) if str(wait).isdigit() else 0)
                PAUSE.write_text(str(time.time()+seconds))
                print(f'{stage}遇到 429，已暂停至少 {seconds//3600} 小时。')
            elif isinstance(exc, GarminConnectAuthenticationError):
                print(f'{stage}授权失效，请在同步主机运行登录命令。')
            else:
                print(f'{stage}失败 ({type(exc).__name__})，已保留上次成功的数据。')
            return 1


if __name__ == '__main__':
    logging.disable(logging.CRITICAL)
    parser = argparse.ArgumentParser()
    parser.add_argument('mode',choices=['login','sync','status'])
    sys.exit(main(parser.parse_args().mode))
