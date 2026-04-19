-- RoboSite DB Initialisation
-- This runs automatically via docker-compose, so tables are pre-created
-- alongside the SQLAlchemy auto-create_all on startup.

-- Seed robots
INSERT INTO robots (id, name, model, status, pos_x, pos_y, battery_pct, speed_ms, heading_deg)
VALUES
  ('robot-001', 'OriginBot Alpha',   'Origin MK-1', 'IDLE',    10.0, 15.0, 95.0, 0.0, 0.0),
  ('robot-002', 'OriginBot Bravo',   'Origin MK-1', 'IDLE',    25.0, 30.0, 88.0, 0.0, 90.0),
  ('robot-003', 'OriginBot Charlie', 'Origin MK-2', 'IDLE',    40.0, 20.0, 72.0, 0.0, 180.0),
  ('robot-004', 'OriginBot Delta',   'Origin MK-2', 'OFFLINE', 55.0, 45.0, 12.0, 0.0, 270.0),
  ('robot-005', 'OriginBot Echo',    'Origin MK-1', 'CHARGING',80.0, 10.0, 45.0, 0.0, 0.0)
ON CONFLICT (id) DO NOTHING;

-- Seed tasks
INSERT INTO tasks (robot_id, task_type, status, target_x, target_y, description, progress_pct)
VALUES
  ('robot-001', 'SURVEY',   'IN_PROGRESS', 50.0, 60.0, 'Zone A site survey', 42.0),
  ('robot-002', 'DRILL',    'COMPLETED',   30.0, 35.0, 'Column footing - Grid B4', 100.0),
  ('robot-003', 'NAVIGATE', 'PENDING',     60.0, 25.0, 'Move to Zone C', 0.0),
  ('robot-005', 'CHARGE',   'IN_PROGRESS', 80.0, 10.0, 'Return to charging dock', 55.0)
ON CONFLICT DO NOTHING;
