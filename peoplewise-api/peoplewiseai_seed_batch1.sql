-- peoplewiseai_seed_batch1.sql
-- Batch 1 seeds: region, country, location, paygrade, job,
--                department, role, review_cycle, employee, manager_assignment

BEGIN;

-- (optional) make output predictable
SET client_min_messages TO WARNING;
SET timezone TO 'UTC';

------------------------------------------------------------
-- 1) region
------------------------------------------------------------
INSERT INTO region (region_name) VALUES
  ('North America'),
  ('Europe'),
  ('Asia Pacific');

------------------------------------------------------------
-- 2) country  (FK -> region)
------------------------------------------------------------
INSERT INTO country (country_name, region_id) VALUES
  ('United States', 1),
  ('Canada',         1),
  ('United Kingdom', 2),
  ('Germany',        2),
  ('Japan',          3),
  ('Australia',      3);

------------------------------------------------------------
-- 3) location (FK -> country)
------------------------------------------------------------
INSERT INTO location (street_address, city, state_province, postal_code, country_id) VALUES
  ('123 Tech Plaza',        'San Francisco', 'CA',      '94105',   1),
  ('456 Innovation Dr',     'Austin',        'TX',      '73301',   1),
  ('1 Canary Wharf',        'London',        'England', 'E14 5AB', 3);

------------------------------------------------------------
-- 4) paygrade
------------------------------------------------------------
INSERT INTO paygrade (grade_name, min_salary, max_salary) VALUES
  ('Junior',     45000,  65000),
  ('Mid-Level',  65000,  90000),
  ('Senior',     90000, 130000),
  ('Lead',      120000, 160000),
  ('Director',  180000, 250000),
  ('VP',        220000, 300000),
  ('C-Level',   280000, 500000);

------------------------------------------------------------
-- 5) job (FK -> paygrade)
------------------------------------------------------------
INSERT INTO job (job_title, job_description, pay_grade_id) VALUES
  ('CEO',                     'Chief Executive Officer',           7),
  ('CTO',                     'Chief Technology Officer',           7),
  ('VP Engineering',          'Leads engineering org',              6),
  ('Director of Marketing',   'Leads marketing',                    5),
  ('Director of Sales',       'Leads sales',                        5),
  ('HR Manager',              'Leads HR',                           5),
  ('Finance Manager',         'Leads Finance',                      5),
  ('Support Lead',            'Leads Support',                      4),
  ('Software Engineer',       'Builds software',                    2),
  ('Senior Software Engineer','Builds software (senior)',           3),
  ('Product Manager',         'Owns product lifecycle',             3),
  ('Data Scientist',          'ML/analytics',                       3),
  ('DevOps Engineer',         'Infra & CI/CD',                      2),
  ('UX Designer',             'Design/UX',                          2),
  ('Sales Representative',    'Sells to customers',                 2),
  ('Marketing Manager',       'Campaigns & growth',                 3),
  ('IT Support Specialist',   'Support tickets',                    1),
  ('Accountant',              'Finance ops',                        2),
  ('Recruiter',               'Talent acquisition',                 2);

------------------------------------------------------------
-- 6) department (FK -> location)
-- Targets to be completed in later batches:
--   Engineering(20), Marketing(10), Sales(10), HR(6), Support(6), Finance(6)
------------------------------------------------------------
INSERT INTO department (dept_name, parent_dept_id, location_id) VALUES
  ('Engineering',      NULL, 1),
  ('Marketing',        NULL, 2),
  ('Sales',            NULL, 2),
  ('Human Resources',  NULL, 3),
  ('Support',          NULL, 2),
  ('Finance',          NULL, 3);

------------------------------------------------------------
-- 7) role (application roles, not job titles)
------------------------------------------------------------
INSERT INTO role (role_name, description) VALUES
  ('Super Admin',  'Full access'),
  ('HR Admin',     'HR administration'),
  ('Manager',      'People manager'),
  ('Employee',     'Standard employee'),
  ('Finance Admin','Finance & payroll'),
  ('IT Admin',     'IT systems admin');

