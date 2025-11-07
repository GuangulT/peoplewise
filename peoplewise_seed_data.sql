-- PeopleWise AI - Development Seed Data
-- This file creates test data for development
-- Use this after creating the database schema with peoplewise_db.sql

-- Insert Regions
INSERT INTO Region (region_name) VALUES 
    ('North America'),
    ('Europe'),
    ('Asia Pacific'),
    ('Latin America');

-- Insert Countries
INSERT INTO Country (country_name, region_id) VALUES 
    ('United States', 1),
    ('Canada', 1),
    ('United Kingdom', 2),
    ('Germany', 2),
    ('France', 2),
    ('Japan', 3),
    ('Australia', 3),
    ('Singapore', 3),
    ('Brazil', 4),
    ('Mexico', 4);

-- Insert Locations
INSERT INTO Location (street_address, city, state_province, postal_code, country_id) VALUES 
    ('123 Tech Plaza', 'San Francisco', 'CA', '94105', 1),
    ('456 Innovation Drive', 'Austin', 'TX', '73301', 1),
    ('789 Digital Avenue', 'New York', 'NY', '10001', 1),
    ('321 Startup Street', 'Seattle', 'WA', '98101', 1),
    ('654 Code Lane', 'Toronto', 'ON', 'M5V 3A8', 2),
    ('987 Tech Tower', 'London', 'England', 'EC1A 1BB', 3),
    ('147 Future Road', 'Berlin', 'Berlin', '10115', 4),
    ('258 Cloud Way', 'Paris', 'Île-de-France', '75001', 5),
    ('369 Data Drive', 'Tokyo', 'Tokyo', '100-0001', 6),
    ('741 AI Avenue', 'Sydney', 'NSW', '2000', 7);

-- Insert PayGrades
INSERT INTO PayGrade (grade_name, min_salary, max_salary) VALUES 
    ('Junior', 45000.00, 65000.00),
    ('Mid-Level', 65000.00, 90000.00),
    ('Senior', 90000.00, 130000.00),
    ('Lead', 120000.00, 160000.00),
    ('Principal', 150000.00, 200000.00),
    ('Director', 180000.00, 250000.00),
    ('VP', 220000.00, 300000.00),
    ('C-Level', 280000.00, 500000.00),
    ('Intern', 25000.00, 45000.00),
    ('Consultant', 80000.00, 150000.00);

-- Insert Jobs
INSERT INTO Job (job_title, job_description, pay_grade_id) VALUES 
    ('Software Engineer', 'Develops and maintains software applications', 2),
    ('Senior Software Engineer', 'Lead software development projects', 3),
    ('Engineering Manager', 'Manages engineering teams and projects', 4),
    ('Product Manager', 'Manages product development and strategy', 3),
    ('Data Scientist', 'Analyzes data and builds predictive models', 3),
    ('DevOps Engineer', 'Manages infrastructure and deployment pipelines', 2),
    ('UX Designer', 'Designs user experiences and interfaces', 2),
    ('Marketing Manager', 'Develops and executes marketing strategies', 3),
    ('Sales Representative', 'Sells products and services to clients', 2),
    ('HR Manager', 'Manages human resources and employee relations', 3),
    ('Finance Manager', 'Manages financial planning and analysis', 3),
    ('CEO', 'Chief Executive Officer', 8),
    ('CTO', 'Chief Technology Officer', 8),
    ('VP Engineering', 'Vice President of Engineering', 7),
    ('Director of Sales', 'Directs sales operations', 6),
    ('QA Engineer', 'Tests software quality and functionality', 2),
    ('Business Analyst', 'Analyzes business processes and requirements', 2),
    ('Project Manager', 'Manages project timelines and deliverables', 3),
    ('IT Support Specialist', 'Provides technical support and assistance', 1),
    ('Content Writer', 'Creates written content for various platforms', 1);

