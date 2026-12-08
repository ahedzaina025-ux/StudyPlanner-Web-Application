"""Run: python app.py    then visit http://127.0.0.1:8000"""
from pathlib import Path
import argparse
from planner.repository import SQLiteRepository
from planner.service import PlannerService
from planner.server import create_server

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description='Study Planner, without external frameworks')
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--db', default=str(ROOT / 'study_planner.db'))
    args = parser.parse_args()
    service = PlannerService(SQLiteRepository(args.db))
    server = create_server(service, ROOT / 'static', port=args.port)
    print(f'Study Planner running at http://127.0.0.1:{server.server_port}', flush=True)
    print('Press Ctrl+C to stop.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
