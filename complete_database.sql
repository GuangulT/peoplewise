-- PeopleWise Complete Database Setup
-- This file creates the complete database schema, seed data, and FastAPI Users migration

-- =============================================================================
-- SCHEMA CREATION
-- =============================================================================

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

CREATE INDEX idx_fastapi_users_email ON fastapi_users(email);

-- =============================================================================
-- SEED DATA
-- =============================================================================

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

-- Insert FastAPI Users with unique password hashes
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

-- =============================================================================
-- VERIFICATION
-- =============================================================================

-- Verify FastAPI Users setup
SELECT 
    fu.email,
    fu.is_superuser,
    r.role_name,
    e.first_name,
    e.last_name,
    d.dept_name
FROM fastapi_users fu
LEFT JOIN Role r ON fu.role_id = r.role_id
LEFT JOIN Employee e ON fu.employee_id = e.employee_id
LEFT JOIN Department d ON fu.department_id = d.department_id
ORDER BY fu.email;