-- Insert Departments
INSERT INTO Department (dept_name, parent_dept_id, location_id) VALUES 
    ('Engineering', NULL, 1),
    ('Product', NULL, 1),
    ('Sales', NULL, 2),
    ('Marketing', NULL, 2),
    ('Human Resources', NULL, 3),
    ('Finance', NULL, 3),
    ('Operations', NULL, 4),
    ('Customer Success', NULL, 2),
    ('Data Science', 1, 1),
    ('Frontend Engineering', 1, 1),
    ('Backend Engineering', 1, 1),
    ('DevOps', 1, 4),
    ('Quality Assurance', 1, 1),
    ('UX/UI Design', 2, 1),
    ('Business Development', 3, 2),
    ('Content Marketing', 4, 2),
    ('Technical Writing', 4, 1),
    ('Recruiting', 5, 3),
    ('Accounting', 6, 3),
    ('Legal', 6, 3);

-- Insert Employees
INSERT INTO Employee (first_name, last_name, ssn, date_of_birth, email, phone, hire_date, job_id, department_id, manager_id, current_salary) VALUES 
    ('Sarah', 'Chen', '123-45-6789', '1985-03-15', 'sarah.chen@peoplewise.ai', '555-0101', '2020-01-15', 12, 1, NULL, 450000.00),
    ('Michael', 'Rodriguez', '987-65-4321', '1982-07-22', 'michael.rodriguez@peoplewise.ai', '555-0102', '2020-02-01', 13, 1, 1, 380000.00),
    ('Emily', 'Johnson', '456-78-9123', '1990-11-08', 'emily.johnson@peoplewise.ai', '555-0103', '2021-03-10', 1, 10, 2, 75000.00),
    ('David', 'Williams', '789-12-3456', '1988-05-14', 'david.williams@peoplewise.ai', '555-0104', '2020-08-20', 2, 11, 2, 95000.00),
    ('Jennifer', 'Smith', '321-54-6987', '1987-09-30', 'jennifer.smith@peoplewise.ai', '555-0105', '2019-06-15', 3, 1, 2, 125000.00),
    ('Robert', 'Brown', '654-32-1098', '1992-12-03', 'robert.brown@peoplewise.ai', '555-0106', '2021-09-12', 4, 2, 1, 110000.00),
    ('Lisa', 'Davis', '876-54-3210', '1986-04-18', 'lisa.davis@peoplewise.ai', '555-0107', '2020-11-08', 5, 9, 2, 105000.00),
    ('James', 'Wilson', '210-98-7654', '1991-08-25', 'james.wilson@peoplewise.ai', '555-0108', '2022-01-20', 6, 12, 2, 85000.00),
    ('Amanda', 'Garcia', '543-21-0987', '1989-02-12', 'amanda.garcia@peoplewise.ai', '555-0109', '2021-04-05', 8, 4, 1, 98000.00),
    ('Christopher', 'Martinez', '098-76-5432', '1993-10-07', 'christopher.martinez@peoplewise.ai', '555-0110', '2022-07-18', 9, 3, 1, 72000.00),
    ('Jessica', 'Anderson', '765-43-2109', '1990-06-20', 'jessica.anderson@peoplewise.ai', '555-0111', '2021-12-01', 7, 14, 6, 82000.00),
    ('Matthew', 'Taylor', '432-10-9876', '1985-01-30', 'matthew.taylor@peoplewise.ai', '555-0112', '2020-05-25', 10, 5, 1, 92000.00),
    ('Ashley', 'Lee', '109-87-6543', '1994-03-14', 'ashley.lee@peoplewise.ai', '555-0113', '2022-10-10', 16, 13, 5, 68000.00),
    ('Daniel', 'Jackson', '876-54-9999', '1988-12-05', 'daniel.jackson@peoplewise.ai', '555-0114', '2019-09-30', 15, 3, 1, 115000.00),
    ('Michelle', 'Gray', '234-56-7890', '1987-07-18', 'michelle.gray@peoplewise.ai', '555-0115', '2020-03-22', 19, 7, 1, 65000.00),
    ('Ryan', 'White', '567-89-0123', '1991-05-09', 'ryan.white@peoplewise.ai', '555-0116', '2021-08-14', 17, 2, 6, 78000.00),
    ('Nicole', 'Thompson', '890-12-3456', '1992-11-28', 'nicole.thompson@peoplewise.ai', '555-0117', '2022-02-07', 18, 1, 5, 88000.00),
    ('Kevin', 'Harris', '345-67-8901', '1986-08-16', 'kevin.harris@peoplewise.ai', '555-0118', '2020-12-12', 1, 10, 5, 73000.00),
    ('Stephanie', 'Clark', '678-90-1234', '1993-04-03', 'stephanie.clark@peoplewise.ai', '555-0119', '2021-06-28', 20, 16, 9, 62000.00),
    ('Brandon', 'Lewis', '901-23-4567', '1989-09-21', 'brandon.lewis@peoplewise.ai', '555-0120', '2022-04-15', 2, 11, 5, 91000.00),
    ('Thomas', 'Richardson', '111-22-3333', '1984-06-10', 'thomas.richardson@peoplewise.ai', '555-0121', '2019-01-05', 10, 5, 1, 95000.00),
    ('Danielle', 'Bailey', '222-33-4444', '1990-08-22', 'danielle.bailey@peoplewise.ai', '555-0122', '2020-07-18', 10, 18, 12, 88000.00),
    ('Kathleen', 'Cox', '333-44-5555', '1987-12-14', 'kathleen.cox@peoplewise.ai', '555-0123', '2019-11-30', 11, 19, 1, 102000.00),
    ('Mark', 'Lewis', '444-55-6666', '1991-03-08', 'mark.lewis@peoplewise.ai', '555-0124', '2021-05-20', 1, 10, 5, 74000.00),
    ('Brian', 'Walker', '555-66-7777', '1988-10-25', 'brian.walker@peoplewise.ai', '555-0125', '2020-09-08', 6, 12, 2, 86000.00);

