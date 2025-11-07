-- PeopleWise Database Schema
-- Production-ready schema without seed data

-- Region
CREATE TABLE Region (
    region_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    region_name VARCHAR(50) NOT NULL
);

-- Country
CREATE TABLE Country (
    country_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    country_name VARCHAR(50) NOT NULL,
    region_id INT NOT NULL,
    FOREIGN KEY (region_id) REFERENCES Region(region_id)
);

-- Location
CREATE TABLE Location (
    location_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    street_address VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL,
    state_province VARCHAR(50),
    postal_code VARCHAR(20),
    country_id INT NOT NULL,
    FOREIGN KEY (country_id) REFERENCES Country(country_id)
);

-- Department
CREATE TABLE Department (
    department_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    dept_name VARCHAR(50) NOT NULL,
    parent_dept_id INT,
    location_id INT NOT NULL,
    FOREIGN KEY (parent_dept_id) REFERENCES Department(department_id),
    FOREIGN KEY (location_id) REFERENCES Location(location_id)
);

-- PayGrade
CREATE TABLE PayGrade (
    pay_grade_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    grade_name VARCHAR(20) NOT NULL UNIQUE,
    min_salary DECIMAL(10,2) NOT NULL,
    max_salary DECIMAL(10,2) NOT NULL
);

-- Job
CREATE TABLE Job (
    job_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    job_title VARCHAR(50) NOT NULL,
    job_description TEXT,
    pay_grade_id INT NOT NULL,
    FOREIGN KEY (pay_grade_id) REFERENCES PayGrade(pay_grade_id)
);

