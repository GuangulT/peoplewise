-- peoplewiseai_schema.sql
-- PeopleWise AI: complete schema (no seed data)
-- PostgreSQL 14+ recommended

BEGIN;

-----------------------------------------
-- Extensions (UUID + cryptographic funcs)
-----------------------------------------
CREATE EXTENSION IF NOT EXISTS pgcrypto;     -- for gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";  -- optional convenience

-------------------------
-- Utilities
-------------------------
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-------------------------
-- Enumerations
-------------------------
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'attendance_status') THEN
    CREATE TYPE attendance_status AS ENUM ('present','absent','remote','pto','sick','holiday');
  END IF;
END $$;

-------------------------
-- Core reference tables
-------------------------
CREATE TABLE IF NOT EXISTS region (
  region_id     INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  region_name   VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS country (
  country_id    INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  country_name  VARCHAR(50) NOT NULL UNIQUE,
  region_id     INT NOT NULL REFERENCES region(region_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS location (
  location_id     INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  street_address  VARCHAR(100) NOT NULL,
  city            VARCHAR(50)  NOT NULL,
  state_province  VARCHAR(50),
  postal_code     VARCHAR(20),
  country_id      INT NOT NULL REFERENCES country(country_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS department (
  department_id  INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  dept_name      VARCHAR(50) NOT NULL UNIQUE,
  parent_dept_id INT,
  location_id    INT NOT NULL,
  CONSTRAINT fk_department_parent
    FOREIGN KEY (parent_dept_id) REFERENCES department(department_id)
      ON UPDATE CASCADE ON DELETE SET NULL,
  CONSTRAINT fk_department_location
    FOREIGN KEY (location_id) REFERENCES location(location_id)
      ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS paygrade (
  pay_grade_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  grade_name   VARCHAR(20) NOT NULL UNIQUE,
  min_salary   NUMERIC(12,2) NOT NULL CHECK (min_salary >= 0),
  max_salary   NUMERIC(12,2) NOT NULL CHECK (max_salary >= min_salary)
);

CREATE TABLE IF NOT EXISTS job (
  job_id          INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  job_title       VARCHAR(50) NOT NULL,
  job_description TEXT,
  pay_grade_id    INT NOT NULL REFERENCES paygrade(pay_grade_id)
    ON UPDATE CASCADE ON DELETE RESTRICT
);

-------------------------
-- Roles & Users
-------------------------
CREATE TABLE IF NOT EXISTS role (
  role_id     INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  role_name   VARCHAR(50) NOT NULL UNIQUE,
  description TEXT
);

-------------------------
-- People
-------------------------
CREATE TABLE IF NOT EXISTS employee (
  employee_id    INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  first_name     VARCHAR(50) NOT NULL,
  last_name      VARCHAR(50) NOT NULL,
  ssn            VARCHAR(20) UNIQUE NOT NULL,
  date_of_birth  DATE,
  email          VARCHAR(100) NOT NULL UNIQUE,
  phone          VARCHAR(20),
  hire_date      DATE NOT NULL,
  job_id         INT NOT NULL REFERENCES job(job_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  department_id  INT NOT NULL REFERENCES department(department_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  manager_id     INT,
  current_salary NUMERIC(12,2),
  created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT fk_employee_manager
    FOREIGN KEY (manager_id) REFERENCES employee(employee_id)
      ON UPDATE CASCADE ON DELETE SET NULL
);
CREATE INDEX IF NOT EXISTS idx_employee_dept    ON employee(department_id);
CREATE INDEX IF NOT EXISTS idx_employee_manager ON employee(manager_id);

-- Optional legacy user store
CREATE TABLE IF NOT EXISTS useraccount (
  user_id       INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  username      VARCHAR(50) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role_id       INT NOT NULL REFERENCES role(role_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  employee_id   INT UNIQUE REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE SET NULL
);

-- FastAPI Users (auth)
CREATE TABLE IF NOT EXISTS fastapi_users (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email           VARCHAR(320) NOT NULL UNIQUE,
  hashed_password VARCHAR(1024) NOT NULL,
  is_active       BOOLEAN NOT NULL DEFAULT TRUE,
  is_superuser    BOOLEAN NOT NULL DEFAULT FALSE,
  is_verified     BOOLEAN NOT NULL DEFAULT FALSE,
  role_id         INT REFERENCES role(role_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  employee_id     INT UNIQUE REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  phone           VARCHAR(20),
  department_id   INT REFERENCES department(department_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_fastapi_users_email ON fastapi_users(email);

-------------------------
-- Compensation & Payroll
-------------------------
CREATE TABLE IF NOT EXISTS salary (
  salary_id      INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  employee_id    INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  amount         NUMERIC(12,2) NOT NULL CHECK (amount >= 0),
  effective_date DATE NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_salary_employee_date
  ON salary(employee_id, effective_date DESC);

CREATE TABLE IF NOT EXISTS compensationreview (
  review_id     INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  employee_id   INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  manager_id    INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  review_date   DATE NOT NULL,
  raise_amount  NUMERIC(12,2),
  bonus_amount  NUMERIC(12,2),
  comments      TEXT
);

CREATE TABLE IF NOT EXISTS bonus (
  bonus_id     INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  employee_id  INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  bonus_amount NUMERIC(12,2) NOT NULL CHECK (bonus_amount >= 0),
  bonus_date   DATE NOT NULL,
  bonus_type   VARCHAR(50),
  description  TEXT
);

-------------------------
-- Performance Management
-------------------------
-- Review cycles
CREATE TABLE IF NOT EXISTS review_cycle (
  cycle_id   SERIAL PRIMARY KEY,
  cycle_name TEXT NOT NULL,    -- e.g., '2025 H1'
  start_date DATE NOT NULL,
  end_date   DATE NOT NULL,
  is_locked  BOOLEAN NOT NULL DEFAULT FALSE
);

-- Objectives
CREATE TABLE IF NOT EXISTS objective (
  objective_id   INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  employee_id    INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  manager_id     INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  objective_text TEXT NOT NULL,
  due_date       DATE,
  status         TEXT DEFAULT 'open',           -- open/in_progress/done/cancelled
  weight         NUMERIC(5,2) DEFAULT 1.0,
  category       TEXT
);
CREATE INDEX IF NOT EXISTS idx_objective_emp_mgr ON objective(employee_id, manager_id);

-- Self Assessment
CREATE TABLE IF NOT EXISTS selfassessment (
  self_assessment_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  objective_id       INT NOT NULL REFERENCES objective(objective_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  cycle_id           INT REFERENCES review_cycle(cycle_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  self_rating        NUMERIC(4,1) CHECK (self_rating >= 0 AND self_rating <= 10),
  comments           TEXT,
  submission_date    DATE NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_selfassessment_cycle ON selfassessment(cycle_id);

-- Manager Review
CREATE TABLE IF NOT EXISTS managerreview (
  manager_review_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  objective_id      INT NOT NULL REFERENCES objective(objective_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  manager_id        INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  cycle_id          INT REFERENCES review_cycle(cycle_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  manager_rating    NUMERIC(4,1) CHECK (manager_rating >= 0 AND manager_rating <= 10),
  comments          TEXT,
  review_date       DATE NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_managerreview_cycle ON managerreview(cycle_id);

-- Yearly / final scores
CREATE TABLE IF NOT EXISTS performancescore (
  performance_score_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  employee_id          INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  review_year          SMALLINT NOT NULL,
  cycle_id             INT REFERENCES review_cycle(cycle_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  score                NUMERIC(4,2) NOT NULL CHECK (score >= 0 AND score <= 10),
  UNIQUE (employee_id, review_year)
);
CREATE INDEX IF NOT EXISTS idx_performancescore_emp_cycle ON performancescore(employee_id, cycle_id);

-- Historical reporting line
CREATE TABLE IF NOT EXISTS manager_assignment (
  employee_id  INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  manager_id   INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  valid_from   DATE NOT NULL,
  valid_to     DATE,
  PRIMARY KEY (employee_id, valid_from)
);

-- Rollup fact (per employee per cycle)
CREATE TABLE IF NOT EXISTS fact_performance_cycle (
  id               BIGSERIAL PRIMARY KEY,
  employee_id      INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  cycle_id         INT NOT NULL REFERENCES review_cycle(cycle_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  mgr_rating       NUMERIC(4,2),
  self_rating      NUMERIC(4,2),
  final_score      NUMERIC(4,2),
  objectives_done  INT,
  objectives_total INT,
  overdue_count    INT,
  promotions_flag  BOOLEAN DEFAULT FALSE,
  UNIQUE (employee_id, cycle_id)
);
CREATE INDEX IF NOT EXISTS idx_fact_perf_cycle ON fact_performance_cycle(cycle_id, employee_id);

-------------------------
-- Skills & Sentiment
-------------------------
CREATE TABLE IF NOT EXISTS skillgap (
  skill_gap_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  employee_id  INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  skill_name   VARCHAR(100) NOT NULL,
  gap_level    INT NOT NULL CHECK (gap_level >= 0),
  comments     TEXT
);

CREATE TABLE IF NOT EXISTS sentimentanalysis (
  sentiment_id     INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  employee_id      INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  sentiment_score  NUMERIC(5,2) NOT NULL,
  sentiment_label  VARCHAR(20),
  analysis_date    DATE NOT NULL
);

-------------------------
-- Recruiting & Hiring
-------------------------
CREATE TABLE IF NOT EXISTS job_opening (
  opening_id     SERIAL PRIMARY KEY,
  job_id         INT NOT NULL REFERENCES job(job_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  department_id  INT REFERENCES department(department_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  opened_at      DATE NOT NULL,
  closed_at      DATE,
  headcount      INT NOT NULL DEFAULT 1,
  status         TEXT NOT NULL DEFAULT 'open' -- open/paused/closed
);

CREATE TABLE IF NOT EXISTS application (
  application_id SERIAL PRIMARY KEY,
  opening_id     INT NOT NULL REFERENCES job_opening(opening_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  candidate_name  TEXT NOT NULL,
  candidate_email TEXT,
  source          TEXT,
  applied_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS application_stage (
  application_id INT NOT NULL REFERENCES application(application_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  stage_name     TEXT NOT NULL,
  entered_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  exited_at      TIMESTAMPTZ,
  decision       TEXT, -- pass/fail/offer/decline
  PRIMARY KEY (application_id, stage_name, entered_at)
);

CREATE TABLE IF NOT EXISTS offer (
  offer_id       SERIAL PRIMARY KEY,
  application_id INT NOT NULL REFERENCES application(application_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  offered_comp   NUMERIC(12,2),
  offered_date   DATE NOT NULL,
  accepted_date  DATE,
  status         TEXT -- accepted/declined/expired
);

-------------------------
-- Turnover / Retention
-------------------------
CREATE TABLE IF NOT EXISTS employee_exit (
  employee_id     INT PRIMARY KEY REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  exit_date       DATE NOT NULL,
  reason          TEXT,
  voluntary       BOOLEAN,
  eligible_rehire BOOLEAN
);
CREATE INDEX IF NOT EXISTS idx_employee_exit_date ON employee_exit(exit_date);

-------------------------
-- Engagement (surveys, eNPS)
-------------------------
CREATE TABLE IF NOT EXISTS engagement_survey (
  survey_id   SERIAL PRIMARY KEY,
  title       TEXT NOT NULL,
  launched_at DATE NOT NULL,
  closed_at   DATE
);

CREATE TABLE IF NOT EXISTS engagement_question (
  question_id  SERIAL PRIMARY KEY,
  survey_id    INT NOT NULL REFERENCES engagement_survey(survey_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  question_txt TEXT NOT NULL,
  theme        TEXT
);

CREATE TABLE IF NOT EXISTS engagement_response (
  survey_id    INT NOT NULL REFERENCES engagement_survey(survey_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  employee_id  INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  question_id  INT NOT NULL REFERENCES engagement_question(question_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  answer_num   NUMERIC(4,2),
  answered_at  TIMESTAMPTZ DEFAULT NOW(),
  PRIMARY KEY (survey_id, employee_id, question_id)
);

CREATE TABLE IF NOT EXISTS enps_response (
  survey_id    INT NOT NULL REFERENCES engagement_survey(survey_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  employee_id  INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  score        INT CHECK (score BETWEEN 0 AND 10),
  answered_at  TIMESTAMPTZ DEFAULT NOW(),
  PRIMARY KEY (survey_id, employee_id)
);

-------------------------
-- Learning & Development
-------------------------
CREATE TABLE IF NOT EXISTS course (
  course_id  SERIAL PRIMARY KEY,
  title      TEXT NOT NULL,
  category   TEXT,
  hours      NUMERIC(5,2),
  cost       NUMERIC(12,2)
);

CREATE TABLE IF NOT EXISTS course_enrollment (
  course_id    INT NOT NULL REFERENCES course(course_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  employee_id  INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  enrolled_at  DATE NOT NULL,
  completed_at DATE,
  result       TEXT,  -- pass/fail/withdraw
  PRIMARY KEY (course_id, employee_id)
);
CREATE INDEX IF NOT EXISTS idx_course_enrollment_emp ON course_enrollment(employee_id, completed_at);

-------------------------
-- Attendance
-------------------------
CREATE TABLE IF NOT EXISTS attendance (
  attendance_id  SERIAL PRIMARY KEY,
  employee_id    INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  check_in_at    TIMESTAMPTZ NOT NULL,
  check_out_at   TIMESTAMPTZ,
  status         attendance_status NOT NULL DEFAULT 'present',
  notes          TEXT,
  created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_attendance_employee_date
  ON attendance (employee_id, check_in_at DESC);

-------------------------
-- Documents / Media
-------------------------
CREATE TABLE IF NOT EXISTS employeemedia (
  media_id     SERIAL PRIMARY KEY,
  employee_id  INT NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  file_type    VARCHAR(50) NOT NULL,
  file_url     VARCHAR(255) NOT NULL,
  file_name    VARCHAR(100),
  uploaded_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  is_active    BOOLEAN NOT NULL DEFAULT TRUE
);

-------------------------
-- Audit log
-------------------------
CREATE TABLE IF NOT EXISTS auditlog (
  log_id           INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id          INT NOT NULL REFERENCES useraccount(user_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  action           VARCHAR(100) NOT NULL,
  details          TEXT,
  action_timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_auditlog_time ON auditlog(action_timestamp DESC);

-------------------------
-- AI feedback history (for Ask AI / summaries)
-------------------------
CREATE TABLE IF NOT EXISTS ai_feedback_history (
  id            BIGSERIAL PRIMARY KEY,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  user_id       UUID REFERENCES fastapi_users(id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  employee_id   INT  REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  dept          TEXT,
  from_date     DATE,
  to_date       DATE,
  prompt        TEXT NOT NULL,
  model_name    TEXT NOT NULL,
  review_count  INT  NOT NULL DEFAULT 0,
  avg_rating    NUMERIC(6,2),
  summary_md    TEXT NOT NULL,
  context_hash  TEXT,
  meta          JSONB
);
CREATE INDEX IF NOT EXISTS idx_ai_feedback_history_created_at ON ai_feedback_history (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_ai_feedback_history_user       ON ai_feedback_history (user_id);
CREATE INDEX IF NOT EXISTS idx_ai_feedback_history_dept       ON ai_feedback_history (dept);

-------------------------
-- Analytics-friendly snapshots
-------------------------
CREATE TABLE IF NOT EXISTS employee_snapshot_monthly (
  snapshot_month DATE NOT NULL,                 -- e.g., 2025-09-01
  employee_id    INT  NOT NULL REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  department_id  INT  REFERENCES department(department_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  job_id         INT  REFERENCES job(job_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  manager_id     INT  REFERENCES employee(employee_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  fte            NUMERIC(3,2) DEFAULT 1.0,
  active_flag    BOOLEAN NOT NULL,
  PRIMARY KEY (snapshot_month, employee_id)
);
CREATE INDEX IF NOT EXISTS idx_emp_snap_by_dept ON employee_snapshot_monthly(department_id, snapshot_month);

-------------------------
-- Materialized Views (dashboards)
-------------------------
-- Performance summary by cycle
CREATE MATERIALIZED VIEW IF NOT EXISTS mv_perf_summary AS
SELECT
  rc.cycle_id,
  rc.cycle_name,
  COUNT(DISTINCT f.employee_id)                              AS employees_reviewed,
  ROUND(AVG(f.final_score)::numeric, 2)                      AS avg_score,
  COALESCE(SUM(f.overdue_count), 0)                          AS overdue,
  SUM(CASE WHEN f.promotions_flag THEN 1 ELSE 0 END)         AS promotions
FROM fact_performance_cycle f
JOIN review_cycle rc ON rc.cycle_id = f.cycle_id
GROUP BY rc.cycle_id, rc.cycle_name;

CREATE INDEX IF NOT EXISTS idx_mv_perf_summary_cycle ON mv_perf_summary(cycle_id);

-- Average score trend by month (derived from cycle window)
CREATE MATERIALIZED VIEW IF NOT EXISTS mv_perf_trend_month AS
SELECT
  date_trunc('month', rc.start_date)::date AS month,
  ROUND(AVG(f.final_score)::numeric, 2)     AS avg_score
FROM fact_performance_cycle f
JOIN review_cycle rc ON rc.cycle_id = f.cycle_id
GROUP BY 1
ORDER BY 1;

-- Rating distribution buckets by cycle
CREATE MATERIALIZED VIEW IF NOT EXISTS mv_perf_distribution AS
SELECT
  rc.cycle_id,
  CASE
    WHEN f.final_score < 7.0 THEN '6.0-6.9'
    WHEN f.final_score < 9.0 THEN '8.0-8.9'
    ELSE '9.0-10.0'
  END AS bucket,
  COUNT(*) AS count
FROM fact_performance_cycle f
JOIN review_cycle rc ON rc.cycle_id = f.cycle_id
GROUP BY rc.cycle_id, bucket;

-- Attendance daily rollup (for pies & timeseries)
CREATE MATERIALIZED VIEW IF NOT EXISTS mv_attendance_day AS
SELECT
  a.employee_id,
  a.check_in_at::date AS day,
  a.status,
  COUNT(*) AS events
FROM attendance a
GROUP BY a.employee_id, day, a.status;

CREATE INDEX IF NOT EXISTS idx_mv_att_day ON mv_attendance_day(day, status);

-------------------------
-- Triggers
-------------------------
CREATE TRIGGER trg_employee_updated_at
BEFORE UPDATE ON employee
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

COMMIT;

-- Optional: convenience refresh statements (run post-load / nightly)
-- REFRESH MATERIALIZED VIEW CONCURRENTLY mv_perf_summary;
-- REFRESH MATERIALIZED VIEW CONCURRENTLY mv_perf_trend_month;
-- REFRESH MATERIALIZED VIEW CONCURRENTLY mv_perf_distribution;
-- REFRESH MATERIALIZED VIEW CONCURRENTLY mv_attendance_day;
