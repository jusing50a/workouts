"""Publish the synchronized workout records without altering their values."""
import json
import os
from pathlib import Path

from pages import file, unseal

ACTIVITY_FIELDS = {
    'run_id', 'type', 'name', 'start_date_local', 'start_date', 'distance',
    'moving_time', 'average_speed', 'elevation_gain', 'location_country',
    'summary_polyline', 'average_heartrate', 'source', 'streak',
}


if __name__ == '__main__':
    raw = unseal(os.environ.pop('DASHBOARD_KEY').encode(), file.read_bytes())
    records = json.loads(raw)
    if not records or any(set(row) - ACTIVITY_FIELDS for row in records):
        raise ValueError('Unexpected activity schema')
    Path('dist/activities.json').write_bytes(raw)