-- Employees
CREATE TABLE Employee (
    employee_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    ssn VARCHAR(20) UNIQUE NOT NULL,
    date_of_birth DATE,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(20),
    hire_date DATE NOT NULL,
    job_id INT NOT NULL,
    department_id INT NOT NULL,
    manager_id INT,
    current_salary DECIMAL(10,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    FOREIGN KEY (job_id) REFERENCES Job(job_id),
    FOREIGN KEY (department_id) REFERENCES Department(department_id),
    FOREIGN KEY (manager_id) REFERENCES Employee(employee_id)
);

-- Salary
CREATE TABLE Salary (
    salary_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employee_id INT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    effective_date DATE NOT NULL,
    FOREIGN KEY (employee_id) REFERENCES Employee(employee_id)
);

-- CompensationReview
CREATE TABLE CompensationReview (
    review_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employee_id INT NOT NULL,
    manager_id INT NOT NULL,
    review_date DATE NOT NULL,
    raise_amount DECIMAL(10,2),
    bonus_amount DECIMAL(10,2),
    comments TEXT,
    FOREIGN KEY (employee_id) REFERENCES Employee(employee_id),
    FOREIGN KEY (manager_id) REFERENCES Employee(employee_id)
);

-- Bonus
CREATE TABLE Bonus (
    bonus_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employee_id INT NOT NULL,
    bonus_amount DECIMAL(10,2) NOT NULL,
    bonus_date DATE NOT NULL,
    bonus_type VARCHAR(50),
    description TEXT,
    FOREIGN KEY (employee_id) REFERENCES Employee(employee_id)
);

-- Objective
CREATE TABLE Objective (
    objective_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employee_id INT NOT NULL,
    manager_id INT NOT NULL,
    objective_text TEXT NOT NULL,
    due_date DATE,
    FOREIGN KEY (employee_id) REFERENCES Employee(employee_id),
    FOREIGN KEY (manager_id) REFERENCES Employee(employee_id)
);

-- SelfAssessment
CREATE TABLE SelfAssessment (
    self_assessment_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    objective_id INT NOT NULL,
    self_rating INT,
    comments TEXT,
    submission_date DATE NOT NULL,
    FOREIGN KEY (objective_id) REFERENCES Objective(objective_id)
);

-- ManagerReview
CREATE TABLE ManagerReview (
    manager_review_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    objective_id INT NOT NULL,
    manager_id INT NOT NULL,
    manager_rating INT,
    comments TEXT,
    review_date DATE NOT NULL,
    FOREIGN KEY (objective_id) REFERENCES Objective(objective_id),
    FOREIGN KEY (manager_id) REFERENCES Employee(employee_id)
);

-- PerformanceScore
CREATE TABLE PerformanceScore (
    performance_score_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employee_id INT NOT NULL,
    review_year SMALLINT NOT NULL,
    score DECIMAL(5,2) NOT NULL,
    FOREIGN KEY (employee_id) REFERENCES Employee(employee_id),
    UNIQUE(employee_id, review_year)
);

-- SkillGap
CREATE TABLE SkillGap (
    skill_gap_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employee_id INT NOT NULL,
    skill_name VARCHAR(100) NOT NULL,
    gap_level INT NOT NULL,
    comments TEXT,
    FOREIGN KEY (employee_id) REFERENCES Employee(employee_id)
);

-- SentimentAnalysis
CREATE TABLE SentimentAnalysis (
    sentiment_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employee_id INT NOT NULL,
    sentiment_score DECIMAL(5,2) NOT NULL,
    sentiment_label VARCHAR(20),
    analysis_date DATE NOT NULL,
    FOREIGN KEY (employee_id) REFERENCES Employee(employee_id)
);

-- CandidateRanking
CREATE TABLE CandidateRanking (
    candidate_ranking_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    job_id INT NOT NULL,
    candidate_name VARCHAR(100) NOT NULL,
    candidate_email VARCHAR(100),
    ranking_score DECIMAL(5,2) NOT NULL,
    ranked_date DATE NOT NULL,
    FOREIGN KEY (job_id) REFERENCES Job(job_id)
);

-- Role
CREATE TABLE Role (
    role_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    role_name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT
);

-- Legacy User table (kept for reference but not used)
CREATE TABLE UserAccount (
    user_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role_id INT NOT NULL,
    employee_id INT UNIQUE,
    FOREIGN KEY (role_id) REFERENCES Role(role_id),
    FOREIGN KEY (employee_id) REFERENCES Employee(employee_id)
);

-- AuditLog
CREATE TABLE AuditLog (
    log_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id INT NOT NULL,
    action VARCHAR(100) NOT NULL,
    details TEXT,
    action_timestamp TIMESTAMP NOT NULL,
    FOREIGN KEY (user_id) REFERENCES UserAccount(user_id)
);

CREATE TABLE EmployeeMedia (
    media_id SERIAL PRIMARY KEY,
    employee_id INT NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    file_url VARCHAR(255) NOT NULL,        
    file_name VARCHAR(100),                 
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,          
    FOREIGN KEY (employee_id) REFERENCES Employee(employee_id)
);

-- FastAPI Users table
CREATE TABLE fastapi_users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(320) NOT NULL UNIQUE,
    hashed_password VARCHAR(1024) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_superuser BOOLEAN NOT NULL DEFAULT FALSE,
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    role_id INT REFERENCES Role(role_id),
    employee_id INT UNIQUE REFERENCES Employee(employee_id),
    phone VARCHAR(20),
    department_id INT REFERENCES Department(department_id)
);

CREATE TABLE public.attendance (
  attendance_id SERIAL PRIMARY KEY,
  employee_id   INTEGER NOT NULL,
  check_in_at   TIMESTAMPTZ NOT NULL,
  check_out_at  TIMESTAMPTZ,
  status        TEXT,               -- e.g., 'present', 'absent', 'remote'
  notes         TEXT,
  created_at    TIMESTAMPTZ DEFAULT now()
);

-- Link to employee table
ALTER TABLE public.attendance
  ADD CONSTRAINT fk_attendance_employee
  FOREIGN KEY (employee_id) REFERENCES public.employee(employee_id)
  ON UPDATE CASCADE ON DELETE RESTRICT;

-- Helpful indexes
CREATE INDEX idx_attendance_employee_date
  ON public.attendance (employee_id, check_in_at);

-- (Optional) constrain status to known values
-- If you want an enum:
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'attendance_status') THEN
    CREATE TYPE attendance_status AS ENUM ('present','absent','remote','pto','sick','holiday');
  END IF;
END $$;
ALTER TABLE public.attendance
  ALTER COLUMN status TYPE attendance_status USING status::attendance_status;

CREATE INDEX idx_fastapi_users_email ON fastapi_users(email);

