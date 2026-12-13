"""Export an allowlisted public view. Never copy raw activity records to dist."""
import json
import math
import os
from pathlib import Path

import polyline
from pages import file, unseal

REGIONS = """北京 天津 上海 重庆 河北 山西 辽宁 吉林 黑龙江 江苏 浙江 安徽 福建 江西 山东 河南
湖北 湖南 广东 海南 四川 贵州 云南 陕西 甘肃 青海 内蒙古 广西 西藏 宁夏 新疆 香港 澳门 台湾""".split()
SPORTS = {'Run':'跑步', 'Ride':'骑行', 'Hike':'徒步', 'VirtualRide':'室内骑行',
          'Swim':'游泳', 'Snowboard':'单板滑雪', 'Walk':'步行', 'WeightTraining':'力量训练'}


def public_route(encoded):
    if not encoded:
        return None
    points = polyline.decode(encoded)
    if len(points) < 3:
        return None
    # Remove points near either endpoint even when the route loops back.
    ends = [(lat, lon, math.cos(math.radians(lat))) for lat, lon in (points[0], points[-1])]
    kept = []
    for lat, lon in points[1:-1]:
        p = (round(lat, 3), round(lon, 3))
        if any(math.hypot(p[0]-y, (p[1]-x)*scale)*111000 < 500 for y,x,scale in ends):
            continue
        if not kept or p != kept[-1]:
            kept.append(p)
    return polyline.encode(kept) if len(kept) >= 2 else None


def share(row, index):
    region = next((r for r in REGIONS if r in (row.get('location_country') or '')), None)
    kind = row['type']
    day = row['start_date_local'][:10]
    title = (region or '') + SPORTS.get(kind, '运动')
    return dict(run_id=index, type=kind, name=title, start_date_local=day+'T00:00:00',
                distance=row['distance'], moving_time=row['moving_time'],
                average_speed=row['average_speed'], elevation_gain=row['elevation_gain'],
                location_country=region, summary_polyline=public_route(row.get('summary_polyline')))


if __name__ == '__main__':
    raw = unseal(os.environ.pop('DASHBOARD_KEY').encode(), file.read_bytes())
    rows = [share(r, i) for i, r in enumerate(json.loads(raw), 1)]
    if not rows:
        raise ValueError('No activities')
    Path('dist/activities.json').write_text(json.dumps(rows, ensure_ascii=False, allow_nan=False))