------------------------------------------------------------
-- 8) review_cycle (2025)
------------------------------------------------------------
INSERT INTO review_cycle (cycle_name, start_date, end_date, is_locked) VALUES
  ('2025 H1',     '2025-01-01', '2025-06-30', FALSE),
  ('2025 H2',     '2025-07-01', '2025-12-31', FALSE),
  ('2025 Annual', '2025-01-01', '2025-12-31', FALSE);

------------------------------------------------------------
-- 9) employee (FK -> job, department, manager_id nullable)
--    All hire_date in 2025.
--    Manager chain:
--       CEO manages self (to allow NOT NULL in manager_assignment later)
--       CTO -> CEO
--       VP Eng -> CTO
--       Function directors/managers -> CEO
--       ICs -> their function lead
------------------------------------------------------------

-- Core leadership (dept_id=1 Engineering for CEO/CTO/VP Eng; others in their functions)
INSERT INTO employee
  (first_name, last_name, ssn, date_of_birth, email, phone, hire_date, job_id, department_id, manager_id, current_salary)
VALUES
  -- 1 CEO
  ('Sarah','Chen','900-11-0001','1982-03-15','sarah.chen@peoplewise.ai','555-1001','2025-01-02', 1, 1, NULL, 450000.00),
  -- 2 CTO (mgr=1)
  ('Michael','Rodriguez','900-11-0002','1980-07-22','michael.rodriguez@peoplewise.ai','555-1002','2025-01-03', 2, 1, 1, 380000.00),
  -- 3 VP Eng (mgr=2)
  ('David','Williams','900-11-0003','1985-05-14','david.williams@peoplewise.ai','555-1003','2025-01-04', 3, 1, 2, 260000.00),

  -- Functional heads (mgr=1 CEO)
  -- 4 Director of Marketing
  ('Amanda','Garcia','900-11-0004','1987-02-12','amanda.garcia@peoplewise.ai','555-1004','2025-01-05', 4, 2, 1, 210000.00),
  -- 5 Director of Sales
  ('Christopher','Martinez','900-11-0005','1988-10-07','christopher.martinez@peoplewise.ai','555-1005','2025-01-06', 5, 3, 1, 210000.00),
  -- 6 HR Manager
  ('Matthew','Taylor','1983-01-30'::date,'900-11-0006','matthew.taylor@peoplewise.ai','555-1006','2025-01-07', 6, 4, 1, 190000.00),
  -- 7 Finance Manager
  ('Kathleen','Cox','900-11-0007','1986-12-14','kathleen.cox@peoplewise.ai','555-1007','2025-01-08', 7, 6, 1, 195000.00),
  -- 8 Support Lead
  ('Nicole','Thompson','900-11-0008','1989-11-28','nicole.thompson@peoplewise.ai','555-1008','2025-01-09', 8, 5, 1, 150000.00),

  -- Engineering ICs (mgr=3 VP Eng)
  -- 9..12
  ('Emily','Johnson','900-11-0101','1992-11-08','emily.johnson@peoplewise.ai','555-2001','2025-01-10', 9,  1, 3,  90000.00),
  ('Ryan','White','900-11-0102','1991-05-09','ryan.white@peoplewise.ai','555-2002','2025-01-10', 10, 1, 3, 120000.00),
  ('James','Wilson','900-11-0103','1991-08-25','james.wilson@peoplewise.ai','555-2003','2025-01-11', 13, 1, 3,  95000.00),
  ('Lisa','Davis','900-11-0104','1986-04-18','lisa.davis@peoplewise.ai','555-2004','2025-01-12', 12, 1, 3, 115000.00),

  -- Marketing ICs (mgr=4 Dir Marketing) 13..14
  ('Jessica','Anderson','900-11-0201','1990-06-20','jessica.anderson@peoplewise.ai','555-2101','2025-01-12', 16, 2, 4, 110000.00),
  ('Stephanie','Clark','900-11-0202','1993-04-03','stephanie.clark@peoplewise.ai','555-2102','2025-01-13', 14, 2, 4,  82000.00),

  -- Sales ICs (mgr=5 Dir Sales) 15..16
  ('Mark','Lewis','900-11-0301','1991-03-08','mark.lewis@peoplewise.ai','555-2201','2025-01-13', 15, 3, 5,  90000.00),
  ('Brandon','Lewis','900-11-0302','1989-09-21','brandon.lewis@peoplewise.ai','555-2202','2025-01-14', 15, 3, 5,  92000.00),

  -- HR IC (mgr=6 HR Manager) 17
  ('Ashley','Lee','900-11-0401','1994-03-14','ashley.lee@peoplewise.ai','555-2301','2025-01-15', 19, 4, 6,  78000.00),

  -- Finance IC (mgr=7 Finance Manager) 18
  ('Thomas','Richardson','900-11-0601','1984-06-10','thomas.richardson@peoplewise.ai','555-2401','2025-01-16', 18, 6, 7,  99000.00),

  -- Support ICs (mgr=8 Support Lead) 19..20
  ('Michelle','Gray','900-11-0501','1987-07-18','michelle.gray@peoplewise.ai','555-2501','2025-01-16', 17, 5, 8,  68000.00),
  ('Kevin','Harris','900-11-0502','1986-08-16','kevin.harris@peoplewise.ai','555-2502','2025-01-17', 17, 5, 8,  69000.00);