-- =========
-- A) DATA MIGRATION (scale old 1–5 data to 1–10)
-- =========
-- Only multiplies if values look like the old scheme (<=5)
UPDATE selfassessment
SET self_rating = LEAST(10, ROUND(self_rating * 2.0, 1))
WHERE self_rating IS NOT NULL AND self_rating <= 5;

UPDATE managerreview
SET manager_rating = LEAST(10, ROUND(manager_rating * 2.0, 1))
WHERE manager_rating IS NOT NULL AND manager_rating <= 5;

UPDATE performancescore
SET score = LEAST(10, ROUND(score * 2.0, 2))
WHERE score IS NOT NULL AND score <= 5;

-- =========
-- B) TYPE CHANGES (allow decimals)
-- =========
ALTER TABLE selfassessment
  ALTER COLUMN self_rating TYPE NUMERIC(4,1) USING self_rating::NUMERIC;

ALTER TABLE managerreview
  ALTER COLUMN manager_rating TYPE NUMERIC(4,1) USING manager_rating::NUMERIC;

ALTER TABLE performancescore
  ALTER COLUMN score TYPE NUMERIC(4,2) USING score::NUMERIC;

-- =========
-- C) CHECK CONSTRAINTS (0..10)
-- (Drop old ones if they exist; names may differ across environments)
-- =========
DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM pg_constraint
    WHERE conname = 'selfassessment_self_rating_check'
  ) THEN
    ALTER TABLE selfassessment DROP CONSTRAINT selfassessment_self_rating_check;
  END IF;
END$$;

ALTER TABLE selfassessment
  ADD CONSTRAINT selfassessment_self_rating_check
  CHECK (self_rating >= 0 AND self_rating <= 10);

DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM pg_constraint
    WHERE conname = 'managerreview_manager_rating_check'
  ) THEN
    ALTER TABLE managerreview DROP CONSTRAINT managerreview_manager_rating_check;
  END IF;
END$$;

ALTER TABLE managerreview
  ADD CONSTRAINT managerreview_manager_rating_check
  CHECK (manager_rating >= 0 AND manager_rating <= 10);

DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM pg_constraint
    WHERE conname = 'performancescore_score_check'
  ) THEN
    ALTER TABLE performancescore DROP CONSTRAINT performancescore_score_check;
  END IF;
END$$;

ALTER TABLE performancescore
  ADD CONSTRAINT performancescore_score_check
  CHECK (score >= 0 AND score <= 10);
-- ai_feedback_history: stores each AI feedback run
CREATE TABLE IF NOT EXISTS public.ai_feedback_history (
  id              BIGSERIAL PRIMARY KEY,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
  user_id         UUID,                                -- fastapi_users.id
  employee_id     INT,                                  -- optional: focus on one employee
  dept            TEXT,                                 -- requested department or NULL=All
  from_date       DATE,
  to_date         DATE,
  prompt          TEXT NOT NULL,                        -- the human prompt we sent to Gemini
  model_name      TEXT NOT NULL,                        -- e.g., gemini-1.5-flash
  review_count    INT NOT NULL,                         -- how many reviews we summarized
  avg_rating      NUMERIC(6,2),                         -- precomputed average passed to LLM
  summary_md      TEXT NOT NULL,                        -- LLM output (markdown/plain text)
  context_hash    TEXT,                                 -- 8-16 char digest of input context
  meta            JSONB                                 -- free-form (caller, filters, etc.)
);

CREATE INDEX IF NOT EXISTS idx_ai_feedback_history_created_at
  ON public.ai_feedback_history (created_at DESC);

CREATE INDEX IF NOT EXISTS idx_ai_feedback_history_user
  ON public.ai_feedback_history (user_id);

CREATE INDEX IF NOT EXISTS idx_ai_feedback_history_dept
  ON public.ai_feedback_history (dept);
-- =====================================================================
-- PeopleWise DB — Performance, Recruiting, Engagement, L&D, Comp/Benefits
-- Target DB: peoplewise_db (legacy schema)
-- Safe to run multiple times (IF EXISTS / IF NOT EXISTS used)
-- =====================================================================

BEGIN;

-- Optional: ensure we default to public (adjust if you use another schema)
SET search_path = public;

-- ---------------------------------------------------------------------
-- 1) MUST-HAVE for Performance Reviews
-- ---------------------------------------------------------------------