-- Insert Roles
INSERT INTO Role (role_name, description) VALUES 
    ('Super Admin', 'Full system access and administration'),
    ('HR Admin', 'Human resources administration'),
    ('Manager', 'Team and department management'),
    ('Employee', 'Standard employee access'),
    ('Finance Admin', 'Financial data and payroll administration'),
    ('IT Admin', 'IT systems and infrastructure administration');

-- Insert legacy UserAccount data (for reference)
INSERT INTO UserAccount (username, password_hash, role_id, employee_id) VALUES 
    ('sarah.chen', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewlTxAVZgYpyWPKK', 1, 1),
    ('michael.rodriguez', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewlTxAVZgYpyWPKK', 1, 2),
    ('thomas.richardson', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewlTxAVZgYpyWPKK', 2, 21),
    ('jennifer.smith', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewlTxAVZgYpyWPKK', 3, 5),
    ('amanda.garcia', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewlTxAVZgYpyWPKK', 3, 9);

-- Insert FastAPI Users with unique password hashes (all password123)
INSERT INTO fastapi_users (email, hashed_password, is_active, is_superuser, is_verified, role_id, employee_id) VALUES 
    ('sarah.chen@peoplewise.ai', '$2b$12$3w4ptkj2D.bImvx1P.xEYer/4Tpv/tTyYCCsKhhPhil685Wk1huPG', TRUE, TRUE, TRUE, 1, 1),
    ('michael.rodriguez@peoplewise.ai', '$2b$12$CdwNGtDy67/SYcHyNCVmEeerYiNHxANSW3wL6WcrSvgnvK5eEqO0u', TRUE, TRUE, TRUE, 1, 2),
    ('thomas.richardson@peoplewise.ai', '$2b$12$Jkxq6A2Ls0I/9HqFhd6haeLDImDmTLcskdqZOM7f7Qpw9y6e5P.Le', TRUE, FALSE, TRUE, 2, 21),
    ('jennifer.smith@peoplewise.ai', '$2b$12$5GXYuZ.n8i73ek4n9snVguWC3kZWKvMZyK6ww7I0x4EUQ1ahZHq3O', TRUE, FALSE, TRUE, 3, 5),
    ('amanda.garcia@peoplewise.ai', '$2b$12$MfecKe6St51GU0L4Wx3S7OrxZR6S7gDQfN55l8vJ5/ODhYi2JjMAO', TRUE, FALSE, TRUE, 3, 9);

-- Update department_id for users based on their employee record
UPDATE fastapi_users 
SET department_id = e.department_id
FROM Employee e 
WHERE fastapi_users.employee_id = e.employee_id;

-- Insert some sample salary data
INSERT INTO Salary (employee_id, amount, effective_date) VALUES 
    (1, 450000.00, '2020-01-15'),
    (2, 380000.00, '2020-02-01'),
    (3, 75000.00, '2021-03-10'),
    (4, 95000.00, '2020-08-20'),
    (5, 125000.00, '2019-06-15'),
    (6, 110000.00, '2021-09-12'),
    (7, 105000.00, '2020-11-08'),
    (8, 85000.00, '2022-01-20'),
    (9, 98000.00, '2021-04-05'),
    (10, 72000.00, '2022-07-18');

-- Insert sample performance scores
INSERT INTO PerformanceScore (employee_id, review_year, score) VALUES 
    (1, 2023, 4.8),
    (2, 2023, 4.5),
    (3, 2023, 4.2),
    (4, 2023, 4.0),
    (5, 2023, 4.6),
    (6, 2023, 4.1),
    (7, 2023, 4.3),
    (8, 2023, 3.9),
    (9, 2023, 4.4),
    (10, 2023, 3.8);

INSERT INTO public.attendance (employee_id, check_in_at, status, notes) VALUES
  -- Exec/Leads
  (1 , CURRENT_DATE - INTERVAL '1 day' + TIME '09:02', 'present', 'On time'),
  (2 , CURRENT_DATE - INTERVAL '1 day' + TIME '09:07', 'present', 'Weekly leadership sync'),

  -- ICs & Managers (Engineering/Product/Data/Etc.)
  (3 , CURRENT_DATE - INTERVAL '1 day' + TIME '09:11', 'present', 'Standup and code review'),
  (4 , CURRENT_DATE - INTERVAL '1 day' + TIME '09:05', 'present', 'Sprint planning'),
  (5 , CURRENT_DATE - INTERVAL '1 day' + TIME '08:58', 'present', 'Manager 1:1s'),
  (6 , CURRENT_DATE - INTERVAL '1 day' + TIME '09:15', 'remote' , 'WFH – deployments'),
  (7 , CURRENT_DATE - INTERVAL '1 day' + TIME '09:12', 'present', 'Model retraining'),
  (8 , CURRENT_DATE - INTERVAL '1 day' + TIME '09:19', 'present', 'Infra checks'),
  (9 , CURRENT_DATE - INTERVAL '1 day' + TIME '09:03', 'remote' , 'Design reviews (remote)'),
  (10, CURRENT_DATE - INTERVAL '1 day' + TIME '09:21', 'present', 'Client demos'),

  -- Marketing / HR / Finance / Sales, etc.
  (11, CURRENT_DATE - INTERVAL '1 day' + TIME '09:09', 'present', 'UX testing'),
  (12, CURRENT_DATE - INTERVAL '1 day' + TIME '09:00', 'present', 'HR onboarding'),
  (13, CURRENT_DATE - INTERVAL '1 day' + TIME '09:24', 'present', 'QA pass'),
  (14, CURRENT_DATE - INTERVAL '1 day' + TIME '09:06', 'present', 'QBR prep'),
  (15, CURRENT_DATE - INTERVAL '1 day' + TIME '00:00', 'pto'    , 'PTO – approved'),
  (16, CURRENT_DATE - INTERVAL '1 day' + TIME '09:18', 'present', 'Ops review'),
  (17, CURRENT_DATE - INTERVAL '1 day' + TIME '09:10', 'present', 'OKRs updates'),
  (18, CURRENT_DATE - INTERVAL '1 day' + TIME '09:14', 'present', 'Requirements workshop'),
  (19, CURRENT_DATE - INTERVAL '1 day' + TIME '09:13', 'present', 'Content planning'),
  (20, CURRENT_DATE - INTERVAL '1 day' + TIME '00:00', 'sick'   , 'Out sick (notified)'),
  (21, CURRENT_DATE - INTERVAL '1 day' + TIME '09:04', 'present', 'Monthly close'),
  (22, CURRENT_DATE - INTERVAL '1 day' + TIME '09:08', 'present', 'Policy updates'),
  (23, CURRENT_DATE - INTERVAL '1 day' + TIME '09:16', 'present', 'Audit prep'),
  (24, CURRENT_DATE - INTERVAL '1 day' + TIME '09:20', 'present', 'Frontend sync'),
  (25, CURRENT_DATE - INTERVAL '1 day' + TIME '09:17', 'present', 'Release readiness');