-- Make CEO manage self to satisfy non-null FK when we insert manager_assignment
UPDATE employee SET manager_id = employee_id WHERE employee_id = 1;

------------------------------------------------------------
-- 10) manager_assignment (PK: employee_id, valid_from)  NOT NULL manager_id
--     Roots map to themselves.
------------------------------------------------------------
-- Exec chain
INSERT INTO manager_assignment (employee_id, manager_id, valid_from, valid_to) VALUES
  (1,  1, '2025-01-01', NULL),  -- CEO -> self
  (2,  1, '2025-01-01', NULL),  -- CTO -> CEO
  (3,  2, '2025-01-01', NULL);  -- VP Eng -> CTO

-- Function heads -> CEO
INSERT INTO manager_assignment (employee_id, manager_id, valid_from, valid_to) VALUES
  (4, 1, '2025-01-01', NULL),   -- Dir Marketing -> CEO
  (5, 1, '2025-01-01', NULL),   -- Dir Sales -> CEO
  (6, 1, '2025-01-01', NULL),   -- HR Manager -> CEO
  (7, 1, '2025-01-01', NULL),   -- Finance Manager -> CEO
  (8, 1, '2025-01-01', NULL);   -- Support Lead -> CEO

-- ICs -> function heads
-- Engineering ICs -> VP Eng (3)
INSERT INTO manager_assignment (employee_id, manager_id, valid_from, valid_to) VALUES
  (9,  3, '2025-01-10', NULL),
  (10, 3, '2025-01-10', NULL),
  (11, 3, '2025-01-11', NULL),
  (12, 3, '2025-01-12', NULL);

-- Marketing ICs -> Dir Marketing (4)
INSERT INTO manager_assignment (employee_id, manager_id, valid_from, valid_to) VALUES
  (13, 4, '2025-01-12', NULL),
  (14, 4, '2025-01-13', NULL);

-- Sales ICs -> Dir Sales (5)
INSERT INTO manager_assignment (employee_id, manager_id, valid_from, valid_to) VALUES
  (15, 5, '2025-01-13', NULL),
  (16, 5, '2025-01-14', NULL);

-- HR IC -> HR Manager (6)
INSERT INTO manager_assignment (employee_id, manager_id, valid_from, valid_to) VALUES
  (17, 6, '2025-01-15', NULL);

-- Finance IC -> Finance Manager (7)
INSERT INTO manager_assignment (employee_id, manager_id, valid_from, valid_to) VALUES
  (18, 7, '2025-01-16', NULL);

-- Support ICs -> Support Lead (8)
INSERT INTO manager_assignment (employee_id, manager_id, valid_from, valid_to) VALUES
  (19, 8, '2025-01-16', NULL),
  (20, 8, '2025-01-17', NULL);

COMMIT;