-- a) Review cycles
CREATE TABLE IF NOT EXISTS review_cycle (
  cycle_id   SERIAL PRIMARY KEY,
  cycle_name TEXT NOT NULL,                 -- "2025 H1", "2025 Annual"
  start_date DATE NOT NULL,
  end_date   DATE NOT NULL,
  is_locked  BOOLEAN NOT NULL DEFAULT FALSE
);

-- b) Enrich objective (status/weight/category)
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name='objective' AND column_name='status'
  ) THEN
    ALTER TABLE objective ADD COLUMN status TEXT DEFAULT 'open';
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name='objective' AND column_name='weight'
  ) THEN
    ALTER TABLE objective ADD COLUMN weight NUMERIC(5,2) DEFAULT 1.0;
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name='objective' AND column_name='category'
  ) THEN
    ALTER TABLE objective ADD COLUMN category TEXT;
  END IF;
END$$;

-- c) Link reviews to cycles
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name='selfassessment' AND column_name='cycle_id'
  ) THEN
    ALTER TABLE selfassessment ADD COLUMN cycle_id INT REFERENCES review_cycle(cycle_id);
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name='managerreview' AND column_name='cycle_id'
  ) THEN
    ALTER TABLE managerreview ADD COLUMN cycle_id INT REFERENCES review_cycle(cycle_id);
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name='performancescore' AND column_name='cycle_id'
  ) THEN
    ALTER TABLE performancescore ADD COLUMN cycle_id INT REFERENCES review_cycle(cycle_id);
  END IF;
END$$;

-- d) Normalized “review facts” (per-employee per-cycle rollup)
CREATE TABLE IF NOT EXISTS fact_performance_cycle (
  id               BIGSERIAL PRIMARY KEY,
  employee_id      INT NOT NULL REFERENCES employee(employee_id),
  cycle_id         INT NOT NULL REFERENCES review_cycle(cycle_id),
  mgr_rating       NUMERIC(4,2),
  self_rating      NUMERIC(4,2),
  final_score      NUMERIC(4,2),         -- weighted/normalized score
  objectives_done  INT,
  objectives_total INT,
  overdue_count    INT,
  promotions_flag  BOOLEAN DEFAULT FALSE,
  UNIQUE (employee_id, cycle_id)
);

-- e) Reporting line history (so old reviews stick to past managers)
CREATE TABLE IF NOT EXISTS manager_assignment (
  employee_id INT NOT NULL REFERENCES employee(employee_id),
  manager_id  INT NOT NULL REFERENCES employee(employee_id),
  valid_from  DATE NOT NULL,
  valid_to    DATE,
  PRIMARY KEY (employee_id, valid_from)
);

-- Helpful supporting indexes for perf
CREATE INDEX IF NOT EXISTS idx_objective_emp_mgr_status
  ON objective (employee_id, manager_id, status);

CREATE INDEX IF NOT EXISTS idx_selfassessment_obj_cycle
  ON selfassessment (objective_id, cycle_id);

CREATE INDEX IF NOT EXISTS idx_managerreview_obj_cycle
  ON managerreview (objective_id, cycle_id);

CREATE INDEX IF NOT EXISTS idx_performancescore_emp_cycle
  ON performancescore (employee_id, cycle_id);

-- ---------------------------------------------------------------------
-- 2) NICE-TO-HAVE — Recruiting & Hiring
-- ---------------------------------------------------------------------

-- job_opening (ties to your existing job + department)
CREATE TABLE IF NOT EXISTS job_opening (
  opening_id     SERIAL PRIMARY KEY,
  job_id         INT NOT NULL REFERENCES job(job_id),
  department_id  INT REFERENCES department(department_id),
  opened_at      DATE NOT NULL,
  closed_at      DATE,
  headcount      INT NOT NULL DEFAULT 1,
  status         TEXT NOT NULL DEFAULT 'open' -- open/paused/closed
);

CREATE TABLE IF NOT EXISTS application (
  application_id  SERIAL PRIMARY KEY,
  opening_id      INT NOT NULL REFERENCES job_opening(opening_id),
  candidate_name  TEXT NOT NULL,
  candidate_email TEXT,
  source          TEXT,                          -- LinkedIn, referral, etc.
  applied_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS application_stage (
  application_id INT NOT NULL REFERENCES application(application_id) ON DELETE CASCADE,
  stage_name     TEXT NOT NULL,                  -- Screen, HM, Panel, Offer, etc.
  entered_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
  exited_at      TIMESTAMPTZ,
  decision       TEXT,                           -- pass/fail/offer/decline
  PRIMARY KEY (application_id, stage_name, entered_at)
);

CREATE TABLE IF NOT EXISTS offer (
  offer_id       SERIAL PRIMARY KEY,
  application_id INT NOT NULL REFERENCES application(application_id) ON DELETE CASCADE,
  offered_comp   NUMERIC(12,2),
  offered_date   DATE NOT NULL,
  accepted_date  DATE,
  status         TEXT                            -- accepted/declined/expired
);

-- Turnover / Retention
CREATE TABLE IF NOT EXISTS employee_exit (
  employee_id     INT PRIMARY KEY REFERENCES employee(employee_id),
  exit_date       DATE NOT NULL,
  reason          TEXT,
  voluntary       BOOLEAN,
  eligible_rehire BOOLEAN
);

-- ---------------------------------------------------------------------
-- 3) Engagement (surveys, eNPS)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS engagement_survey (
  survey_id   SERIAL PRIMARY KEY,
  title       TEXT NOT NULL,
  launched_at DATE NOT NULL,
  closed_at   DATE
);

CREATE TABLE IF NOT EXISTS engagement_question (
  question_id  SERIAL PRIMARY KEY,
  survey_id    INT NOT NULL REFERENCES engagement_survey(survey_id),
  question_txt TEXT NOT NULL,
  theme        TEXT                              -- e.g., "Work-life", "Mgr relationship"
);

CREATE TABLE IF NOT EXISTS engagement_response (
  survey_id    INT NOT NULL REFERENCES engagement_survey(survey_id) ON DELETE CASCADE,
  employee_id  INT NOT NULL REFERENCES employee(employee_id) ON DELETE CASCADE,
  question_id  INT NOT NULL REFERENCES engagement_question(question_id) ON DELETE CASCADE,
  answer_num   NUMERIC(4,2),                     -- 1..5 or 0..10
  answered_at  TIMESTAMPTZ DEFAULT now(),
  PRIMARY KEY (survey_id, employee_id, question_id)
);

CREATE TABLE IF NOT EXISTS enps_response (
  survey_id    INT NOT NULL REFERENCES engagement_survey(survey_id),
  employee_id  INT NOT NULL REFERENCES employee(employee_id),
  score        INT CHECK (score BETWEEN 0 AND 10),
  answered_at  TIMESTAMPTZ DEFAULT now(),
  PRIMARY KEY (survey_id, employee_id)
);

-- ---------------------------------------------------------------------
-- 4) Learning & Development
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS course (
  course_id  SERIAL PRIMARY KEY,
  title      TEXT NOT NULL,
  category   TEXT,                 -- Compliance, Management, Tech, etc.
  hours      NUMERIC(5,2),
  cost       NUMERIC(12,2)
);

CREATE TABLE IF NOT EXISTS course_enrollment (
  course_id    INT NOT NULL REFERENCES course(course_id),
  employee_id  INT NOT NULL REFERENCES employee(employee_id),
  enrolled_at  DATE NOT NULL,
  completed_at DATE,
  result       TEXT,               -- pass/fail/withdraw
  PRIMARY KEY (course_id, employee_id)
);

-- ---------------------------------------------------------------------
-- 5) Comp & Benefits
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS pay_band_history (
  employee_id     INT NOT NULL REFERENCES employee(employee_id),
  effective_from  DATE NOT NULL,
  effective_to    DATE,
  pay_grade_id    INT REFERENCES paygrade(pay_grade_id),
  base_salary     NUMERIC(12,2),
  PRIMARY KEY (employee_id, effective_from)
);

CREATE TABLE IF NOT EXISTS benefit_plan (
  plan_id     SERIAL PRIMARY KEY,
  plan_name   TEXT NOT NULL,
  category    TEXT NOT NULL          -- medical, dental, vision, wellness, etc.
);

CREATE TABLE IF NOT EXISTS benefit_enrollment (
  employee_id INT NOT NULL REFERENCES employee(employee_id),
  plan_id     INT NOT NULL REFERENCES benefit_plan(plan_id),
  start_date  DATE NOT NULL,
  end_date    DATE,
  PRIMARY KEY (employee_id, plan_id, start_date)
);

-- ---------------------------------------------------------------------
-- 6) Analytics-friendly additions (facts + snapshot)
-- ---------------------------------------------------------------------

-- Employee snapshot (SCD-2 by month) for denominators & historical joins
CREATE TABLE IF NOT EXISTS employee_snapshot_monthly (
  snapshot_month DATE NOT NULL,                 -- e.g., 2025-09-01
  employee_id    INT  NOT NULL REFERENCES employee(employee_id),
  department_id  INT  REFERENCES department(department_id),
  job_id         INT  REFERENCES job(job_id),
  manager_id     INT  REFERENCES employee(employee_id),
  fte            NUMERIC(3,2) DEFAULT 1.0,
  active_flag    BOOLEAN NOT NULL,
  PRIMARY KEY (snapshot_month, employee_id)
);

-- (Placeholders for additional facts if/when you add attendance/payroll warehouses)

-- ---------------------------------------------------------------------
-- 7) Materialized Views for instant endpoints
-- ---------------------------------------------------------------------

-- Performance summary per cycle
CREATE MATERIALIZED VIEW IF NOT EXISTS mv_perf_summary AS
SELECT
  rc.cycle_id,
  rc.cycle_name,
  COUNT(DISTINCT f.employee_id)                         AS employees_reviewed,
  ROUND(AVG(f.final_score)::numeric, 2)                 AS avg_score,
  SUM(COALESCE(f.overdue_count, 0))                     AS overdue,
  SUM(CASE WHEN COALESCE(f.promotions_flag, false) THEN 1 ELSE 0 END) AS promotions
FROM fact_performance_cycle f
JOIN review_cycle rc ON rc.cycle_id = f.cycle_id
GROUP BY rc.cycle_id, rc.cycle_name;

CREATE INDEX IF NOT EXISTS idx_mv_perf_summary_cycle
  ON mv_perf_summary (cycle_id);

-- Score trend by month (derived from cycle dates)
CREATE MATERIALIZED VIEW IF NOT EXISTS mv_perf_trend_month AS
SELECT
  date_trunc('month', rc.start_date)::date AS month,
  ROUND(AVG(f.final_score)::numeric, 2)     AS avg_score
FROM fact_performance_cycle f
JOIN review_cycle rc ON rc.cycle_id = f.cycle_id
GROUP BY 1
ORDER BY 1;

-- Rating distribution buckets
CREATE MATERIALIZED VIEW IF NOT EXISTS mv_perf_distribution AS
SELECT
  rc.cycle_id,
  CASE
    WHEN f.final_score IS NULL THEN 'unknown'
    WHEN f.final_score < 7.0 THEN '6.0–6.9'
    WHEN f.final_score < 9.0 THEN '8.0–8.9'
    ELSE '9.0–10.0'
  END AS bucket,
  COUNT(*) AS count
FROM fact_performance_cycle f
JOIN review_cycle rc ON rc.cycle_id = f.cycle_id
GROUP BY rc.cycle_id, bucket;

-- Attendance daily rollup (your existing attendance table)
-- (If attendance already exists in your DB; otherwise skip)
CREATE MATERIALIZED VIEW IF NOT EXISTS mv_attendance_day AS
SELECT
  a.employee_id,
  a.check_in_at::date AS day,
  a.status,
  COUNT(*) AS events
FROM attendance a
GROUP BY a.employee_id, day, a.status;

CREATE INDEX IF NOT EXISTS idx_mv_att_day
  ON mv_attendance_day (day, status);

COMMIT;

-- ---------------------------------------------------------------------
-- 8) REFRESH STRATEGY (run after batch loads or nightly)
-- (Keep outside of transaction if you plan to use CONCURRENTLY)
-- ---------------------------------------------------------------------
-- REFRESH MATERIALIZED VIEW CONCURRENTLY mv_perf_summary;
-- REFRESH MATERIALIZED VIEW CONCURRENTLY mv_perf_trend_month;
-- REFRESH MATERIALIZED VIEW CONCURRENTLY mv_perf_distribution;
-- REFRESH MATERIALIZED VIEW CONCURRENTLY mv_attendance_day;
